from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.db.database import Base
from app.db.models import DeviceRow


def main() -> None:
    with TemporaryDirectory() as temporary_directory:
        database_path = Path(temporary_directory) / "crud-demo.db"
        engine = create_engine(
            f"sqlite:///{database_path}",
            connect_args={"check_same_thread": False},
        )
        Base.metadata.create_all(bind=engine)
        SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

        with SessionLocal() as session:
            device = DeviceRow(
                device_id="DEMO-101",
                name="Temporary Demo Router",
                device_type="router",
                ip_address="192.168.10.101",
                status="online",
            )
            session.add(device)
            session.commit()
            print(f"Create: saved {device.device_id}")

            device = session.scalar(
                select(DeviceRow).where(DeviceRow.device_id == "DEMO-101")
            )
            print(f"Read: found {device.name}")

            device.status = "offline"
            session.commit()
            print(f"Update: changed status to {device.status}")

            session.delete(device)
            session.commit()
            print("Delete: removed the sample device from the temporary database")

        engine.dispose()


if __name__ == "__main__":
    main()
