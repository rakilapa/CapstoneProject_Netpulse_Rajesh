from typing import List, Optional, Protocol


class DeviceRepository(Protocol):
    def add_device(
        self,
        device_id: str,
        name: str,
        device_type: str,
        ip_address: str,
        status: str = "online",
    ) -> dict:
        ...

    def list_devices(self) -> List[dict]:
        ...

    def get_device(self, device_id: str) -> Optional[dict]:
        ...

    def update_status(self, device_id: str, new_status: str) -> Optional[dict]:
        ...

    def save_alert(self, alert: dict) -> None:
        ...

    def list_alerts(self) -> List[dict]:
        ...
