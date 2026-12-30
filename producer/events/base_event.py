"""
Schema base para todos los eventos E-Commerce.
Incluye trace_id para Observabilidad Inversa.
"""
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import uuid4
from pydantic import BaseModel, Field


class EventType(str, Enum):
    CHECKOUT = "checkout"
    LOGIN = "login"
    PAYMENT = "payment"
    REFUND = "refund"
    ACCOUNT_UPDATE = "account_update"


class FraudPattern(str, Enum):
    NORMAL = "normal"
    CARD_TESTING = "card_testing"
    ACCOUNT_TAKEOVER = "account_takeover"
    FRIENDLY_FRAUD = "friendly_fraud"
    REFUND_ABUSE = "refund_abuse"
    BOT_SCALPING = "bot_scalping"


class BaseEvent(BaseModel):
    """Schema base que TODOS los eventos deben heredar."""

    # Identificadores clave para Observabilidad Inversa
    trace_id: str = Field(default_factory=lambda: str(uuid4()), description="UUID único para tracing end-to-end")
    event_id: str = Field(default_factory=lambda: str(uuid4()))
    event_type: EventType
    fraud_pattern: FraudPattern = FraudPattern.NORMAL

    # Timestamps
    event_timestamp: datetime = Field(default_factory=datetime.utcnow)
    processing_timestamp: Optional[datetime] = None

    # Contexto del usuario
    user_id: str
    session_id: str

    # Contexto del dispositivo (para detección de ATO)
    device_fingerprint: str
    ip_address: str
    user_agent: str

    # Geolocalización
    geo_country: str
    geo_city: str

    # Metadata de tracing
    span_id: Optional[str] = None
    parent_span_id: Optional[str] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
