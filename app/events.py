from datetime import datetime, timezone


def create_offline_alert(repository, device_id: str) -> None:
    message = f"Device {device_id} changed from online to offline"
    alert = {
        "device_id": device_id,
        "message": message,
        "timestamp": datetime.now(timezone.utc)
    }
    repository.save_alert(alert)
