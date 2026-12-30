"""
Evento de Login - Para detectar Account Takeover (ATO).
"""
from typing import Optional
from pydantic import Field
from .base_event import BaseEvent, EventType


class LoginEvent(BaseEvent):
    """Evento generado cuando un usuario hace login."""

    event_type: EventType = EventType.LOGIN

    # Método de autenticación
    login_method: str  # "password", "oauth", "2fa"
    login_success: bool

    # Contexto de seguridad (clave para ATO)
    is_new_device: bool = False
    is_new_location: bool = False
    failed_attempts_last_hour: int = 0
    last_login_timestamp: Optional[str] = None
    last_login_device: Optional[str] = None

    # Si es ATO, estos campos serán anómalos
    password_changed: bool = False
    email_changed: bool = False
    phone_changed: bool = False
    shipping_address_changed: bool = False

    # Metadata de sesión
    session_duration_seconds: Optional[int] = None
