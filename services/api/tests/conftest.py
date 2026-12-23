import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

# Never use a developer's database or object store.
workspace = TemporaryDirectory()
os.environ.update(
    DATABASE_URL=f"sqlite:///{workspace.name}/test.db",
    MINIO_URL="localhost:9000", MINIO_ACCESS_KEY="test", MINIO_SECRET_KEY="test-secret",
    MQ_USER="test", MQ_PASSWORD="test", TEMP_IMAGES_DIR=workspace.name,
)

from app.api import router_admin, router_kiosk
from app.main import app
from app.services import storage_service


@pytest.fixture(scope="session", autouse=True)
def schema():
    command.upgrade(Config(str(Path(__file__).parents[1] / "alembic.ini")), "head")


@pytest.fixture
def client(tmp_path, monkeypatch):
    for router in (router_admin, router_kiosk):
        monkeypatch.setattr(router, "TEMP_DIR", str(tmp_path))
    monkeypatch.setattr(router_admin, "check_duplicate_face", lambda path: None)
    monkeypatch.setattr(router_admin.pika, "BlockingConnection", MagicMock())
    monkeypatch.setattr(storage_service, "upload_image_to_minio", lambda path, prefix: "test.jpg")
    return TestClient(app)
