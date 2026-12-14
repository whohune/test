"""메뉴 · 공통 화면 (keep.md 「메뉴 · 공통 화면」)."""
import re

from django.core.files.base import ContentFile

from wagtail.contrib.redirects.models import Redirect
from wagtail.documents.models import Document

from . import extra_data as extra
from .helpers import (
    OriginalSiteTestCase, Page, active_menu_items, banner_of, blocks, breadcrumb_of, expect,
    footer_of, links, main_of, menu_tree, nav_of, title_of,
)


class MenuAndCommonTests(OriginalSiteTestCase):

    def test_mn_01_logo_goes_home(self):
        """MN-01 로고(The Wagtail Bakery)를 누른다 → 홈으로 간다"""
        found = {}
        for url in ('/blog/', '/about/'):
            _, soup = self.get(url)
            found[url] = [l for l in links(banner_of(soup)) if l[0] == 'The Wagtail Bakery']
        expect(self, 'MN-01', found)

    def test_mn_02_menu_items_and_active(self):
        """MN-02 위 메뉴 항목을 누른다 → 그 페이지로 가고, 지금 있는 항목이 강조된다"""
        found = {}
        for url in ('/', '/blog/', '/blog/wild-yeast/', '/about/', '/locations/new-york/'):
            _, soup = self.get(url)
            nav = nav_of(soup)
            found[url] = {'menu': links(nav), 'active': active_menu_items(nav)}
        expect(self, 'MN-02', found)

    def test_mn_03_submenu_opens(self):
        """MN-03 하위 메뉴가 있는 항목을 연다 → 아래 항목 목록이 펼쳐진다"""
        # 원본 데이터에는 메뉴에 보이는 하위 페이지가 없어서 빵 하나를 더한다
        extra.add_bread('Menu Sourdough', 'menu-sourdough', show_in_menus=True)
        _, soup = self.get('/')
        expect(self, 'MN-03', {'tree': menu_tree(nav_of(soup))})

    def test_mn_04_mobile_menu_button(self):
        """MN-04 좁은 화면에서 ☰ 단추를 누른다 → 메뉴가 열리고, 다시 누르면 닫힌다 (연결만 확인)"""
        # 열리고 닫히는 동작 자체는 브라우저에서만 볼 수 있다. 여기서는 단추가 메뉴를 가리키는지만 본다.
        _, soup = self.get('/')
        button = soup.find('button', attrs={'aria-label': 'Mobile menu'})
        nav = nav_of(soup)
        expect(self, 'MN-04', {
            'button': bool(button),
            'toggle': button.get('data-toggle') if button else None,
            'target': button.get('data-target') if button else None,
            'target_is_menu': bool(button and nav and '#' + (nav.get('id') or '') == button.get('data-target')),
            'menu_label': nav.get('aria-label') if nav else None,
        })

    def test_mn_05_only_published_pages_in_menu_and_lists(self):
        """MN-05 메뉴에 보이기를 켠 페이지만 메뉴에 나오고, 게시하지 않은 페이지는 메뉴 · 목록 · 검색에 안 나온다"""
        extra.add_standard('Menu Shown Zzyzx', 'menu-shown-zzyzx', show_in_menus=True)
        extra.add_standard('Menu Hidden Zzyzx', 'menu-hidden-zzyzx', show_in_menus=False)
        extra.add_standard('Draft Menu Zzyzx', 'draft-menu-zzyzx', show_in_menus=True, live=False)
        extra.add_blog('Draft Blog Zzyzx', 'draft-blog-zzyzx', live=False)
        extra.add_blog('Live Blog Zzyzx', 'live-blog-zzyzx', live=True)
        _, home = self.get('/')
        _, blog = self.get('/blog/')
        _, search = self.get('/search/?q=Zzyzx')
        draft_response, _ = self.get('/draft-menu-zzyzx/')
        expect(self, 'MN-05', {
            'menu': links(nav_of(home)),
            'blog_list': blocks(main_of(blog)),
            'search': blocks(main_of(search)),
            'draft_status': draft_response.status_code,
        })

    def test_mn_06_breadcrumbs(self):
        """MN-06 홈이 아닌 화면을 본다 → 홈 아이콘이 붙은 이동 경로가 보이고, 홈에서는 안 보인다"""
        found = {}
        for url in ('/', '/blog/', '/blog/wild-yeast/', '/about/'):
            _, soup = self.get(url)
            crumbs = breadcrumb_of(soup)
            found[url] = {'lines': blocks(crumbs), 'links': links(crumbs)}
        expect(self, 'MN-06', found)

    def test_mn_07_footer(self):
        """MN-07 맨 아래를 본다 → 바닥글 문구와 링크 3개(GitHub · Twitter · Wagtail)가 보인다"""
        found = {}
        for url in ('/', '/about/'):
            _, soup = self.get(url)
            found[url] = {'lines': blocks(footer_of(soup)), 'links': links(footer_of(soup))}
        expect(self, 'MN-07', found)

    def test_mn_08_tab_titles(self):
        """MN-08 탭 제목을 본다 → SEO 제목이 있으면 그것, 없으면 페이지 제목이다"""
        found = {}
        for page in Page.objects.live().exclude(depth=1).order_by('path'):
            response, soup = self.get(page.url)
            found[page.url] = {'status': response.status_code, 'title': title_of(soup) if soup else None}
        expect(self, 'MN-08', found)

    def test_mn_09_not_found(self):
        """MN-09 없는 주소로 간다 → 404 화면이 뜬다"""
        response, soup = self.get('/no-such-page/')
        expect(self, 'MN-09', {
            'status': response.status_code,
            'title': title_of(soup),
            'lines': blocks(soup.body),
        })

    def test_mn_10_old_address_redirects(self):
        """MN-10 옛 주소로 들어간다 → 편집자가 지정한 새 주소로 넘어간다"""
        # 원본 데이터에는 리다이렉트가 0건이라 하나를 더한다
        Redirect.objects.create(old_path='/old-bakery', redirect_page=Page.objects.get(slug='about'))
        response = self.client.get('/old-bakery/')
        expect(self, 'MN-10', {'status': response.status_code, 'location': response.get('Location')})

    def test_mn_11_sitemap(self):
        """MN-11 /sitemap.xml을 연다 → 사이트 페이지 주소 목록이 나온다"""
        response = self.client.get('/sitemap.xml')
        text = response.content.decode('utf-8')
        expect(self, 'MN-11', {'status': response.status_code, 'locs': re.findall(r'<loc>([^<]*)</loc>', text)})

    def test_mn_12_document_download(self):
        """MN-12 /documents/… 주소를 연다 → 올려 둔 문서 파일을 내려받는다"""
        # 원본 데이터에는 문서가 0건이라 하나를 더한다
        document = Document(title='Bakery menu')
        document.file.save('menu.txt', ContentFile(b'daily bread list'), save=True)
        response = self.client.get(document.url)
        body = b''.join(response.streaming_content) if getattr(response, 'streaming', False) else response.content
        expect(self, 'MN-12', {'status': response.status_code, 'body': body.decode('utf-8')})
