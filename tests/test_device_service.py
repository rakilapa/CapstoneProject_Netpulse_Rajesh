import asyncio
import pytest
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe
from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError


@pytest.fixture
def repository():
    return InMemoryDeviceRepository()


@pytest.fixture
def service(repository):
    return DeviceService(repository)


def test_register_device(service, repository):
    device = service.register("RTR-101", "Branch Router", "router", "192.168.1.1")
    assert device["device_id"] == "RTR-101"
    assert device["status"] == "online"
    assert len(repository.list_devices()) == 1


def test_device_already_exists(service):
    service.register("RTR-101", "Branch Router", "router", "192.168.1.1")
    with pytest.raises(DeviceAlreadyExistsError):
        service.register("RTR-101", "Another Router", "router", "192.168.1.2")


def test_device_not_found(service):
    with pytest.raises(DeviceNotFoundError):
        service.get("NONEXISTENT")


def test_initial_offline_registration_no_alert(service, repository):
    service.register("RTR-101", "Branch Router", "router", "192.168.1.1", status="offline")
    alerts = repository.list_alerts()
    assert len(alerts) == 0


def test_online_to_offline_creates_alert(service, repository):
    service.register("RTR-101", "Branch Router", "router", "192.168.1.1", status="online")
    service.update_status("RTR-101", "offline")
    alerts = repository.list_alerts()
    assert len(alerts) == 1
    assert alerts[0]["device_id"] == "RTR-101"


def test_repeated_offline_no_new_alert(service, repository):
    service.register("RTR-101", "Branch Router", "router", "192.168.1.1", status="online")
    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "offline")
    alerts = repository.list_alerts()
    assert len(alerts) == 1


def test_offline_to_online_no_alert(service, repository):
    service.register("RTR-101", "Branch Router", "router", "192.168.1.1", status="offline")
    service.update_status("RTR-101", "online")
    alerts = repository.list_alerts()
    assert len(alerts) == 0


def test_list_devices(service):
    service.register("RTR-101", "Branch Router", "router", "192.168.1.1")
    service.register("SWI-201", "Core Switch", "switch", "192.168.1.2")
    devices = service.list()
    assert len(devices) == 2


def test_get_device(service):
    service.register("RTR-101", "Branch Router", "router", "192.168.1.1")
    device = service.get("RTR-101")
    assert device["device_id"] == "RTR-101"
    assert device["name"] == "Branch Router"


def test_empty_device_summary(service):
    summary = service.get_device_summary()
    assert summary["total_devices"] == 0
    assert summary["online_count"] == 0
    assert summary["offline_count"] == 0
    assert summary["device_types"] == []


def test_populated_device_summary(service):
    service.register("RTR-101", "Branch Router", "router", "192.168.1.1")
    service.register("RTR-102", "Backup Router", "router", "192.168.1.3")
    service.register("SW-102", "Floor Switch", "switch", "192.168.1.2")
    service.update_status("RTR-101", "offline")

    summary = service.get_device_summary()
    assert summary["total_devices"] == 3
    assert summary["online_count"] == 2
    assert summary["offline_count"] == 1
    assert summary["device_types"] == ["router", "switch"]


def test_device_types_sorted(service):
    service.register("SW-102", "Switch", "switch", "192.168.1.1")
    service.register("SRV-101", "Server", "server", "192.168.1.2")
    service.register("RTR-101", "Router", "router", "192.168.1.3")

    summary = service.get_device_summary()
    assert summary["device_types"] == ["router", "server", "switch"]


def test_simulate_device_probe():
    result = asyncio.run(simulate_device_probe("RTR-101"))
    assert result["device_id"] == "RTR-101"
    assert result["reachable"] is True
    assert result["simulated"] is True
