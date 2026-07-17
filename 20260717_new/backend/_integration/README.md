# Backend 기존 프로젝트 연결

## `code/router.py`

기능 Router를 `/api/new-features` 아래에 합칩니다. 목적지:

```text
backend/app/NEW_Features_20260716/router.py
```

## `code/bootstrap.py`

Schema, Lock Table, 기준 데이터, Demo Metric을 초기화합니다. 목적지:

```text
backend/app/NEW_Features_20260716/bootstrap.py
```

## `current_project_files`

현재 검증된 기존 파일의 스냅샷입니다. 사내망 파일을 통째로 덮어쓰지 말고 다음 변경만 병합합니다.

### main.py

```python
from app.NEW_Features_20260716.bootstrap import init_new_features
from app.NEW_Features_20260716.router import router as new_features_router

init_new_features()                 # lifespan
app.include_router(new_features_router)
```

### config.py

`NEW_COLLECTOR_*`, `NEW_MESSAGE_RETENTION_HOURS`, `NEW_LONG_RUNNING_MINUTES` 설정과 `new_collector_sids` Property를 추가합니다.

### scheduler.py

두 설정이 모두 True일 때만 Collector를 등록합니다.

```dotenv
ENABLE_SCHEDULER=true
NEW_COLLECTOR_SCHEDULER_ENABLED=true
```

실 PO 수동 검증 전에는 둘 중 Collector 설정을 반드시 `false`로 둡니다.

