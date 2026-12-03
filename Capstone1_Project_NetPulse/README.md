# NetPulse - Network Monitoring System

A modular FastAPI application for registering, monitoring, and alerting on network devices (routers, switches, servers).

## Project Structure

```
app/
├── __init__.py
├── main.py                      # FastAPI application entry point
├── models.py                    # Pydantic models with IPv4 validation
├── exceptions.py                # Custom exception classes
├── events.py                    # Offline alert creation
├── routes/
│   ├── __init__.py
│   └── devices.py              # REST API endpoints
├── services/
│   ├── __init__.py
│   ├── device_service.py       # Business logic and rules
│   └── probe.py                # Simulated async device probe
└── repositories/
    ├── __init__.py
    ├── contracts.py            # Repository interface (Protocol)
    └── device_repository.py    # In-memory device and alert storage

examples/
├── __init__.py
└── async_probe_demo.py         # Sequential vs concurrent probe demo

tests/
└── test_device_service.py       # Automated service tests

requirements.txt                 # Dependencies
README.md                        # This file
```

## Installation

```bash
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Starting the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`

### API Documentation

- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc
- **OpenAPI Schema**: http://127.0.0.1:8000/openapi.json

## API Endpoints

| Method | Endpoint | Description | Status Code |
|--------|----------|-------------|-------------|
| POST | /devices | Register a new device | 201 |
| GET | /devices | List all devices | 200 |
| GET | /devices/summary | Get device statistics | 200 |
| GET | /devices/{device_id} | Get a specific device | 200 / 404 |
| PATCH | /devices/{device_id}/status | Update device status | 200 / 404 |
| GET | /devices/{device_id}/probe | Simulate device probe | 200 / 404 |
| GET | /alerts | List all alerts | 200 |
| GET | /health | Health check | 200 |

## Running Tests

```bash
python -m pytest -q
```

## Running Async Demo

```bash
python -m examples.async_probe_demo
```

This demonstrates sequential vs concurrent device probe calls and shows the performance benefits of asyncio.

## Architecture

- **Routes**: HTTP endpoints that handle requests and translate exceptions to HTTP status codes
- **Service**: Business logic layer that enforces rules (e.g., no duplicate devices, online→offline alerts)
- **Repository**: In-memory storage with methods for devices and alerts (implements DeviceRepository Protocol)
- **Events**: Alert creation triggered by status transitions
- **Probe**: Simulated asynchronous device reachability checks

Device and alert data is stored in memory and resets when the application restarts.

### Key Features

- IPv4 address validation using Python's `ipaddress` module
- Device status tracking (online/offline)
- Automatic offline alerts on online→offline transition
- Device summary with collection-based statistics
- Domain exceptions with centralized HTTP error mapping (409, 404)
- Simulated asynchronous device probe for I/O demonstration
- Protocol-based repository contract for testability
- No duplicate device IDs (409 Conflict)
- Fresh in-memory storage per application run

## Example Usage

### Register a Device

```bash
curl -X POST http://127.0.0.1:8000/devices \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "RTR-101",
    "name": "Branch Router",
    "device_type": "router",
    "ip_address": "192.168.10.1",
    "status": "online"
  }'
```

### Get Device Summary

```bash
curl http://127.0.0.1:8000/devices/summary
```

Expected response:
```json
{
  "total_devices": 1,
  "online_count": 1,
  "offline_count": 0,
  "device_types": ["router"]
}
```

### Update Device Status

```bash
curl -X PATCH http://127.0.0.1:8000/devices/RTR-101/status \
  -H "Content-Type: application/json" \
  -d '{"status": "offline"}'
```

### Probe a Device

```bash
curl http://127.0.0.1:8000/devices/RTR-101/probe
```

### List Alerts

```bash
curl http://127.0.0.1:8000/alerts
```

## In-Memory Storage Note

Device and alert data is stored in memory and will reset when the server restarts. This is expected behavior for Capstone Hands-on 2. Database persistence will be added in Capstone Hands-on 3.

## Future Extensions

The modular architecture allows easy replacement of the in-memory repository with:
- Database (PostgreSQL, MongoDB via SQLAlchemy)
- Real device monitoring (SNMP, ICMP)
- Advanced alerting (email, Slack, webhook integrations)
- Authentication and authorization
- Request tracing and structured logging


