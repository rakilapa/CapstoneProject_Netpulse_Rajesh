import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, create_session_dependency
from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService


@pytest.fixture
def session_factory(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test-netpulse.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    yield factory
    engine.dispose()


def test_crud_summary_and_domain_errors(session_factory):
    with session_factory() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        router = service.register(
            "RTR-101", "Branch Router", "router", "192.168.10.1"
        )
        service.register("SW-102", "Floor Switch", "switch", "192.168.10.2")

        assert router["status"] == "online"
        assert service.get("RTR-101")["name"] == "Branch Router"
        assert len(service.list()) == 2

        updated = service.update_status("RTR-101", "offline")
        assert updated["status"] == "offline"
        assert service.get_device_summary() == {
            "total_devices": 2,
            "online_count": 1,
            "offline_count": 1,
            "device_types": ["router", "switch"],
        }

        with pytest.raises(DeviceAlreadyExistsError):
            service.register("RTR-101", "Duplicate", "router", "192.168.10.3")
        with pytest.raises(DeviceNotFoundError):
            service.get("MISSING")


def test_online_to_offline_creates_only_one_alert(session_factory):
    with session_factory() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register("RTR-101", "Branch Router", "router", "192.168.10.1")

        service.update_status("RTR-101", "offline")
        service.update_status("RTR-101", "offline")

        alerts = service.list_alerts()
        assert len(alerts) == 1
        assert alerts[0]["device_id"] == "RTR-101"
        assert alerts[0]["message"] == (
            "Device RTR-101 changed from online to offline"
        )


def test_session_dependency_commits_and_data_persists(session_factory):
    get_test_session = create_session_dependency(session_factory)
    session_generator = get_test_session()
    session = next(session_generator)
    repository = SQLAlchemyDeviceRepository(session)
    repository.add_device(
        "RTR-101", "Branch Router", "router", "192.168.10.1"
    )

    with pytest.raises(StopIteration):
        next(session_generator)

    with session_factory() as new_session:
        persisted = SQLAlchemyDeviceRepository(new_session).get_device("RTR-101")

    assert persisted is not None
    assert persisted["name"] == "Branch Router"


def test_failed_session_rolls_back_status_and_alert(session_factory):
    with session_factory() as session:
        SQLAlchemyDeviceRepository(session).add_device(
            "RTR-101", "Branch Router", "router", "192.168.10.1"
        )
        session.commit()

    get_test_session = create_session_dependency(session_factory)
    session_generator = get_test_session()
    session = next(session_generator)
    service = DeviceService(SQLAlchemyDeviceRepository(session))
    service.update_status("RTR-101", "offline")

    with pytest.raises(RuntimeError, match="injected failure"):
        session_generator.throw(RuntimeError("injected failure"))

    with session_factory() as new_session:
        repository = SQLAlchemyDeviceRepository(new_session)
        assert repository.get_device("RTR-101")["status"] == "online"
        assert repository.list_alerts() == []
