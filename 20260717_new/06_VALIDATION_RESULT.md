# 패키지 검증 결과

검증일: 2026-07-17 Asia/Seoul

## 패키지 구조

```text
전체 파일: 105
Markdown: 42
Python: 45
TSX: 9
TypeScript: 5
기능 README: 16/16
호출/API 계약을 포함한 기능 README: 16/16
```

## 원본 동일성

실행 프로젝트와 이식 패키지의 주요 코드 51개를 SHA-256으로 비교했습니다.

```text
Compared: 51
Mismatches: 0
```

따라서 `code` 파일은 설명을 위해 재작성한 유사 코드가 아니라 현재 테스트된 원본 코드의 동일 스냅샷입니다.

## Python 문법

패키지 내 Python 45개 파일을 AST Parse했습니다.

```text
AST_OK=45
```

## 원본 프로젝트 회귀 테스트

Backend:

```text
13 passed
```

경고 1개는 기존 FastAPI TestClient의 `httpx` 전환 관련 Deprecation이며 기능 실패가 아닙니다.

Frontend:

```text
eslint: success
vinext production build: success
node test: 2 passed
```

## 버전 주의

현재 제공된 검증 Runtime은 Python 3.12.13이었습니다. 프로젝트 목표와 `pyproject.toml`은 Python `==3.11.7`이므로 내부망에서 다음을 다시 실행해야 합니다.

```powershell
python --version
python -m pytest -q
python scripts\benchmark_new_features.py
```

Python 3.11.7 결과를 이 문서에 추가한 뒤 실 SAP 연결 단계로 넘어갑니다.
