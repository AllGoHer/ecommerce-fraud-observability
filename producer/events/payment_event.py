"""
Evento de Payment - Para detectar Card Testing y Friendly Fraud.
"""
from typing import Optional
from pydantic import Field
from .base_event import BaseEvent, EventType


class PaymentEvent(BaseEvent):
    """Evento generado cuando se procesa un pago."""

    event_type: EventType = EventType.PAYMENT

    # Información del pago
    amount: float
    currency: str = "USD"
    payment_status: str  # "approved", "declined", "pending", "refunded"

    # Información de la tarjeta (para Card Testing)
    card_type: str  # "visa", "mastercard", "amex"
    card_bin: str  # Primeros 6 dígitos
    card_last_four: str
    card_expiry: str  # "MM/YY"

    # Gateway de pago
    payment_gateway: str  # "stripe", "paypal", "square"
    gateway_response_code: str
    gateway_response_message: str

    # Para Friendly Fraud (chargebacks)
    is_chargeback: bool = False
    chargeback_reason: Optional[str] = None  # "fraudulent", "not_received", "not_as_described"
    chargeback_amount: Optional[float] = None

    # Metadata de riesgo
    risk_score: float = 0.0  # 0.0 a 1.0
    avs_match: bool = True  # Address Verification System
    cvv_match: bool = True
