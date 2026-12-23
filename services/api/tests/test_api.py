import json
from pathlib import Path
from types import SimpleNamespace

from app.api import router_admin, router_kiosk


def register(client, code):
    return client.post(
        "/admin/add_attendee",
        data={"name": "An", "ticket_code": code},
        files={"file": ("avatar.jpg", b"mock-image", "image/jpeg")},
    ).json()


def test_health(client):
    assert client.get("/").json()["status"] == "success"


def test_registration_and_duplicate(client):
    assert register(client, "VIP01")["status"] == "success"
    publish = router_admin.pika.BlockingConnection.return_value.channel.return_value.basic_publish
    assert register(client, "VIP01")["status"] == "error"
    publish.assert_called_once()
    job = json.loads(publish.call_args.kwargs["body"])
    assert job["ticket_code"] == "VIP01"
    assert Path(job["image_path"]).read_bytes() == b"mock-image"
    assert sum(a["ticket_code"] == "VIP01" for a in client.get("/admin/attendees").json()) == 1


def test_invalid_face(client, monkeypatch, tmp_path):
    monkeypatch.setattr(router_admin, "check_duplicate_face", lambda path: "NO_FACE")
    assert register(client, "INVALID")["status"] == "error"
    router_admin.pika.BlockingConnection.assert_not_called()
    assert not list(tmp_path.iterdir())


def test_anonymous_log(client):
    payload = {"status": "Camera bị che", "image_data": "data:image/jpeg;base64,YQ=="}
    assert client.post("/log_security", json=payload).json()["status"] == "success"
    assert any(log["attendee_id"] is None for log in client.get("/admin/logs").json())


def test_scan_and_reuse(client, monkeypatch):
    guest = register(client, "SCAN")
    match = SimpleNamespace(payload={"ticket_code": "SCAN"})
    results = iter([[], [match], [match]])
    monkeypatch.setattr(router_kiosk, "process_face_recognition", lambda path: next(results))
    with client.websocket_connect("/ws/scan") as ws:
        for key, expected in [("status", "failed"), ("access", "granted"), ("access", "denied")]:
            ws.send_text("data:image/jpeg;base64,YQ==")
            assert ws.receive_json()[key] == expected
    logs = client.get("/admin/logs").json()
    assert sum(log["attendee_id"] == guest["id"] for log in logs) == 2


def test_profile_link_is_signed_on_read():
    from urllib.parse import urlsplit, parse_qs
    from app.core.config import settings
    from app.services.storage_service import image_link

    url = image_link(f"http://minio:9000/{settings.BUCKET_NAME}/profiles/test.jpg")
    parts = urlsplit(url)
    assert parts.netloc == urlsplit(settings.MINIO_PUBLIC_URL).netloc
    query = parse_qs(parts.query)
    assert query["X-Amz-Expires"] == ["600"]
    assert query["X-Amz-Signature"]
