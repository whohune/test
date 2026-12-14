# 문제 기록 (초안)

목표: Wagtail 8.1 · Django 6 · Python 3.12로 올리고, 유저가 쓰는 기능(notes/keep.md)은 그대로 둔다.
출처: notes/request.md · notes/gap.md · notes/keep.md. 코드는 고치지 않았다.
이 파일은 초안이다. 무엇을 올릴지(작업으로 삼을지)는 고른다.

읽는 법
- 근거의 「확인」은 문서나 코드로 확인한 것, 「추측」은 직접 확인하지 못한 것이다. 출처 표시는 gap.md를 따랐다.
- 「완료 상태」는 문제가 풀렸다고 볼 상태다.
- 「확인 방법」은 직접 해 볼 수 있는 것이다. 명령은 저장소 폴더에서 실행하고, 화면 확인은 앱을 띄운 뒤 한다.

## 한눈에 보기

| ID | 문제 | 분류 | 구분 | 함께 풀어야 하는 문제 |
|---|---|---|---|---|
| P-01 | 18단계 업그레이드 경로와 Python 전환 | 패키지 | 막음 | P-02, P-03, P-05 |
| P-02 | 요구 파일이 옛 판에 고정돼 있다 | 패키지 | 막음 | P-01 |
| P-03 | `wagtail.core` 임포트(코드 · 마이그레이션) | 코드 | 막음 | P-01, P-04, P-05 |
| P-04 | 패널 클래스 제거 | 코드 | 막음 | P-03 |
| P-05 | 본문 저장 형식(StreamField JSON) 변환 | 코드 · 데이터 | 위험 | P-01, P-03 |
| P-06 | 검색: `Query` 위치 · `INDEX` 이름 · 색인 | 코드 | 막음 | P-15 |
| P-07 | `modeladmin`이 본체에서 빠졌다 | 패키지 | 막음 | P-01 |
| P-08 | `wagtailfontawesome`가 모든 화면에 걸려 있다 | 패키지 · 프런트 | 막음 | 없음 |
| P-09 | 디버그 도구가 앱 시작에 걸려 있다 | 패키지 | 막음 | P-01 |
| P-10 | 블로그 태그: taggit 호환과 태그 화면 | 패키지 · 코드 | 막음 | P-11 |
| P-11 | 템플릿이 `self` 변수에 의존한다 | 템플릿 | 위험 | P-10 |
| P-12 | 이미지: Pillow와 AVIF · WebP 변환 | 패키지 · 템플릿 | 막음 · 위험 | 없음 |
| P-13 | `/sitemap.xml`이 모든 언어 페이지를 담는다 | 코드 | 위험 | 없음 |
| P-14 | 외부 API 응답이 단계마다 같은지 | 코드 | 위험 | P-01 |
| P-15 | 운영 설정과 운영용 의존성 | 패키지 · 코드 | 막음 | P-06 |
| P-16 | 데이터 보존(페이지 · 이미지) | 데이터 | 위험 | P-01, P-05 |

## 함께 풀어야 하는 묶음
- **묶음 A: P-01 · P-02 · P-03 · P-04 · P-05 · P-16.** 같은 파일(각 앱의 `models.py`, 마이그레이션)을 같은 판 구간(Wagtail 5.0)에서 고친다. 단계 순서(P-01)가 정해져야 나머지가 언제 풀리는지 정해진다. 본문 저장 형식(P-05)은 마이그레이션 임포트(P-03)가 풀려야 돌릴 수 있고, 결과는 데이터 보존(P-16)으로 확인한다.
- **묶음 B: P-06 · P-15.** 검색 설정(`INDEX` → `INDEX_PREFIX`)과 운영 검색 백엔드가 같은 설정 항목을 건드린다.
- **묶음 C: P-10 · P-11.** 태그 화면이 `page` 없이 직접 그려서 `self` 의존(P-11)을 더 크게 받는다.
- 나머지(P-07 · P-08 · P-09 · P-12 · P-13 · P-14)는 따로 풀 수 있다. 다만 P-07 · P-09는 앱이 시작되는 조건이라 P-01 단계와 판이 맞아야 한다.

---

## P-01 18단계 업그레이드 경로와 Python 전환
- **분류 · 구분:** 패키지 · 막음. 묶음 A.
- **근거:** 공식 문서는 한 기능 릴리스씩 올리라고 하고, 한 번에 올리면 `makemigrations`가 실패하기 쉽다고 한다(확인). 지원 표에 나온 판만 세어도 2.16에서 8.1까지 18단계다(확인). Python 3.12는 Wagtail 5.2부터 지원이고 8.1은 3.11 이상을 요구한다(확인). 지금 `.venv`는 3.10이고 `runtime.txt:1`은 3.10.2, `Dockerfile:1`은 3.9다.
- **영향 기능:** 전체.
- **완료 상태:** 단계 순서(어느 판에서 어느 Python을 쓰는지)가 문서로 정해져 있고, 각 단계에서 `migrate`가 오류 없이 끝난다. 마지막에 Python 3.12에서 Wagtail 8.1 · Django 6로 서버가 뜬다.
- **확인 방법:** 각 단계 끝에 `python manage.py check`와 `python manage.py migrate`가 오류 없이 끝나는지 본다. 마지막에 `py -3.12 ..\setup\kituv.py pip list -p .venv`로 wagtail 8.1.x · django 6.x가 보이는지 본다.

## P-02 요구 파일이 옛 판에 고정돼 있다
- **분류 · 구분:** 패키지 · 막음. 묶음 A.
- **근거:** `requirements/base.txt:1`(Django 4.0만), `:3`(Wagtail 2.16만). Wagtail 8.1.1은 Django 5.2 · 6.0 · 6.1을 요구한다(확인).
- **영향 기능:** 전체.
- **완료 상태:** `requirements/`의 범위가 8.1 · Django 6 · Python 3.12와 충돌하지 않고, 새 환경에 설치해서 의존성 충돌이 나지 않는다.
- **확인 방법:** 빈 환경에서 `pip install -r requirements.txt`를 하고 `pip check`가 문제 없다고 하는지 본다.

## P-03 `wagtail.core` 임포트(코드 · 마이그레이션)
- **분류 · 구분:** 코드 · 막음. 묶음 A.
- **근거:** `wagtail.core`는 5.0에서 제거됐다(확인). 코드: `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9`·`:11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/blocks.py:3`, `base/management/commands/load_initial_data.py:8`, `urls.py:9`, `settings/base.py:60`. 마이그레이션: `base/migrations/0001_initial.py:8-9`, `0002_auto_20170329_0055.py:6-7`.
- **영향 기능:** 전체, 데이터.
- **완료 상태:** `grep -rn "wagtail.core"`가 코드와 마이그레이션 어디에서도 나오지 않고, 앱이 시작되고 `migrate`가 돈다.
- **확인 방법:** `grep -rn "wagtail\.core" bakerydemo`가 비어 있는지 본다. `python manage.py check`가 통과하는지 본다.

## P-04 패널 클래스 제거
- **분류 · 구분:** 코드 · 막음. 묶음 A.
- **근거:** `wagtail.admin.edit_handlers`는 5.0에서 제거됐고 `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel`도 같이 제거됐다(확인). 사용처: `base/models.py:8-19`, `blog/models.py:13`·`:16`·`:18`, `breads/models.py:7-9`·`:14`, `locations/models.py:10`·`:13`. `PageChooserPanel`(`base/models.py:13`, `:257`, `:269-277`)은 제거 여부를 읽은 페이지에서 찾지 못했다(추측).
- **영향 기능:** 홈(안내 단추 · 추천 구역)을 포함한 모든 페이지 종류의 편집 화면. 유저 화면에는 직접 안 보이지만 모델이 불러와지지 않으면 앱이 안 뜬다.
- **완료 상태:** 모든 페이지 모델이 새 판에서 불러와지고, 관리 화면에서 홈 · 블로그 · 빵 · 매장 페이지의 편집 화면이 열린다.
- **확인 방법:** `python manage.py check`. 관리 화면에서 홈 페이지 편집을 열어 안내 단추 연결 칸과 추천 구역 칸이 보이는지 본다.

## P-05 본문 저장 형식(StreamField JSON) 변환
- **분류 · 구분:** 코드 · 데이터 · 위험. 묶음 A.
- **근거:** `StreamField`에 `use_json_field`가 없다. 5.0에서 필수가 됐고 6.0부터는 불필요하다. 저장 형식을 JSON으로 바꾸는 마이그레이션이 필요하다(확인). 사용처: `base/models.py:124`, `:174`, `:306`, `:350`, `blog/models.py:70`, `breads/models.py:320`, `locations/models.py:577`.
- **영향 기능:** 모든 페이지의 본문(홈 · 일반 · 블로그 · 빵 · 매장), 검색.
- **완료 상태:** 변환 전과 후에 같은 페이지를 열면 본문 글 · 이미지 · 인용 · 동영상이 그대로 보이고, 새 마이그레이션이 더 생기지 않는다(`makemigrations --check`가 깨끗하다).
- **확인 방법:** 변환 전에 본문이 있는 페이지 몇 개(블로그 글 · 빵 · 매장 · About)의 화면을 저장해 두고, 변환 후 같은 주소와 비교한다. `python manage.py makemigrations --check --dry-run`.

## P-06 검색: `Query` 위치 · `INDEX` 이름 · 색인
- **분류 · 구분:** 코드 · 막음(두 건) · 위험(색인). 묶음 B.
- **근거:** `Query`가 `wagtail.search`에서 `wagtail.contrib.search_promotions`로 옮겨졌다. `search/views.py:4`가 옛 위치를 쓰고, 그 앱은 이미 설치돼 있다(`settings/base.py:44`)(확인). `INDEX`가 8.0에서 `INDEX_PREFIX`로 바뀌었다. `settings/base.py:182`가 옛 이름이다(확인). 색인이 본문을 포함하고(`blog/models.py:92`, `breads/models.py:363`, `locations/models.py:597`) 올린 뒤 색인 재생성이 필요할 수 있다(추측).
- **영향 기능:** 검색 전체(블로그 글 · 빵 · 매장 결과, 빈 결과, 쪽 넘김).
- **완료 상태:** keep.md의 검색 5줄이 올리기 전과 같이 동작한다. 같은 단어로 같은 결과가 나온다.
- **확인 방법:** 올리기 전에 단어 3~4개(블로그 · 빵 · 매장에 각각 있는 단어, 결과 없는 단어)로 검색한 결과를 적어 두고, 올린 뒤 같은 단어로 비교한다. 결과가 비면 `python manage.py update_index` 뒤에 다시 해 본다.

## P-07 `modeladmin`이 본체에서 빠졌다
- **분류 · 구분:** 패키지 · 막음. 묶음 없음(P-01 단계 6.0과 맞춰야 한다).
- **근거:** `wagtail.contrib.modeladmin`은 6.0에서 제거돼 별도 패키지 `wagtail-modeladmin`이 됐다(확인). 사용처: `settings/base.py:57`, `base/wagtail_hooks.py:1-2`, `:71-72`. 새 패키지의 호환 범위는 못 읽었다(추측).
- **영향 기능:** 유저 화면에는 직접 없다. 앱이 시작되지 않는 조건이라 전체가 막힌다.
- **완료 상태:** 앱이 시작되고, 관리 화면의 빵 분류(원산지 · 종류 · 재료)와 사람 · 바닥글 메뉴가 열린다.
- **확인 방법:** `python manage.py check`. 관리 화면에서 "Bread Categories"와 "Bakery Misc" 메뉴가 열리는지 본다.

## P-08 `wagtailfontawesome`가 모든 화면에 걸려 있다
- **분류 · 구분:** 패키지 · 프런트 · 막음.
- **근거:** `requirements/base.txt:4`(1.2 미만), `settings/base.py:65`. 모든 화면의 `templates/includes/head.html:30-31`이 이 라이브러리를 읽는다. 이동 경로 홈 아이콘(`breadcrumbs.html:11`)과 바닥글 아이콘(`includes/footer.html`)이 그 CSS에 의존한다. 새 Wagtail과 맞는지는 못 읽었다(추측, PyPI 페이지가 막혔다).
- **영향 기능:** 메뉴 · 공통(모든 화면), 이동 경로, 바닥글 링크 3개.
- **완료 상태:** 모든 화면이 오류 없이 뜨고, 홈 아이콘과 바닥글 아이콘 3개가 올리기 전처럼 보인다.
- **확인 방법:** 홈과 블로그 글 화면을 열어 500이 안 나는지, 이동 경로의 홈 아이콘과 맨 아래 아이콘이 보이는지 본다.

## P-09 디버그 도구가 앱 시작에 걸려 있다
- **분류 · 구분:** 패키지 · 막음.
- **근거:** `requirements/base.txt:5`(4 미만 고정). 최신 9.0.0은 Django 5.2 이상이다(확인). `settings/base.py:66`, `:78`, `urls.py:5`, `:24`가 무조건 쓴다.
- **영향 기능:** 전체(앱이 시작되지 않는 조건).
- **완료 상태:** Django 6에서 앱이 시작되고 `/__debug__/` 관련 설정이 오류를 내지 않는다.
- **확인 방법:** `python manage.py check`. 서버를 띄워 홈이 열리는지 본다.

## P-10 블로그 태그: taggit 호환과 태그 화면
- **분류 · 구분:** 패키지 · 코드 · 막음. 묶음 C.
- **근거:** django-taggit 7.0.0은 Django 5.2 이상을 요구한다(확인). 8.1이 요구하는 taggit 범위는 못 찾았다(추측). 사용처: `blog/models.py`의 `ClusterTaggableManager`. 태그 화면은 `page` 없이 직접 그린다(`blog/models.py:183-198`).
- **영향 기능:** 블로그 태그 5줄(태그 목록 · 태그 누르기 · 글의 태그 단추 · 없는 태그 안내).
- **완료 상태:** keep.md 블로그 영역의 태그 줄이 올리기 전과 같이 동작한다.
- **확인 방법:** 블로그 목록에서 태그를 눌러 그 태그의 글만 남는지, 글 화면의 "Tagged with" 단추가 보이는지, `/blog/tags/없는태그/`가 블로그 목록으로 돌아오며 안내가 뜨는지 본다.

## P-11 템플릿이 `self` 변수에 의존한다
- **분류 · 구분:** 템플릿 · 위험(추측). 묶음 C.
- **근거:** `head.html:16-23`, `base.html:7`·`:12`, `header.html:27`, `navigation_tags.py`의 `breadcrumbs`. 읽은 릴리스 노트에는 `self`에 관한 내용이 없었다(추측).
- **영향 기능:** 위 메뉴 강조, 이동 경로, 탭 제목.
- **완료 상태:** 메뉴 강조 · 이동 경로 · 탭 제목이 올리기 전과 같다.
- **확인 방법:** 블로그 글 화면에서 위 메뉴의 Blog 항목이 강조되는지, 이동 경로가 나오는지, 탭 제목이 페이지 제목인지 본다. 홈에서는 이동 경로가 안 나와야 한다.

## P-12 이미지: Pillow와 AVIF · WebP 변환
- **분류 · 구분:** 패키지(막음, 추측) · 템플릿(위험, 추측).
- **근거:** 설치된 Pillow 9.5.0은 Python 3.12용 배포판이 없을 것이다(추측). 8.0부터 AVIF · WebP를 PNG로 바꾸지 않는다(확인). 기존 이미지 확장자는 확인하지 못했다. `{% image %}` 사용처: `templates/blog/blog_index_page.html`, `breads/breads_index_page.html` 등.
- **영향 기능:** 이미지가 있는 모든 화면(데이터 영역의 "이미지가 깨지지 않고 보인다").
- **완료 상태:** 이미지가 있는 화면에서 이미지가 깨지지 않고 보인다.
- **확인 방법:** 홈 · 블로그 목록 · 빵 목록 · 매장 목록을 열어 이미지가 모두 보이는지 본다. `bakerydemo/media/images`의 파일 확장자에 webp · avif가 있는지도 본다.

## P-13 `/sitemap.xml`이 모든 언어 페이지를 담는다
- **분류 · 구분:** 코드 · 위험.
- **근거:** 8.1부터 `WAGTAIL_I18N_ENABLED`가 켜져 있으면 모든 언어의 페이지가 사이트맵에 들어간다(확인). `settings/base.py:189`, `urls.py:22`.
- **영향 기능:** 메뉴 · 공통의 `/sitemap.xml` 줄.
- **완료 상태:** 사이트맵 항목이 올리기 전과 같거나, 달라진 부분을 알고 받아들이기로 정했다.
- **확인 방법:** 올리기 전에 `/sitemap.xml`을 저장해 두고, 올린 뒤 주소 수와 내용을 비교한다.

## P-14 외부 API 응답이 단계마다 같은지
- **분류 · 구분:** 코드 · 위험. 묶음 없음(P-01 단계와 맞춘다).
- **근거:** v2 API는 8.1에서 변경이 없다고 문서에 나온다(확인). `api_fields` 정의가 없어 기본 항목만 나온다(`bakerydemo/api.py:1-4`, `urls.py:23`). 중간 단계에서 기본 항목이 같은지는 못 확인했다(추측).
- **영향 기능:** 외부 연동 API 5줄. 요청의 "항목 이름과 값이 그대로다".
- **완료 상태:** `/api/v2/pages/` · `/pages/<id>/` · `/images/` · `/documents/` 응답의 항목 이름과 값이 올리기 전과 같다.
- **확인 방법:** 올리기 전에 네 주소의 응답을 파일로 저장해 두고, 올린 뒤 같은 주소의 응답과 비교한다(`diff` 또는 JSON 비교).

## P-15 운영 설정과 운영용 의존성
- **분류 · 구분:** 패키지 · 코드 · 막음(운영 환경). 묶음 B.
- **근거:** Elasticsearch 5 백엔드는 6.0에서 제거됐다(확인). `requirements/production.txt:2`, `settings/production.py:51`, `:54`. 나머지 낡은 의존성(`production.txt:3`·`:6`·`:7`·`:9`)의 3.12 · Django 6 지원은 못 읽었다(추측).
- **영향 기능:** 운영 환경의 검색. 개발 환경(DB 검색)은 해당 없다.
- **완료 상태:** `settings.production`으로 앱이 시작되고 운영용 의존성이 설치된다.
- **확인 방법:** `DJANGO_SETTINGS_MODULE=bakerydemo.settings.production`으로 `python manage.py check`. 운영용 요구 파일로 새 환경에 설치해 본다.

## P-16 데이터 보존(페이지 · 이미지)
- **분류 · 구분:** 데이터 · 위험. 묶음 A.
- **근거:** DB는 SQLite 파일 하나(`settings/base.py:116-121`)이고 마이그레이션이 16개다. 문서도 업그레이드 전 DB 백업을 권한다(확인).
- **영향 기능:** 데이터 2줄(페이지와 이미지가 그대로).
- **완료 상태:** 올린 뒤 페이지 수 · 이미지 수 · 각 페이지의 제목과 게시 상태가 올리기 전과 같다. 이미지 파일이 그대로 있다.
- **확인 방법:** 올리기 전에 DB 파일과 `bakerydemo/media`를 복사해 두고 페이지 수 · 이미지 수를 센다(예: `python manage.py shell`에서 `Page.objects.count()`, `Image.objects.count()`). 올린 뒤 같은 수가 나오는지 본다.

---

## 올리지 않은 줄

| gap.md의 줄 | 이유 |
|---|---|
| Django 6.0 제거 항목 중 이 저장소가 쓰는 것 | 쓰는 항목을 못 찾았고 `DEFAULT_AUTO_FIELD`가 명시돼 있어 기본값 변경 영향도 없다 |
| `USE_L10N`(`settings/base.py:152`) 제거 | 값이 남아 있어도 오류가 아닐 가능성이 크다. 기능 영향이 없다 |
| ☰ 메뉴가 정적 jQuery · Bootstrap에 의존 | Wagtail 판과 무관한 정적 파일이다 |
| 매장 지도가 외부 구글 스크립트에 의존 | 업그레이드와 무관하다. 코드에 박힌 키는 별개 문제다 |
| 문의 폼의 `submissions_list_view_class` 변경(8.0) | 이 저장소가 그 속성을 쓰지 않는다 |
| 자동 리다이렉트가 게시된 페이지에서만 만들어진다(8.1) | 이미 만들어진 옛 주소 이동은 그대로 동작한다. 바뀌는 것은 편집자가 새로 만들 때뿐이다 |
| 초기 데이터 불러오기(`load_initial_data.py:41-42`)의 fixture 호환 | 올린 뒤에도 기존 DB를 쓰는 것이 목표라 keep.md 기능이 아니다. 데이터를 새로 채울 때만 문제가 된다(추측) |
| API v2가 8.2부터 경고, 9.0에서 제거 예고 | 목표인 8.1 범위 밖이다. 8.1에서는 변경이 없다 |
| 본문 검색 색인 옵션(`blog/models.py:92` 등) | P-06에 합쳤다 |
| `PageChooserPanel` 제거 여부 | P-04에 합쳤다 |
| 단계마다 `makemigrations`가 실패할 수 있다는 경고 | P-01에 합쳤다 |
| 지원 표상 Python 전환 필요 | P-01에 합쳤다 |

## 아직 모르는 것
- PyPI의 `wagtailfontawesome`, `wagtailfontawesomesvg`, `wagtail-modeladmin`, `django-dotenv`, `django-modelcluster` 페이지는 접속 확인 화면에 막혀 못 읽었다. P-07 · P-08의 해결 방법은 이 패키지들의 최신 판을 보고 정해야 한다.
- Wagtail 8.1이 요구하는 Django · taggit · modelcluster · Pillow의 정확한 범위는 확인하지 못했다.
- 앱은 한 번도 실행해 보지 않았다. keep.md도 아직 브라우저에서 확인하기 전의 목록이다.
