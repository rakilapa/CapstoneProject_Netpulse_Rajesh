from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from ipaddress import IPv4Address


class DeviceCreate(BaseModel):
    device_id: str
    name: str
    device_type: str = Field(..., pattern="^(router|switch|server)$")
    ip_address: str
    status: Optional[str] = Field(default="online", pattern="^(online|offline)$")

    @field_validator('ip_address')
    @classmethod
    def validate_ipv4(cls, v: str) -> str:
        try:
            IPv4Address(v)
            return v
        except ValueError:
            raise ValueError('Invalid IPv4 address')


class DeviceResponse(BaseModel):
    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: str
    created_at: datetime
    updated_at: datetime


class StatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(online|offline)$")


class AlertResponse(BaseModel):
    device_id: str
    message: str
    timestamp: datetime


class DeviceSummary(BaseModel):
    total_devices: int
    online_count: int
    offline_count: int
    device_types: list[str]
