from typing import Optional, List, Dict
from copy import deepcopy
from datetime import datetime, timezone


class InMemoryDeviceRepository:
    def __init__(self):
        self._devices: Dict[str, dict] = {}
        self._alerts: List[dict] = []

    def add_device(self, device_id: str, name: str, device_type: str, ip_address: str, status: str = "online") -> dict:
        if device_id in self._devices:
            raise ValueError(f"Device {device_id} already exists")
        
        now = datetime.now(timezone.utc)
        device = {
            "device_id": device_id,
            "name": name,
            "device_type": device_type,
            "ip_address": ip_address,
            "status": status,
            "created_at": now,
            "updated_at": now
        }
        self._devices[device_id] = device
        return deepcopy(device)

    def list_devices(self) -> List[dict]:
        return [deepcopy(device) for device in self._devices.values()]

    def get_device(self, device_id: str) -> Optional[dict]:
        if device_id not in self._devices:
            return None
        return deepcopy(self._devices[device_id])

    def update_status(self, device_id: str, new_status: str) -> Optional[dict]:
        if device_id not in self._devices:
            return None
        
        self._devices[device_id]["status"] = new_status
        self._devices[device_id]["updated_at"] = datetime.now(timezone.utc)
        return deepcopy(self._devices[device_id])

    def save_alert(self, alert: dict) -> None:
        self._alerts.append(deepcopy(alert))

    def list_alerts(self) -> List[dict]:
        return [deepcopy(alert) for alert in self._alerts]
