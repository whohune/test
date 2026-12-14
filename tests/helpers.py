"""기능 중심 테스트의 공통 도구.

지키는 것은 「옳은 동작」이 아니라 「2022년 원본의 지금 동작」이다.
확인은 유저가 보는 글 · 순서 · 링크로만 한다. HTML 세부(태그 · 클래스 이름)는 보지 않는다.
기대값은 tests/expected/<번호>.json 이고 원본(.venv)이 낸 출력이다. 이 폴더는 고치지 않는다.
"""
import copy
import json
import os
import re
import shutil
import tempfile
from datetime import datetime as real_datetime
from unittest import mock

from bs4 import BeautifulSoup, Comment, NavigableString
from django.conf import settings
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings

try:  # 목표 판
    from wagtail.models import Page, Site
except ImportError:  # 원본 판(Wagtail 2.16)
    from wagtail.core.models import Page, Site

REPO = settings.BASE_DIR
EXPECTED_DIR = os.path.join(REPO, 'tests', 'expected')
DRAFT_DIR = os.path.join(REPO, 'notes', 'expected-draft')  # [초안 쓰기] 사람이 expected로 옮긴 뒤 지운다
FIXTURE_DIR = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')
FIXTURE_FILE = os.path.join(FIXTURE_DIR, 'bakerydemo.json')


# ---------------------------------------------------------------- 화면 읽기

SKIP = {'script', 'style', 'noscript', 'head', 'template'}
BLOCK = {
    'p', 'div', 'li', 'ul', 'ol', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'section', 'article',
    'header', 'footer', 'nav', 'main', 'table', 'thead', 'tbody', 'tr', 'td', 'th', 'figure',
    'figcaption', 'address', 'blockquote', 'form', 'fieldset', 'label', 'dl', 'dt', 'dd', 'pre',
    'select', 'option', 'button', 'input', 'textarea', 'hr',
}


def norm(text):
    return re.sub(r'\s+', ' ', text).strip()


def soup_of(response):
    return BeautifulSoup(response.content.decode('utf-8'), 'html.parser')


def blocks(node):
    """영역에서 눈에 보이는 글을 위에서 아래로 한 덩어리씩 읽는다. 태그 이름 · 클래스는 보지 않는다."""
    if node is None:
        return []
    out, buf = [], []

    def flush():
        text = norm(' '.join(buf))
        if text:
            out.append(text)
        buf.clear()

    def walk(parent):
        for child in parent.children:
            if isinstance(child, Comment):
                continue
            if isinstance(child, NavigableString):
                buf.append(str(child))
            elif child.name in SKIP:
                continue
            elif child.name == 'br':
                flush()
            elif child.name in BLOCK:
                flush()
                if child.name == 'input':
                    shown = child.get('value') or child.get('placeholder') or ''
                    if child.get('type') in ('submit', 'button'):
                        buf.append(shown)
                else:
                    walk(child)
                flush()
            else:
                walk(child)

    walk(node)
    flush()
    return out


def links(node):
    if node is None:
        return []
    return [[norm(a.get_text(' ')), a['href']] for a in node.find_all('a', href=True)]


def count_images(node):
    return 0 if node is None else len(node.find_all('img'))


def title_of(soup):
    return norm(soup.title.get_text(' ')) if soup.title else None


def main_of(soup):
    return soup.find('main')


def nav_of(soup):
    return soup.find('nav', attrs={'aria-label': 'Primary site navigation'})


def breadcrumb_of(soup):
    return soup.find('nav', attrs={'aria-label': 'breadcrumb'})


def banner_of(soup):
    return soup.find(attrs={'role': 'banner'})


def footer_of(soup):
    return soup.find('footer')


def messages_of(soup):
    return soup.find(attrs={'role': 'alertdialog'})


def menu_tree(nav):
    """위 메뉴를 항목별로 읽는다: 항목 글자 · 주소 · 펼쳐지는 하위 항목."""
    top = nav.find('ul') if nav is not None else None
    out = []
    for li in (top.find_all('li', recursive=False) if top is not None else []):
        first = li.find('a')
        sub = li.find('ul')
        out.append({
            'text': norm(first.get_text(' ')) if first else norm(li.get_text(' ')),
            'href': first.get('href') if first else None,
            'submenu': [[norm(a.get_text(' ')), a['href']] for a in sub.find_all('a', href=True)] if sub else [],
        })
    return out


def active_menu_items(nav):
    """강조된 메뉴 항목의 글자(강조 = 항목에 active 표시가 붙은 것)."""
    if nav is None:
        return []
    out = []
    for li in nav.find_all('li'):
        if 'active' in (li.get('class') or []):
            first = li.find('a')
            out.append(norm(first.get_text(' ')) if first else norm(li.get_text(' ')))
    return out


def split_at(lines, marks):
    """글 목록을 마디 글자(제목)로 나눈다. 앞 마디가 없으면 '_head'에 담는다. 마디는 앞에서부터 차례로 찾는다."""
    out, start, current = {'_head': []}, 0, '_head'
    for mark in marks:
        try:
            index = lines.index(mark, start)
        except ValueError:
            out[mark] = None
            continue
        out[current] = lines[start:index] if current != '_head' else lines[:index]
        current, start = mark, index
        out[mark] = []
    out[current] = lines[start:] if current != '_head' else lines[:]
    return out


def between(lines, first, last=None):
    """first 글자 줄부터 last 글자 줄 앞까지."""
    if first not in lines:
        return None
    begin = lines.index(first)
    end = lines.index(last, begin) if last and last in lines[begin:] else len(lines)
    return lines[begin:end]


def form_controls(node):
    """입력 칸을 화면에 보이는 정보(이름 · 종류 · 필수 여부 · 고르기 항목)로 읽는다."""
    out = []
    if node is None:
        return out
    for control in node.find_all(['input', 'select', 'textarea']):
        kind = control.get('type') or control.name
        if kind in ('hidden',):
            continue
        item = {'name': control.get('name'), 'kind': kind}
        if control.name == 'select':
            item['options'] = [[o.get('value'), norm(o.get_text(' '))] for o in control.find_all('option')]
        out.append(item)
    return out


# ---------------------------------------------------------------- 기대값

def _roundtrip(value):
    return json.loads(json.dumps(value, ensure_ascii=False))


def _sorted_items(items):
    return sorted(items, key=lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True))


def expect(case, feature_id, observed, unordered=()):
    """관찰한 값을 tests/expected/<번호>.json(원본 출력)과 견준다.

    unordered: 순서가 DB 우연으로 정해지는 자리(정렬 코드가 없는 곳)의 키. 항목 집합으로만 견준다.
    """
    observed = _roundtrip(observed)
    path = os.path.join(EXPECTED_DIR, feature_id + '.json')
    if not os.path.exists(path):
        # [초안 쓰기] 기대값이 없으면 원본이 낸 출력을 notes/expected-draft/에 쓴다. 사람이 옮긴 뒤 이 줄들을 지운다.
        os.makedirs(DRAFT_DIR, exist_ok=True)
        with open(os.path.join(DRAFT_DIR, feature_id + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(observed, f, ensure_ascii=False, indent=1)
            f.write('\n')
        case.fail('기대값 없음: tests/expected/%s.json (초안: notes/expected-draft/%s.json)' % (feature_id, feature_id))
    with open(path, encoding='utf-8') as f:
        expected = json.load(f)
    if unordered:
        for key in unordered:
            if isinstance(observed.get(key), list):
                observed[key] = _sorted_items(observed[key])
            if isinstance(expected.get(key), list):
                expected[key] = _sorted_items(expected[key])
    case.assertEqual(observed, expected, '%s: 원본이 낸 출력과 다르다' % feature_id)


# ---------------------------------------------------------------- 데이터

class OriginalSiteTestCase(TestCase):
    """원본 서버와 같은 예제 데이터(fixture)를 load_initial_data와 같은 순서로 넣은 테스트 DB.

    이미지는 임시 폴더로 복사해 쓴다(실제 media/는 건드리지 않는다).
    """

    @classmethod
    def setUpClass(cls):
        cls._media_dir = tempfile.mkdtemp(prefix='bakery-media-')
        shutil.copytree(os.path.join(FIXTURE_DIR, 'media'), cls._media_dir, dirs_exist_ok=True)
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        Site.objects.filter(hostname='localhost').delete()
        Page.objects.filter(title='Welcome to your new Wagtail site!').delete()
        call_command('loaddata', FIXTURE_FILE, verbosity=0)
        call_command('update_index', verbosity=0)

    def setUp(self):
        cache.clear()

    # 화면 가져오기
    def get(self, url, **extra):
        response = self.client.get(url, **extra)
        return response, (soup_of(response) if 'text/html' in response.get('Content-Type', '') else None)

    # 시각 고정: 매장의 영업 상태는 datetime.now()로 정한다.
    @staticmethod
    def at(year, month, day, hour, minute=0):
        patcher = mock.patch('bakerydemo.locations.models.datetime')
        fake = patcher.start()
        fake.now.return_value = real_datetime(year, month, day, hour, minute)
        return patcher
