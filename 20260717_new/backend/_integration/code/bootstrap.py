from __future__ import annotations

from app.NEW_Features_20260716.repository import NewFeatureRepository
from app.core.config import settings
from app.shared_20260716.scheduler_lock import init_lock_schema


def init_new_features() -> None:
    repository = NewFeatureRepository()
    init_lock_schema()
    repository.init_schema()
    repository.seed_reference_data()
    if settings.demo_mode:
        repository.seed_demo_metrics()

