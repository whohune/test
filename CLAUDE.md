# bakerydemo — 현행 판으로 올리기

이 저장소의 레거시 코드를 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다. 올린 뒤에도 지킬 기능은 `notes/request.md`의 「유지할 기능」 그대로다.

## 폴더

폴더마다 Claude의 권한이다.

| 폴더 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다 |
| `requirements/` | 묻고 고친다 |
| `.claude/` | 묻고 고친다 |
| `.venv/` | 고치지 않는다(2022년 원본 환경 — 기대값을 뽑는 기준) |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 이 저장소 폴더에서 실행한다.

| OS · 셸 | 앱 Python (목표 판 — `.venv-target`) |
|---|---|
| Windows PowerShell | `.\.venv-target\Scripts\python.exe` |
| Windows Git Bash | `.venv-target/Scripts/python.exe` |

- 서버: `.\.venv-target\Scripts\python.exe manage.py runserver 8040`
- 테스트: `.\.venv-target\Scripts\python.exe manage.py test`
- 원본 `.venv`(Python 3.10 · Wagtail 2.16)는 올리기 전 기준이다. 읽기와 실행(`manage.py check` · `test`)만 하고, 패키지를 설치하거나 지우지 않는다.
- 답과 보고는 한국어로 쓴다.

## 공통 규칙

- 목표 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값(`tests/expected/`)은 그대로 두고 멈춘다. 멈춘 자리에서 실패 내용을 보고한다.
- 커밋과 태그는 참여자가 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 내가 판단할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
