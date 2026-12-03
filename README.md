# NetPulse - SQLite Persistence

Capstone Hands-on 3 extends the Hands-on 2 API with persistent SQLite storage. Devices and
alerts are stored in `netpulse.db` in the project working directory. The local database is ignored
by Git.

## Install and run

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for Swagger UI. The API retains the Hands-on 2 endpoints:
device registration, listing, summary, lookup, status update, simulated probe, alerts, and health.
The online-to-offline status transition creates one alert in the same transaction as the status
change. Repeating an offline update does not create another alert.

Run the isolated tests and the temporary-database CRUD demonstration from this directory:

```bash
python -m pytest -q
python -m examples.sqlite_crud_demo
```

The CRUD demonstration creates, reads, updates, and deletes only a sample row in a temporary
database; it never deletes data from `netpulse.db`. The existing async probe demonstration remains
available with `python -m examples.async_probe_demo`.

## Python runtime

FastAPI is the ASGI application, and Uvicorn is the ASGI server that runs it. ASGI supports async
endpoints such as the simulated probe. Database endpoints use synchronous `def` handlers, which
FastAPI runs in its worker threadpool; the async probe offloads its synchronous database lookup to
that threadpool before awaiting the simulation. This avoids blocking the async event loop for the
SQLAlchemy lookup. The older WSGI interface is synchronous and does not provide ASGI's native
support for asynchronous request handling.


