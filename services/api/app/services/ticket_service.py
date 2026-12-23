from sqlalchemy.orm import Session
from app.models import models

def get_attendee_by_ticket(db: Session, ticket_code: str) -> models.Attendee | None:
    """
    Lay thong tin khach hang dua vao ma ve
    """
    return db.query(models.Attendee).filter(models.Attendee.ticket_code == ticket_code).first()


def check_in(db: Session, ticket_code: str, image_url: str | None) -> dict:
    # Serialize competing gates on PostgreSQL. Commit before replying to the kiosk.
    attendee = (db.query(models.Attendee)
                .filter_by(ticket_code=ticket_code)
                .populate_existing().with_for_update().first())
    if attendee is None:
        db.rollback()
        return {"status": "error", "message": "Lỗi đồng bộ dữ liệu!"}

    name = attendee.name
    used = attendee.is_checked_in
    attendee.is_checked_in = True
    db.add(models.CheckInLog(
        attendee_id=attendee.id,
        status="Cảnh báo: Vé đã dùng" if used else "Hợp lệ",
        image_url=image_url,
    ))
    db.commit()
    if used:
        return {"status": "error", "access": "denied",
                "message": f"CẢNH BÁO: Vé của {name} đã được sử dụng!"}
    return {"status": "success", "access": "granted", "name": name,
            "message": f"Hợp lệ: Xin chào {name}"}
