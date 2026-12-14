"""검색 · 문의 · 외부 연동 API · 데이터 (keep.md의 같은 이름 절)."""
import json
import os

from django.core import mail
from wagtail.contrib.forms.models import FormSubmission
from wagtail.documents.models import Document
from wagtail.images.models import Image
from django.core.files.base import ContentFile

from . import extra_data as extra
from .helpers import (
    OriginalSiteTestCase, Page, blocks, expect, form_controls, links, main_of, soup_of,
)


def search_view(case, query, page=None):
    url = '/search/?q=%s' % query if query is not None else '/search/'
    if page:
        url += '&page=%s' % page
    _, soup = case.get(url)
    main = main_of(soup)
    return {'lines': blocks(main), 'links': links(main)}


class SearchTests(OriginalSiteTestCase):

    def test_sr_01_search_results(self):
        """SR-01 단어를 검색한다 → 블로그 · 빵 · 매장 결과가 종류 표시("Blog post:" · "Location:" · "Bread")와 함께 나온다
        원본 버그 후보: 정렬이 없어 결과 순서가 DB 우연이다(항목 집합만 견준다). 빵 · 매장 · 블로그가 아닌 종류는 모두 "Bread"로 표시된다.
        """
        found = {}
        for q in ('bread', 'baking', 'yeast', 'Hof'):
            result = search_view(self, q)
            found[q + ':lines'] = result['lines']
            found[q + ':links'] = result['links']
        expect(self, 'SR-01', found, unordered=tuple(found))

    def test_sr_02_standard_pages_not_searched(self):
        """SR-02 일반 페이지(About 등)의 글로 검색한다 → 블로그 · 빵 · 매장이 아니면 결과에 나오지 않는다"""
        _, about = self.get('/about/')
        about_text = ' '.join(blocks(main_of(about)))
        word = next((w for w in about_text.split() if len(w) > 7 and w.isalpha()), 'Wagtail')
        expect(self, 'SR-02', {'word': word, 'result': search_view(self, word)})

    def test_sr_03_no_results(self):
        """SR-03 없는 단어를 검색한다 → "No results found" 안내가 나온다"""
        expect(self, 'SR-03', search_view(self, 'qqqqzzzz'))

    def test_sr_04_empty_search(self):
        """SR-04 아무것도 안 넣고 검색한다 → "You didn’t search for anything!" 안내가 나온다"""
        expect(self, 'SR-04', {'none': search_view(self, None), 'empty': search_view(self, '')})

    def test_sr_05_search_pages(self):
        """SR-05 결과가 10개를 넘는다 → 쪽당 10개로 나뉜다. 잘못된 쪽 번호는 1쪽, 범위를 넘으면 마지막 쪽이다
        원본 버그 후보: 결과 화면에 쪽을 넘기는 링크가 없다(주소로만 다음 쪽에 갈 수 있다).
        """
        for number in range(12):
            extra.add_blog('Zzyzx Post %02d' % number, 'zzyzx-post-%02d' % number)
        found = {}
        for page in (None, '1', '2', 'abc', '99'):
            result = search_view(self, 'Zzyzx', page)
            found[page or '(없음)'] = {
                'count': len([l for l in result['links'] if l[1].startswith('/blog/zzyzx-post-')]),
                'has_pager': any('page=' in l[1] for l in result['links']),
            }
        expect(self, 'SR-05', found)


class ContactTests(OriginalSiteTestCase):
    URL = '/contact-us/'

    def form(self):
        _, soup = self.get(self.URL)
        return soup, form_controls(main_of(soup).find('form'))

    def valid_data(self, soup):
        purpose = main_of(soup).find('select')
        options = [o.get('value') for o in purpose.find_all('option') if o.get('value')]
        return {
            'subject': 'Hello', 'your_name': 'Kim', 'your_email': 'kim@example.com',
            'purpose': options[0], 'body': 'Fresh bread please',
        }

    def test_ct_01_contact_form(self):
        """CT-01 문의 화면을 연다 → 안내 글과 입력 칸(Subject · Your Name · Your Email · Purpose · Body)이 필수 표시와 함께 보인다
        원본 버그 후보: form_page.html이 없는 page.intro를 참조해 안내 글 자리가 비어 있을 수 있다.
        """
        soup, controls = self.form()
        expect(self, 'CT-01', {'lines': blocks(main_of(soup)), 'controls': controls})

    def test_ct_02_required_fields(self):
        """CT-02 필수 칸을 비우고 보낸다 → 문의가 저장되지 않고 칸마다 오류 문구가 보인다"""
        before = FormSubmission.objects.count()
        response = self.client.post(self.URL, {})
        soup = soup_of(response)
        expect(self, 'CT-02', {
            'status': response.status_code, 'lines': blocks(main_of(soup)),
            'saved': FormSubmission.objects.count() - before,
        })

    def test_ct_03_thank_you(self):
        """CT-03 모두 채워 보낸다 → 감사 화면("Thanks! We've received…")이 나온다"""
        soup, _ = self.form()
        response = self.client.post(self.URL, self.valid_data(soup))
        thanks = soup_of(response)
        expect(self, 'CT-03', {'status': response.status_code, 'lines': blocks(main_of(thanks))})

    def test_ct_04_mail_and_saved(self):
        """CT-04 보내고 나면 → 받는 주소로 메일이 가고, 제출 내용이 저장된다"""
        soup, _ = self.form()
        before = FormSubmission.objects.count()
        self.client.post(self.URL, self.valid_data(soup))
        saved = FormSubmission.objects.order_by('-pk').first()
        expect(self, 'CT-04', {
            'mails': [{'to': m.to, 'from': m.from_email, 'subject': m.subject, 'body': m.body} for m in mail.outbox],
            'new_submissions': FormSubmission.objects.count() - before,
            'saved': json.loads(saved.form_data) if isinstance(saved.form_data, str) else saved.form_data,
        })


class ApiTests(OriginalSiteTestCase):

    def api(self, path):
        response = self.client.get(path)
        return {'status': response.status_code, 'json': json.loads(response.content.decode('utf-8'))}

    def test_ap_01_pages_list(self):
        """AP-01 /api/v2/pages/ → 공개 페이지 목록이 JSON으로 나온다"""
        expect(self, 'AP-01', {
            'default': self.api('/api/v2/pages/'), 'next': self.api('/api/v2/pages/?offset=20'),
            'over_limit': self.api('/api/v2/pages/?limit=50'),
        })

    def test_ap_02_page_detail(self):
        """AP-02 /api/v2/pages/<번호>/ → 그 페이지의 필드 전체가 나온다"""
        pages = {}
        for slug in ('home', 'wild-yeast', 'anadama-bread', 'new-york', 'about'):
            page = Page.objects.get(slug=slug)
            pages[slug] = self.api('/api/v2/pages/%d/' % page.pk)
        expect(self, 'AP-02', pages)

    def test_ap_03_filter_by_type(self):
        """AP-03 /api/v2/pages/?type=blog.BlogPage&fields=… → 그 종류의 페이지만, 요청한 필드와 함께 나온다"""
        expect(self, 'AP-03', {
            'blog': self.api('/api/v2/pages/?type=blog.BlogPage&fields=date_published,introduction'),
            'bread': self.api('/api/v2/pages/?type=breads.BreadPage&fields=title'),
        })

    def test_ap_04_images(self):
        """AP-04 /api/v2/images/ → 이미지 목록이 JSON으로 나온다"""
        expect(self, 'AP-04', {'list': self.api('/api/v2/images/'), 'next': self.api('/api/v2/images/?offset=20'),
                               'one': self.api('/api/v2/images/%d/' % Image.objects.order_by('pk').first().pk)})

    def test_ap_05_documents(self):
        """AP-05 /api/v2/documents/ → 문서 목록이 JSON으로 나온다 (원본 데이터에 문서가 없어 하나를 더한다)"""
        document = Document(title='Bakery menu')
        document.file.save('menu.txt', ContentFile(b'daily bread list'), save=True)
        found = self.api('/api/v2/documents/')
        found['json']['_id'] = document.pk
        expect(self, 'AP-05', found)


class DataTests(OriginalSiteTestCase):

    def test_dt_01_pages_kept(self):
        """DT-01 예제 페이지가 그대로 있다 → 페이지 31개가 같은 제목 · 주소 · 게시 상태로 남는다"""
        rows = [[p.title, p.url, p.live, p.show_in_menus, p.specific_class.__name__]
                for p in Page.objects.exclude(depth=1).order_by('path')]
        expect(self, 'DT-01', {'count': len(rows), 'pages': rows})

    def test_dt_02_images_kept(self):
        """DT-02 예제 이미지가 그대로 있다 → 이미지 37개가 제목 · 컬렉션과 함께 남고 파일이 있다"""
        rows = [[i.title, i.collection.name, os.path.exists(i.file.path)]
                for i in Image.objects.order_by('pk')]
        expect(self, 'DT-02', {'count': len(rows), 'images': rows})
