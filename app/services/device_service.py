from app.repositories.contracts import DeviceRepository
from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.events import create_offline_alert
from typing import List, Optional


class DeviceService:
    def __init__(self, repository: DeviceRepository):
        self.repository = repository

    def register(self, device_id: str, name: str, device_type: str, ip_address: str, status: str = "online") -> dict:
        try:
            return self.repository.add_device(device_id, name, device_type, ip_address, status)
        except ValueError:
            raise DeviceAlreadyExistsError(f"Device {device_id} already exists")

    def list(self) -> List[dict]:
        return self.repository.list_devices()

    def list_alerts(self) -> List[dict]:
        return self.repository.list_alerts()

    def get(self, device_id: str) -> dict:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(f"Device {device_id} not found")
        return device

    def update_status(self, device_id: str, new_status: str) -> dict:
        existing_device = self.repository.get_device(device_id)
        if existing_device is None:
            raise DeviceNotFoundError(f"Device {device_id} not found")
        
        old_status = existing_device["status"]
        updated_device = self.repository.update_status(device_id, new_status)
        
        if old_status == "online" and new_status == "offline":
            create_offline_alert(self.repository, device_id)
        
        return updated_device

    def get_device_summary(self) -> dict:
        devices = self.repository.list_devices()
        device_types = sorted(set(device["device_type"] for device in devices))
        
        return {
            "total_devices": len(devices),
            "online_count": len([d for d in devices if d["status"] == "online"]),
            "offline_count": len([d for d in devices if d["status"] == "offline"]),
            "device_types": device_types
        }
