"""Run only against a migrated, disposable PostgreSQL database."""
import os
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.models import Attendee, CheckInLog
from app.services.ticket_service import check_in


@pytest.mark.skipif(not os.getenv("TEST_POSTGRES_URL"), reason="requires disposable PostgreSQL")
def test_concurrent_gates():
    engine = create_engine(os.environ["TEST_POSTGRES_URL"])
    assert engine.dialect.name == "postgresql"
    session = sessionmaker(bind=engine)
    code = uuid4().hex

    def scan(_):
        with session() as db:
            return check_in(db, code, None)["access"]

    with session.begin() as db:
        guest = Attendee(name="Concurrency test", ticket_code=code)
        db.add(guest)
        db.flush()
        guest_id = guest.id
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(scan, range(4)))
        assert sorted(results) == ["denied", "denied", "denied", "granted"]
        with session() as db:
            assert db.query(CheckInLog).filter_by(attendee_id=guest_id).count() == 4
    finally:
        with session.begin() as db:
            db.delete(db.get(Attendee, guest_id))
        engine.dispose()
