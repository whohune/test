"""원본 데이터에 없는 값을 테스트 안에서 더하는 도구.

원본 fixture에는 빵 11개(쪽 넘김 없음) · 리다이렉트 0건 · 문서 0건 · 메뉴 하위 항목 없음 · 초안 글 없음이다.
keep.md의 줄을 확인하려면 이 값들이 필요하다. 같은 테스트를 원본에서 돌려 기대값을 뽑는다.
"""
from django.utils import timezone

from bakerydemo.base.models import StandardPage
from bakerydemo.blog.models import BlogIndexPage, BlogPage
from bakerydemo.breads.models import BreadPage

from .helpers import Page


def find(slug):
    return Page.objects.get(slug=slug).specific


def add_bread(title, slug, show_in_menus=False, live=True, seconds_ago=0):
    page = BreadPage(
        title=title, slug=slug, show_in_menus=show_in_menus, live=live,
        first_published_at=timezone.now() - timezone.timedelta(seconds=seconds_ago),
    )
    find('breads').add_child(instance=page)
    return page


def add_blog(title, slug, live=True, show_in_menus=False):
    page = BlogPage(
        title=title, slug=slug, live=live, show_in_menus=show_in_menus,
        first_published_at=timezone.now() if live else None,
    )
    find('blog').add_child(instance=page)
    return page


def add_standard(title, slug, show_in_menus=False, live=True):
    page = StandardPage(title=title, slug=slug, show_in_menus=show_in_menus, live=live)
    find('home').add_child(instance=page)
    return page


def add_empty_blog_index():
    page = BlogIndexPage(title='Empty Blog', slug='empty-blog', live=True)
    find('home').add_child(instance=page)
    return page
