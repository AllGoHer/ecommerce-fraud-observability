"""
Producer de Eventos E-Commerce para Plataforma de Observabilidad Inversa.

Genera eventos sintéticos con 5 patrones de fraude:
1. Card Testing (BIN Attacks)
2. Account Takeover (ATO)
3. Friendly Fraud (Chargebacks)
4. Refund Abuse
5. Bot Scalping

Cada evento incluye un trace_id para Observabilidad Inversa.
Stack: kafka-python-ng (pure Python, sin dependencias C++)
"""
import json
import time
import random
import logging
from datetime import datetime
from typing import Dict
from uuid import uuid4

from kafka import KafkaProducer
from kafka.errors import KafkaError, KafkaTimeoutError
from faker import Faker

from events import (
    CheckoutEvent,
    CheckoutItem,
    LoginEvent,
    PaymentEvent,
    EventType,
    FraudPattern,
)

# ============================================================
# CONFIGURACIÓN
# ============================================================
KAFKA_BOOTSTRAP = "kafka:9092"
TOPIC = "ecommerce_events"
TPS_TARGET = 50  # Transacciones por segundo (ajustable)
BATCH_SIZE = 10

fake = Faker()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


# ============================================================
# USUARIOS SINTÉTICOS
# ============================================================
USERS = [
    {
        "user_id": f"USR-{i:05d}",
        "device": str(uuid4()),
        "ip": fake.ipv4(),
        "city": fake.city(),
        "country": fake.country(),
    }
    for i in range(1, 51)
]

PRODUCTS = [
    {
        "product_id": f"PROD-{i:03d}",
        "sku": f"SKU-{i:03d}",
        "price": round(random.uniform(10, 500), 2),
    }
    for i in range(1, 21)
]


# ============================================================
# PATRONES DE FRAUDE
# ============================================================

def generate_card_testing_event(user: Dict) -> PaymentEvent:
    """Patrón 1: Card Testing (BIN Attack)"""
    return PaymentEvent(
        user_id=user["user_id"],
        session_id=str(uuid4()),
        device_fingerprint=user["device"],
        ip_address=user["ip"],
        user_agent=fake.user_agent(),
        geo_country=user["country"],
        geo_city=user["city"],
        amount=1.00,
        currency="USD",
        payment_status=random.choice(["approved", "declined"]),
        card_type=random.choice(["visa", "mastercard"]),
        card_bin=f"{random.randint(400000, 559999)}",
        card_last_four=f"{random.randint(1000, 9999)}",
        card_expiry=f"{random.randint(1,12):02d}/{random.randint(24,28)}",
        payment_gateway="stripe",
        gateway_response_code="00" if random.random() > 0.5 else "05",
        gateway_response_message="Approved" if random.random() > 0.5 else "Declined",
        is_chargeback=False,
        risk_score=0.85,
        fraud_pattern=FraudPattern.CARD_TESTING,
    )


def generate_account_takeover_event(user: Dict) -> LoginEvent:
    """Patrón 2: Account Takeover (ATO)"""
    return LoginEvent(
        user_id=user["user_id"],
        session_id=str(uuid4()),
        device_fingerprint=str(uuid4()),
        ip_address=fake.ipv4(),
        user_agent=fake.user_agent(),
        geo_country=fake.country(),
        geo_city=fake.city(),
        login_method="password",
        login_success=True,
        is_new_device=True,
        is_new_location=True,
        failed_attempts_last_hour=random.randint(3, 10),
        password_changed=True,
        email_changed=True,
        shipping_address_changed=True,
        fraud_pattern=FraudPattern.ACCOUNT_TAKEOVER,
    )


def generate_friendly_fraud_event(user: Dict) -> PaymentEvent:
    """Patrón 3: Friendly Fraud (Chargeback Fraud)"""
    return PaymentEvent(
        user_id=user["user_id"],
        session_id=str(uuid4()),
        device_fingerprint=user["device"],
        ip_address=user["ip"],
        user_agent=fake.user_agent(),
        geo_country=user["country"],
        geo_city=user["city"],
        amount=round(random.uniform(100, 500), 2),
        currency="USD",
        payment_status="approved",
        card_type="visa",
        card_bin="411111",
        card_last_four="1234",
        card_expiry="12/26",
        payment_gateway="stripe",
        gateway_response_code="00",
        gateway_response_message="Approved",
        is_chargeback=True,
        chargeback_reason="fraudulent",
        chargeback_amount=round(random.uniform(100, 500), 2),
        risk_score=0.65,
        fraud_pattern=FraudPattern.FRIENDLY_FRAUD,
    )


def generate_refund_abuse_event(user: Dict) -> PaymentEvent:
    """Patrón 4: Refund Abuse"""
    return PaymentEvent(
        user_id=user["user_id"],
        session_id=str(uuid4()),
        device_fingerprint=user["device"],
        ip_address=user["ip"],
        user_agent=fake.user_agent(),
        geo_country=user["country"],
        geo_city=user["city"],
        amount=round(random.uniform(50, 300), 2),
        currency="USD",
        payment_status="refunded",
        card_type="mastercard",
        card_bin="550000",
        card_last_four="5678",
        card_expiry="08/25",
        payment_gateway="paypal",
        gateway_response_code="00",
        gateway_response_message="Refunded",
        is_chargeback=False,
        risk_score=0.70,
        fraud_pattern=FraudPattern.REFUND_ABUSE,
    )


def generate_bot_scalping_event(user: Dict) -> CheckoutEvent:
    """Patrón 5: Bot Scalping"""
    high_demand_product = PRODUCTS[0]
    quantity = random.randint(5, 20)
    return CheckoutEvent(
        user_id=user["user_id"],
        session_id=str(uuid4()),
        device_fingerprint=user["device"],
        ip_address=user["ip"],
        user_agent="Mozilla/5.0 (compatible; Bot/1.0)",
        geo_country=user["country"],
        geo_city=user["city"],
        items=[
            CheckoutItem(
                product_id=high_demand_product["product_id"],
                sku=high_demand_product["sku"],
                quantity=quantity,
                unit_price=high_demand_product["price"],
                total_price=high_demand_product["price"] * quantity,
            )
        ],
        total_amount=high_demand_product["price"] * quantity,
        currency="USD",
        shipping_address=fake.address(),
        shipping_city=user["city"],
        shipping_country=user["country"],
        payment_method="credit_card",
        card_last_four="9999",
        card_bin="424242",
        time_on_site_seconds=random.randint(1, 5),
        pages_viewed=1,
        cart_abandonment_count=0,
        is_express_checkout=True,
        is_guest_checkout=True,
        fraud_pattern=FraudPattern.BOT_SCALPING,
    )


def generate_normal_event(user: Dict) -> PaymentEvent:
    """Evento normal (sin fraude) para tener baseline."""
    product = random.choice(PRODUCTS)
    return PaymentEvent(
        user_id=user["user_id"],
        session_id=str(uuid4()),
        device_fingerprint=user["device"],
        ip_address=user["ip"],
        user_agent=fake.user_agent(),
        geo_country=user["country"],
        geo_city=user["city"],
        amount=product["price"],
        currency="USD",
        payment_status="approved",
        card_type=random.choice(["visa", "mastercard", "amex"]),
        card_bin="411111",
        card_last_four=f"{random.randint(1000, 9999)}",
        card_expiry=f"{random.randint(1,12):02d}/26",
        payment_gateway="stripe",
        gateway_response_code="00",
        gateway_response_message="Approved",
        is_chargeback=False,
        risk_score=round(random.uniform(0.0, 0.3), 2),
        fraud_pattern=FraudPattern.NORMAL,
    )


# ============================================================
# GENERADOR DE EVENTOS CON CONCEPT DRIFT
# ============================================================

class EventGenerator:
    """
    Genera eventos con Concept Drift:
    - 80% eventos normales
    - 20% eventos de fraude
    - Cada 500 eventos, inyecta un 'burst' de fraude
    """

    def __init__(self):
        self.event_count = 0
        self.burst_mode = False
        self.burst_remaining = 0

    def generate(self) -> dict:
        self.event_count += 1

        # Concept Drift: burst cada 500 eventos
        if self.event_count % 500 == 0:
            self.burst_mode = True
            self.burst_remaining = 20
            logger.info(f"🚨 CONCEPT DRIFT: Burst de fraude en evento #{self.event_count}")

        if self.burst_mode and self.burst_remaining > 0:
            fraud_pattern = random.choice(list(FraudPattern)[1:])
            self.burst_remaining -= 1
            if self.burst_remaining == 0:
                self.burst_mode = False
                logger.info("✅ Burst de fraude completado")
        else:
            if random.random() < 0.80:
                fraud_pattern = FraudPattern.NORMAL
            else:
                fraud_pattern = random.choice(list(FraudPattern)[1:])

        user = random.choice(USERS)

        if fraud_pattern == FraudPattern.NORMAL:
            event = generate_normal_event(user)
        elif fraud_pattern == FraudPattern.CARD_TESTING:
            event = generate_card_testing_event(user)
        elif fraud_pattern == FraudPattern.ACCOUNT_TAKEOVER:
            event = generate_account_takeover_event(user)
        elif fraud_pattern == FraudPattern.FRIENDLY_FRAUD:
            event = generate_friendly_fraud_event(user)
        elif fraud_pattern == FraudPattern.REFUND_ABUSE:
            event = generate_refund_abuse_event(user)
        elif fraud_pattern == FraudPattern.BOT_SCALPING:
            event = generate_bot_scalping_event(user)
        else:
            event = generate_normal_event(user)

        return event.model_dump(mode="json")


# ============================================================
# PRODUCER DE KAFKA (kafka-python-ng)
# ============================================================

def create_producer() -> KafkaProducer:
    """Crear producer de Kafka con configuración robusta."""
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP,
        client_id="ecommerce-producer",
        acks="all",
        retries=5,
        retry_backoff_ms=1000,
        batch_size=16384,
        linger_ms=100,
        compression_type="snappy",
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        key_serializer=lambda k: k.encode("utf-8") if k else None,
    )
    logger.info(f"✅ Producer de Kafka creado: {KAFKA_BOOTSTRAP}")
    return producer


def main():
    """Loop principal del producer."""
    logger.info("🚀 Iniciando Producer de Eventos E-Commerce...")
    logger.info(f"📊 Target: {TPS_TARGET} TPS | Topic: {TOPIC}")

    generator = EventGenerator()

    # Esperar a que Kafka esté listo (reintentos)
    max_retries = 10
    for attempt in range(max_retries):
        try:
            logger.info(f"🔄 Intentando conectar a Kafka ({attempt + 1}/{max_retries})...")
            producer = create_producer()
            # Prueba de conexión: enviar un mensaje dummy
            producer.send(TOPIC, key="test", value={"test": True})
            producer.flush(timeout=5)
            logger.info("✅ Conexión con Kafka establecida")
            break
        except Exception as e:
            logger.warning(f"⚠️ Kafka no disponible: {e}")
            if attempt == max_retries - 1:
                logger.error("❌ No se pudo conectar a Kafka después de varios intentos")
                return
            time.sleep(3)

    try:
        while True:
            start_time = time.time()

            for _ in range(BATCH_SIZE):
                event = generator.generate()
                producer.send(
                    TOPIC,
                    key=event["user_id"],
                    value=event,
                )

            producer.flush(timeout=5)

            elapsed = time.time() - start_time
            sleep_time = max(0, (BATCH_SIZE / TPS_TARGET) - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)

            if generator.event_count % 100 == 0:
                logger.info(f"📈 Eventos generados: {generator.event_count} | Burst: {generator.burst_mode}")

    except KeyboardInterrupt:
        logger.info("🛑 Producer detenido por usuario")
    except KafkaError as e:
        logger.error(f"❌ Error de Kafka: {e}")
    finally:
        producer.flush()
        producer.close()
        logger.info("✅ Producer finalizado limpiamente")


if __name__ == "__main__":
    main()
