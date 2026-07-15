from pathlib import Path

from app.backup_scheduler import backup_database
from app.core.config import settings
from app.oracle_sync import sync_oracle_data_job
from app.repositories.interface_repository import InterfaceRepository
from app.repositories.user_repository import UserRepository
from app.user_sync import sync_users_job


def test_sqlite_user_and_oracle_sync_flow(tmp_path: Path, monkeypatch) -> None:
    database = tmp_path / "handoff.db"
    monkeypatch.setattr(settings, "database_url", f"sqlite:///{database.as_posix()}")
    monkeypatch.setattr(settings, "demo_mode", True)

    users = UserRepository()
    users.init_schema()
    InterfaceRepository().init_schema()

    admin = users.authenticate("admin", "0000")
    assert admin is not None
    assert admin.role == "ADMIN"
    assert users.change_password("admin", "1234") is True
    assert users.authenticate("admin", "1234") is not None

    users_result = sync_users_job(
        [{"username": "operator", "role": "USER", "active": True}]
    )
    assert users_result["count"] == 1
    assert users.authenticate("operator", "0000") is not None

    result = sync_oracle_data_job()
    assert result["success"] is True
    assert result["count"] == 1
    rows = InterfaceRepository().list_interfaces(["HRD00409"])
    assert rows[0]["ifs_ids"] == "HRD00409,HRD00410"


def test_database_backup_uses_configured_sqlite_path(tmp_path: Path, monkeypatch) -> None:
    database = tmp_path / "po_pulse.db"
    database.write_bytes(b"sqlite-demo")
    backup_dir = tmp_path / "backup"
    monkeypatch.setattr(settings, "database_url", f"sqlite:///{database.as_posix()}")
    monkeypatch.setattr(settings, "backup_dir", str(backup_dir))

    target = backup_database()
    assert target is not None
    assert target.read_bytes() == b"sqlite-demo"
    assert target.parent == backup_dir
