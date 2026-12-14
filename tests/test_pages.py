"""홈 · 일반 페이지 · 블로그 · 빵 · 매장 (keep.md의 같은 이름 절)."""
import re

from . import extra_data as extra
from .helpers import (
    OriginalSiteTestCase, between, blocks, count_images, expect, links, main_of, messages_of,
    soup_of, split_at,
)


class HomeAndGeneralTests(OriginalSiteTestCase):

    def home(self):
        _, soup = self.get('/')
        return soup, blocks(main_of(soup))

    def test_hm_01_home_hero(self):
        """HM-01 홈을 연다 → 큰 이미지, 제목, 소개 문구, 안내 단추가 보인다. 단추는 지정한 페이지로 간다"""
        soup, lines = self.home()
        parts = split_at(lines, ['Our most excellent bread', 'Breads', 'Locations', 'Blog'])
        main = main_of(soup)
        expect(self, 'HM-01', {
            'hero': parts['_head'],
            'cta': [l for l in links(main) if l[0] == 'Learn more about Wagtail'],
            'images': count_images(main),
        })

    def test_hm_02_home_promo(self):
        """HM-02 홈을 연다 → 소개 영역(이미지 · 제목 · 문구)이 보인다"""
        _, lines = self.home()
        parts = split_at(lines, ['Our most excellent bread', 'Breads', 'Locations', 'Blog'])
        expect(self, 'HM-02', {'promo': parts['Our most excellent bread']})

    def test_hm_03_home_featured_sections(self):
        """HM-03 홈을 연다 → 추천 구역 3곳이 제목과 함께 보이고, 각각 4개 · 3개 · 6개까지 하위 항목이 나온다"""
        soup, lines = self.home()
        parts = split_at(lines, ['Our most excellent bread', 'Breads', 'Locations', 'Blog'])
        main = main_of(soup)
        expect(self, 'HM-03', {
            'breads': parts['Breads'], 'locations': parts['Locations'], 'blog': parts['Blog'],
            'links': [l for l in links(main) if l[1].startswith(('/breads/', '/locations/', '/blog/'))],
        })

    def test_hm_04_standard_page(self):
        """HM-04 일반 페이지(About 등)를 연다 → 제목, 이미지, 본문이 보인다"""
        _, soup = self.get('/about/')
        main = main_of(soup)
        expect(self, 'HM-04', {'lines': blocks(main), 'images': count_images(main), 'links': links(main)})

    def test_hm_05_gallery(self):
        """HM-05 갤러리 페이지를 연다 → 고른 컬렉션의 이미지가 제목과 함께 나온다"""
        _, soup = self.get('/gallery/')
        main = main_of(soup)
        expect(self, 'HM-05', {'lines': blocks(main), 'images': count_images(main)})


class BlogTests(OriginalSiteTestCase):

    def test_bl_01_blog_list(self):
        """BL-01 블로그 목록을 연다 → 글이 date_published 최신순으로 나오고, 글마다 이미지 · 제목 · 소개 · 날짜 · 저자가 보인다"""
        _, soup = self.get('/blog/')
        main = main_of(soup)
        expect(self, 'BL-01', {
            'lines': blocks(main),
            'posts': [l for l in links(main) if not l[1].startswith('/blog/tags/')],
            'images': count_images(main),
        })

    def test_bl_02_blog_tags(self):
        """BL-02 블로그 목록을 연다 → 글에 붙은 모든 태그가 위에 나열된다"""
        _, soup = self.get('/blog/')
        expect(self, 'BL-02', {'tags': [l for l in links(main_of(soup)) if l[1].startswith('/blog/tags/')]})

    def test_bl_03_tag_yeast(self):
        """BL-03 태그 yeast를 누른다 → 그 태그의 글만 남는다
        원본 버그 후보: 이 화면은 정렬이 없어 글 순서가 DB 우연이고, 이 화면에서는 페이지 제목과 태그 목록이 비어 보일 수 있다.
        """
        response, soup = self.get('/blog/tags/yeast/')
        main = main_of(soup)
        expect(self, 'BL-03', {
            'status': response.status_code, 'lines': blocks(main), 'links': links(main),
            'images': count_images(main),
        }, unordered=('lines', 'links'))

    def test_bl_04_post_page(self):
        """BL-04 글을 연다 → 제목, 소개, 저자, 날짜, 본문, "Tagged with" 태그 단추가 보인다"""
        found = {}
        for url in ('/blog/wild-yeast/', '/blog/joy-baking-soda/'):
            _, soup = self.get(url)
            main = main_of(soup)
            found[url] = {'lines': blocks(main), 'links': links(main), 'images': count_images(main)}
        expect(self, 'BL-04', found)

    def test_bl_05_post_tag_buttons(self):
        """BL-05 글 아래의 태그 단추를 누른다 → 그 태그의 글 목록으로 간다"""
        _, soup = self.get('/blog/wild-yeast/')
        buttons = [l for l in links(main_of(soup)) if l[1].startswith('/blog/tags/')]
        followed = {}
        for _, href in buttons:
            response = self.client.get(href, follow=True)  # 단추 주소는 끝 /가 없어 301로 넘어간다
            lines = blocks(main_of(soup_of(response)))
            followed[href] = {
                'redirects': [list(step) for step in response.redirect_chain],
                'status': response.status_code,
                'heading': [x for x in lines if x.startswith('Viewing all blog posts by')],
            }
        expect(self, 'BL-05', {'buttons': buttons, 'followed': followed})

    def test_bl_06_unknown_tag(self):
        """BL-06 없는 태그 주소로 간다 → 블로그 목록으로 돌아오고 안내가 뜬다"""
        response = self.client.get('/blog/tags/no-such-tag/', follow=True)
        soup = soup_of(response)
        expect(self, 'BL-06', {
            'chain': [list(step) for step in response.redirect_chain],
            'messages': blocks(messages_of(soup)),
            'heading': blocks(main_of(soup))[:2],
        })

    def test_bl_07_empty_blog(self):
        """BL-07 글이 하나도 없는 블로그를 연다 → "Oh, snap. Looks like we were too busy baking…" 문구가 뜬다"""
        extra.add_empty_blog_index()
        _, soup = self.get('/empty-blog/')
        expect(self, 'BL-07', {'lines': blocks(main_of(soup))})


class BreadTests(OriginalSiteTestCase):

    def test_br_01_bread_list(self):
        """BR-01 빵 목록을 연다 → first_published_at 최신순으로 한 쪽에 12개, 빵마다 이미지 · 이름 · Origin · Type이 보인다"""
        _, soup = self.get('/breads/')
        main = main_of(soup)
        expect(self, 'BR-01', {'lines': blocks(main), 'links': links(main), 'images': count_images(main)})

    def test_br_02_bread_pages(self):
        """BR-02 쪽 번호나 next를 누른다 → 다음 쪽 빵이 나온다. 잘못된 번호는 1쪽, 범위를 넘으면 마지막 쪽이다
        원본 버그 후보: 쪽 링크 주소가 `?page=&page=2`처럼 앞에 빈 page가 붙는다.
        """
        # 원본 빵은 11개라 쪽이 하나뿐이다. 3개를 더해 14개(12 + 2)로 만든다
        for number in (1, 2, 3):
            extra.add_bread('Extra Loaf %d' % number, 'extra-loaf-%d' % number, seconds_ago=-number)
        found = {}
        for query in ('', '?page=1', '?page=2', '?page=abc', '?page=99'):
            _, soup = self.get('/breads/' + query)
            main = main_of(soup)
            found[query or '(없음)'] = {
                'lines': blocks(main),
                'bread_links': [l for l in links(main) if l[1].startswith('/breads/') and l[1] != '/breads/'],
                'pager': [l for l in links(main) if l[1].startswith('?')],
            }
        expect(self, 'BR-02', found)

    def test_br_03_bread_detail(self):
        """BR-03 빵을 연다 → 이미지, 소개, 본문, Origin, Type, Ingredients가 보인다"""
        found = {}
        for url in ('/breads/anadama-bread/', '/breads/bagel/', '/breads/black-bread/', '/breads/bolani/'):
            _, soup = self.get(url)
            main = main_of(soup)
            found[url] = {'lines': blocks(main), 'images': count_images(main)}
        expect(self, 'BR-03', found)


class LocationTests(OriginalSiteTestCase):
    SLUGS = ('new-york', 'reykjavik', 'london', 'wellington', 'hofn', 'akranes')

    def test_lc_01_location_list(self):
        """LC-01 매장 목록을 연다 → 이름순으로 이미지 · 이름 · 주소가 나오고, Map 단추는 구글 지도 링크로 간다"""
        _, soup = self.get('/locations/')
        main = main_of(soup)
        expect(self, 'LC-01', {'lines': blocks(main), 'links': links(main), 'images': count_images(main)})

    def test_lc_02_open_or_closed(self):
        """LC-02 매장을 연다 → "currently open" 또는 "currently closed" 문구가 지금 시각 기준으로 보인다
        원본 버그 후보: 요일을 'TUE' · 'THU'로 만들어 'TUES' · 'THUR'로 저장된 영업시간과 안 맞는다. 화요일 · 목요일에는 늘 닫힘으로 나온다.
        """
        found = {}
        # 2022-04-11 월 10:00 · 2022-04-12 화 10:00 · 2022-04-16 토 14:00 · 2022-04-17 일 10:00
        for label, moment in (('월 10:00', (2022, 4, 11, 10)), ('화 10:00', (2022, 4, 12, 10)),
                              ('토 14:00', (2022, 4, 16, 14)), ('일 10:00', (2022, 4, 17, 10))):
            patcher = self.at(*moment)
            try:
                states = {}
                for slug in self.SLUGS:
                    _, soup = self.get('/locations/%s/' % slug)
                    lines = blocks(main_of(soup))
                    states[slug] = [x for x in lines if 'location is currently' in x]
                found[label] = states
            finally:
                patcher.stop()
        expect(self, 'LC-02', found)

    def test_lc_03_opening_hours(self):
        """LC-03 매장을 연다 → 요일별 영업시간이 나오고, 쉬는 날은 Closed로 보인다"""
        found = {}
        for slug in self.SLUGS:
            _, soup = self.get('/locations/%s/' % slug)
            found[slug] = between(blocks(main_of(soup)), 'Opening hours', 'Address')
        expect(self, 'LC-03', found)

    def test_lc_04_address_and_map(self):
        """LC-04 매장을 연다 → 주소와 위치를 표시한 지도가 보인다 (지도 그림 자체는 브라우저에서만 확인)"""
        found = {}
        for slug in self.SLUGS:
            _, soup = self.get('/locations/%s/' % slug)
            main = main_of(soup)
            address = main.find('address')
            script = ' '.join(s.get_text() for s in soup.find_all('script'))
            found[slug] = {
                'address': blocks(address),
                'lat': re.findall(r'lat:\s*([-\d.]+)', script),
                'lng': re.findall(r'lng:\s*([-\d.]+)', script),
                'map_script': any('maps.googleapis.com' in (s.get('src') or '') for s in soup.find_all('script')),
            }
        expect(self, 'LC-04', found)
