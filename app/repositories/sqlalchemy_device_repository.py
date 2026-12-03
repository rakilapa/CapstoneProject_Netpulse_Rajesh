from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow


def _ensure_timezone(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def _device_to_dict(row: DeviceRow) -> dict:
    return {
        "device_id": row.device_id,
        "name": row.name,
        "device_type": row.device_type,
        "ip_address": row.ip_address,
        "status": row.status,
        "created_at": _ensure_timezone(row.created_at),
        "updated_at": _ensure_timezone(row.updated_at),
    }


def _alert_to_dict(row: AlertRow) -> dict:
    return {
        "device_id": row.device_id,
        "message": row.message,
        "timestamp": _ensure_timezone(row.timestamp),
    }


class SQLAlchemyDeviceRepository:
    def __init__(self, session: Session):
        self.session = session

    def add_device(
        self,
        device_id: str,
        name: str,
        device_type: str,
        ip_address: str,
        status: str = "online",
    ) -> dict:
        existing = self.session.scalar(
            select(DeviceRow).where(DeviceRow.device_id == device_id)
        )
        if existing is not None:
            raise ValueError(f"Device {device_id} already exists")

        row = DeviceRow(
            device_id=device_id,
            name=name,
            device_type=device_type,
            ip_address=ip_address,
            status=status,
        )
        self.session.add(row)
        self.session.flush()
        return _device_to_dict(row)

    def list_devices(self) -> list[dict]:
        rows = self.session.scalars(
            select(DeviceRow).order_by(DeviceRow.created_at, DeviceRow.device_id)
        ).all()
        return [_device_to_dict(row) for row in rows]

    def get_device(self, device_id: str) -> Optional[dict]:
        row = self.session.scalar(
            select(DeviceRow).where(DeviceRow.device_id == device_id)
        )
        return _device_to_dict(row) if row is not None else None

    def update_status(self, device_id: str, new_status: str) -> Optional[dict]:
        row = self.session.scalar(
            select(DeviceRow).where(DeviceRow.device_id == device_id)
        )
        if row is None:
            return None

        row.status = new_status
        row.updated_at = datetime.now(timezone.utc)
        self.session.flush()
        return _device_to_dict(row)

    def save_alert(self, alert: dict) -> None:
        self.session.add(
            AlertRow(
                device_id=alert["device_id"],
                message=alert["message"],
                timestamp=alert["timestamp"],
            )
        )
        self.session.flush()

    def list_alerts(self) -> list[dict]:
        rows = self.session.scalars(select(AlertRow).order_by(AlertRow.id)).all()
        return [_alert_to_dict(row) for row in rows]
