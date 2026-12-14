# 업그레이드 막는 것과 깨질 위험 (gap)

목표: Wagtail 8.1 · Django 6 · Python 3.12. 유저가 쓰는 기능(notes/keep.md)은 그대로여야 한다.
작성일: 2026-12-14. 고치거나 설치한 것은 없다. 공식 문서(지원 표 · 릴리스 노트)와 코드를 읽어 만들었다.
확인 표시: 「확인」은 문서나 코드로 확인한 것, 「추측」은 직접 확인하지 못한 것이다.

## 먼저 알아 둘 것
- 목표 조합은 서로 맞는다. Wagtail 8.1은 Python 3.11~3.15와 Django 5.2·6.0·6.1을 지원한다. Django 6.0은 Python 3.12~3.14를 지원한다.
- 한 번에 올릴 수 없다. 공식 문서는 "한 기능 릴리스씩 올리라"고 한다. 한 번에 스키마가 너무 많이 바뀌면 `makemigrations`가 실패하기 쉽다는 이유다. 지원 표에 나온 판만 세어도 2.16에서 8.1까지 18단계다.
- 중간에 Python도 바꿔야 한다. 표에서 Python 3.12가 처음 나오는 판은 Wagtail 5.2다. 그 앞 단계는 3.10이나 3.11로 해야 하고, 지금 `.venv`는 3.10이다.
- 설치된 판(kituv.py pip list): wagtail 2.16.3, django 4.0.10, wagtailfontawesome 1.1.4, django-debug-toolbar 3.8.1, django-taggit 2.1.0, django-modelcluster 5.3, pillow 9.5.0, djangorestframework 3.15.1, django-dotenv 1.4.1.

## 표

| 분류 | 구분 | 내용 | 근거 | 영향받는 keep.md 기능 | 확인 |
|---|---|---|---|---|---|
| 패키지 | 막음 | Django 4.0만 허용한다. 8.1은 Django 5.2·6.0·6.1을 요구한다 | `requirements/base.txt:1`, 지원 표(8.1 행), PyPI wagtail 8.1.1 | 전체 | 확인 |
| 패키지 | 막음 | Wagtail 2.16만 허용한다. 목표는 8.1.1이다 | `requirements/base.txt:3`, PyPI wagtail | 전체 | 확인 |
| 패키지 | 막음 | 디버그 도구가 4 미만으로 고정돼 있다. 최신 9.0.0은 Django 5.2 이상이다. 앱 시작과 URL 설정에 걸려 있다 | `base.txt:5`, `settings/base.py:66`, `:78`, `urls.py:5`, `:24`, PyPI django-debug-toolbar | 전체 | 확인 |
| 패키지 | 막음 | `wagtailfontawesome`이 1.2 미만으로 고정돼 있다. 새 Wagtail과 맞는지는 모른다 | `base.txt:4`, `settings/base.py:65` | 전체 화면(`head.html:30`이 이 라이브러리를 읽는다) | 추측. PyPI 페이지가 막혀 못 읽었다 |
| 패키지 | 막음 | django-taggit 7.0.0은 Django 5.2 이상을 요구한다. 8.1이 요구하는 taggit 범위는 못 찾았다 | PyPI django-taggit, `blog/models.py`의 `ClusterTaggableManager` | 블로그 태그 | 요구 범위는 확인, 8.1과의 맞음은 추측 |
| 패키지 | 막음 | Pillow 9.5.0은 Python 3.12용 배포판이 없을 것이다. Wagtail 2.16이 Pillow 10 미만을 요구한다 | 설치 목록(pillow 9.5.0) | 이미지 | 추측 |
| 패키지 | 막음 | 운영용 요구가 낡았다. Elasticsearch 5 백엔드는 6.0에서 제거됐다 | `production.txt:2`, `settings/production.py:51`, `:54`, 6.0 릴리스 노트 | 운영 검색 | 제거는 확인. 나머지 낡은 의존성(`production.txt:3`·`:6`·`:7`·`:9`)의 3.12·Django 6 지원은 추측 |
| 패키지 | 막음 | `modeladmin`이 6.0에서 본체에서 빠졌다. 별도 패키지 `wagtail-modeladmin`을 써야 한다 | `settings/base.py:57`, `base/wagtail_hooks.py:1-2`, 6.0 릴리스 노트 | 관리 화면(유저 화면 아님) | 제거는 확인. 새 패키지의 호환 범위는 추측 |
| 패키지 | 위험 | 단계별 업그레이드 중 Python을 바꿔야 한다. 3.12는 Wagtail 5.2부터 지원이다 | 지원 표 | 데이터 | 확인 |
| 코드 | 막음 | `wagtail.core`가 5.0에서 제거됐다. `wagtail`로 바꿔야 한다. `wagtail updatemodulepaths` 명령이 자동으로 고쳐 준다 | `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9`·`:11`, `search/views.py:5`, `navigation_tags.py:3`, `blocks.py:3`, `load_initial_data.py:8`, `urls.py:9`, `settings/base.py:60` | 전체 | 확인 |
| 코드 | 막음 | 마이그레이션 파일도 `wagtail.core`를 임포트한다. 멈추면 `migrate`가 안 돈다 | `base/migrations/0001_initial.py:8-9`, `0002_auto_20170329_0055.py:6-7` | 데이터 · 전체 | 확인 |
| 코드 | 막음 | `edit_handlers`와 전용 패널이 5.0에서 제거됐다. `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel`은 `FieldPanel`로 바꿔야 한다 | `base/models.py:8-19`, `blog/models.py:13`·`:16`·`:18`, `breads/models.py:7-9`·`:14`, `locations/models.py:10`·`:13` | 페이지 모델 전체 | 확인 |
| 코드 | 위험 | `PageChooserPanel`은 3.0 노트에서 "`page_type` 없이 쓰면 `FieldPanel`로 바꿀 수 있다"고 했다. 제거는 읽은 페이지에 안 나왔다 | `base/models.py:13`, `:257`, `:269-277` | 홈 안내 단추 · 추천 구역 | 추측(제거 여부) |
| 코드 | 막음 | `Query`가 `wagtail.search`에서 `wagtail.contrib.search_promotions`로 옮겨졌다. 이 앱은 이미 설치돼 있다 | `search/views.py:4`, `settings/base.py:44`, 5.0·6.0 릴리스 노트 | 검색 | 확인 |
| 코드 | 막음 | `WAGTAILSEARCH_BACKENDS`의 `INDEX`가 8.0에서 `INDEX_PREFIX`로 바뀌었다 | `settings/base.py:182`, 8.0 릴리스 노트 | 검색 | 확인 |
| 코드 | 위험 | `StreamField`에 `use_json_field`가 없다. 5.0에서 필수가 됐고 6.0부터는 불필요하다. 저장 형식을 JSON으로 바꾸는 마이그레이션을 거쳐야 한다 | `base/models.py:124`, `:174`, `:306`, `:350`, `blog/models.py:70`, `breads/models.py:320`, `locations/models.py:577` | 모든 페이지 본문 | 확인 |
| 코드 | 위험 | 검색 색인은 본문(StreamField)을 포함한다. 6.0 노트에 StreamField의 검색 색인 옵션이 언급된다. 색인 재생성도 필요할 수 있다 | `blog/models.py:92`, `breads/models.py:363`, `locations/models.py:597` | 검색 | 추측 |
| 코드 | 위험 | 문의 폼의 제출 목록 처리 방식이 8.0에서 바뀌었다. `submissions_list_view_class`는 이제 동작하지 않는다 | `base/models.py:342`, 8.0 릴리스 노트 | 문의 | 확인. 이 저장소가 그 속성을 쓰지는 않는다 |
| 코드 | 위험 | 사이트맵이 8.1부터 모든 언어의 페이지를 담는다 | `settings/base.py:189`(`WAGTAIL_I18N_ENABLED`), `urls.py:22`, 8.1 릴리스 노트 | `/sitemap.xml` | 확인 |
| 코드 | 위험 | 자동 리다이렉트는 게시된 페이지를 옮기거나 이름을 바꿀 때만 만들어진다. 초안은 해당하지 않는다 | `settings/base.py:46`, `:87`, 8.1 릴리스 노트 | 옛 주소 이동 | 확인 |
| 코드 | 위험 | 외부 API v2는 8.1에서 변경이 없다. 8.2부터 경고, 9.0에서 제거가 예고됐다. `api_fields` 정의가 없어서 기본 항목만 나온다 | `bakerydemo/api.py:1-4`, `urls.py:23`, 8.1 릴리스 노트 | 외부 연동 API | 변경 없음은 확인. 항목이 단계마다 같은지는 추측 |
| 코드 | 위험 | Django 6.0 제거 항목 중 이 저장소가 쓰는 것은 못 찾았다. `DEFAULT_AUTO_FIELD`는 명시돼 있어 6.0 기본값 변경(`BigAutoField`)에 영향이 없다 | `settings/base.py:91`, Django 6.0 릴리스 노트 | 없음 | 확인 |
| 코드 | 위험 낮음 | `USE_L10N`은 Django 5.0에서 제거됐다. 남아 있어도 오류는 아닐 가능성이 크다 | `settings/base.py:152`, Django 5.0 릴리스 노트 | 없음 | 제거는 확인, 무해는 추측 |
| 템플릿 | 위험 | `self` 변수에 의존한다. 읽은 릴리스 노트에는 `self`에 관한 내용이 없었다 | `head.html:16-23`, `base.html:7`·`:12`, `header.html:27`, `navigation_tags.py`의 `breadcrumbs` | 메뉴 강조 · 이동 경로 · 탭 제목 | 추측 |
| 템플릿 | 위험 | 8.0부터 AVIF·WebP 이미지를 PNG로 바꾸지 않는다. 기존 이미지 확장자는 확인하지 못했다 | `{% image %}` 사용처 전반(`templates/blog/blog_index_page.html`, `breads_index_page.html` 등), 8.0 릴리스 노트 | 이미지가 있는 모든 화면 | 노트는 확인, 이 저장소 이미지에 해당하는지는 추측 |
| 템플릿 | 위험 | 태그 화면은 `page` 없이 직접 `render`해서 위 `self` 문제를 더 받는다 | `blog/models.py:183-198` | 블로그 태그 | 추측 |
| 프런트 | 위험 | 아이콘이 `wagtailfontawesome` CSS에 의존한다. 이 라이브러리를 바꾸거나 빼면 홈 아이콘과 바닥글 아이콘이 사라진다 | `head.html:30-31`, `breadcrumbs.html:11`, `includes/footer.html` | 이동 경로 · 바닥글 | 의존은 확인, 대체 시 영향은 추측 |
| 프런트 | 위험 낮음 | ☰ 메뉴는 정적 jQuery · Bootstrap 파일이 처리하고 Wagtail 판과 무관하다 | `header.html:8`, `base.html:42-43` | 메뉴 | 확인 |
| 프런트 | 위험 낮음 | 매장 지도는 외부 구글 지도 스크립트다. 업그레이드와 무관하지만 키가 코드에 박혀 있다 | `location_page.html:102`, `settings/base.py:176` | 매장 | 확인 |
| 데이터 | 위험 | DB는 SQLite 파일 하나이고 마이그레이션이 16개다. 문서도 업그레이드 전에 DB를 백업하라고 한다 | `settings/base.py:116-121`, `bakerydemo/*/migrations` | 데이터 | 확인 |
| 데이터 | 위험 | 초기 데이터 불러오기는 옛 필드 모양의 fixture를 읽는다. 새 판에서 불러오기가 되는지는 모른다 | `load_initial_data.py:41-42`, `base/fixtures/bakerydemo.json` | 데이터 | 추측 |
| 데이터 | 위험 | 단계마다 `makemigrations`가 실패할 수 있다. 문서가 직접 경고한다 | Upgrading Wagtail 문서 | 데이터 | 확인 |

## keep.md 기능별 위험 요약
- 메뉴 · 공통: `self`, `wagtail.core`, 아이콘 라이브러리에 걸려 있다.
- 홈 · 일반 페이지: `PageChooserPanel`과 본문 저장 형식이 위험하다.
- 블로그: 태그 라이브러리와 `self`가 위험하다. 목록 정렬 코드(`blog/models.py:173`) 자체는 바뀔 이유를 못 찾았다.
- 빵: 이미지와 본문이 위험하다. 원산지·종류 표시 코드는 위험을 못 찾았다.
- 매장: 영업 상태 코드는 위험을 못 찾았다. 이미지와 본문 문제는 같다.
- 검색: `Query` 임포트와 `INDEX_PREFIX`가 확실한 막음이다. 색인 재생성은 추측이다.
- 문의: 폼 코드 변화는 8.0 한 건이고 저장소가 쓰지는 않는다. 메일 쪽은 읽지 못했다.
- 외부 연동 API: 8.1까지는 변화가 없다고 문서에 나온다. 단계마다 항목이 같은지는 직접 비교해야 한다.
- 데이터: 가장 큰 위험은 JSON 형식 변환과 18단계 마이그레이션이다.

## 확인하지 못한 것
- PyPI의 `wagtailfontawesome`, `wagtailfontawesomesvg`, `wagtail-modeladmin`, `django-dotenv`, `django-modelcluster` 페이지는 접속 확인 화면에 막혀서 못 읽었다. 이 패키지들의 최신 판과 호환 범위는 모른다.
- Wagtail 8.1이 요구하는 Django · taggit · modelcluster · Pillow의 정확한 범위는 PyPI 페이지에 없었다.
- 앞서 "추정"이라 했던 `Query` 위치는 틀렸다. 확인해 보니 `wagtail.search`에서 `search_promotions`로 옮겨졌다.

## 출처
- https://docs.wagtail.org/en/latest/releases/upgrading.html
- https://docs.wagtail.org/en/latest/releases/8.0.html
- https://docs.wagtail.org/en/latest/releases/8.1.html
- https://docs.wagtail.org/en/latest/releases/6.0.html
- https://docs.wagtail.org/en/latest/releases/5.0.html
- https://docs.wagtail.org/en/latest/releases/3.0.html
- https://docs.djangoproject.com/en/6.0/releases/6.0/
- https://docs.djangoproject.com/en/5.0/releases/5.0/
- https://docs.djangoproject.com/en/5.1/releases/5.1/
- https://pypi.org/project/wagtail/
- https://pypi.org/project/django-debug-toolbar/
- https://pypi.org/project/django-taggit/
