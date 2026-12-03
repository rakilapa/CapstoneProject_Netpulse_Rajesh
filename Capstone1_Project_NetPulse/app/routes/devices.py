from fastapi import APIRouter, status
from app.models import DeviceCreate, DeviceResponse, StatusUpdate, AlertResponse, DeviceSummary
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe
from app.repositories.device_repository import InMemoryDeviceRepository
from typing import List

router = APIRouter()
_repository = InMemoryDeviceRepository()
_service = DeviceService(_repository)


@router.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
async def register_device(device: DeviceCreate) -> DeviceResponse:
    result = _service.register(
        device_id=device.device_id,
        name=device.name,
        device_type=device.device_type,
        ip_address=device.ip_address,
        status=device.status or "online"
    )
    return DeviceResponse(**result)


@router.get("/devices", response_model=List[DeviceResponse])
async def list_devices() -> List[DeviceResponse]:
    devices = _service.list()
    return [DeviceResponse(**device) for device in devices]


@router.get("/devices/summary", response_model=DeviceSummary)
async def get_device_summary() -> DeviceSummary:
    return DeviceSummary(**_service.get_device_summary())


@router.get("/devices/{device_id}", response_model=DeviceResponse)
async def get_device(device_id: str) -> DeviceResponse:
    device = _service.get(device_id)
    return DeviceResponse(**device)


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse)
async def update_device_status(device_id: str, status_update: StatusUpdate) -> DeviceResponse:
    device = _service.update_status(device_id, status_update.status)
    return DeviceResponse(**device)


@router.get("/devices/{device_id}/probe")
async def probe_device(device_id: str) -> dict:
    _service.get(device_id)
    return await simulate_device_probe(device_id)


@router.get("/alerts", response_model=List[AlertResponse])
async def list_alerts() -> List[AlertResponse]:
    alerts = _repository.list_alerts()
    return [AlertResponse(**alert) for alert in alerts]


@router.get("/health")
async def health_check():
    return {"status": "ok"}
