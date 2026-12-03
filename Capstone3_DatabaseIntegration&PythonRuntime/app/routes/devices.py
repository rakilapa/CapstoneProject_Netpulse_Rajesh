from fastapi import APIRouter, Depends, status
from starlette.concurrency import run_in_threadpool

from app.dependencies import get_device_service
from app.models import DeviceCreate, DeviceResponse, StatusUpdate, AlertResponse, DeviceSummary
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe
from typing import List

router = APIRouter()


@router.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def register_device(
    device: DeviceCreate,
    service: DeviceService = Depends(get_device_service, scope="function"),
) -> DeviceResponse:
    result = service.register(
        device_id=device.device_id,
        name=device.name,
        device_type=device.device_type,
        ip_address=device.ip_address,
        status=device.status or "online"
    )
    return DeviceResponse(**result)


@router.get("/devices", response_model=List[DeviceResponse])
def list_devices(
    service: DeviceService = Depends(get_device_service, scope="function"),
) -> List[DeviceResponse]:
    devices = service.list()
    return [DeviceResponse(**device) for device in devices]


@router.get("/devices/summary", response_model=DeviceSummary)
def get_device_summary(
    service: DeviceService = Depends(get_device_service, scope="function"),
) -> DeviceSummary:
    return DeviceSummary(**service.get_device_summary())


@router.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(
    device_id: str,
    service: DeviceService = Depends(get_device_service, scope="function"),
) -> DeviceResponse:
    device = service.get(device_id)
    return DeviceResponse(**device)


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_device_status(
    device_id: str,
    status_update: StatusUpdate,
    service: DeviceService = Depends(get_device_service, scope="function"),
) -> DeviceResponse:
    device = service.update_status(device_id, status_update.status)
    return DeviceResponse(**device)


@router.get("/devices/{device_id}/probe")
async def probe_device(
    device_id: str,
    service: DeviceService = Depends(get_device_service, scope="function"),
) -> dict:
    await run_in_threadpool(service.get, device_id)
    return await simulate_device_probe(device_id)


@router.get("/alerts", response_model=List[AlertResponse])
def list_alerts(
    service: DeviceService = Depends(get_device_service, scope="function"),
) -> List[AlertResponse]:
    alerts = service.list_alerts()
    return [AlertResponse(**alert) for alert in alerts]


@router.get("/health")
async def health_check():
    return {"status": "ok"}
