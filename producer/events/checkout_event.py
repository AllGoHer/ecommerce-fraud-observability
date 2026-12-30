"""
Evento de Checkout - Para detectar Bot Scalping y Card Testing.
"""
from typing import List, Optional
from pydantic import BaseModel, Field
from .base_event import BaseEvent, EventType

class CheckoutItem(BaseModel):
    product_id: str
    sku: str
    quantity: int
    unit_price: float
    total_price: float


class CheckoutEvent(BaseEvent):
    """Evento generado cuando un usuario inicia un checkout."""

    event_type: EventType = EventType.CHECKOUT

    # Items del carrito
    items: List[CheckoutItem]
    total_amount: float
    currency: str = "USD"

    # Información de envío (clave para detectar ATO)
    shipping_address: str
    shipping_city: str
    shipping_country: str

    # Método de pago (clave para Card Testing)
    payment_method: str  # "credit_card", "debit_card", "paypal"
    card_last_four: Optional[str] = None
    card_bin: Optional[str] = None  # Primeros 6 dígitos (para detectar BIN attacks)

    # Metadata de velocidad (para Bot Scalping)
    time_on_site_seconds: int
    pages_viewed: int
    cart_abandonment_count: int = 0  # Cuántas veces abandonó el carrito

    # Flags de riesgo
    is_express_checkout: bool = False
    is_guest_checkout: bool = False
