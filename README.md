# 🛡️ Plataforma Inversa de Observabilidad y Mitigación de Fraude en Tiempo Real para E-Commerce

> **Detecta • Analiza • Protege • Investiga**

Plataforma de ingeniería de datos que implementa **Observabilidad Inversa**: la capacidad de rastrear una alerta de fraude desde el dashboard hasta el evento crudo en Kafka, pasando por cada transformación, regla de negocio y decisión del motor de riesgo.

## 🎯 Problema que Resuelve

El fraude en E-Commerce cuesta **$485 mil millones anuales** a nivel global. Pero el problema real no es la detección —es la **investigación post-incidente**.

| Dolor | Consecuencia | Costo |
|-------|--------------|-------|
| Caja negra en el pipeline | Nadie sabe en qué transformación se perdió la señal | 4-6 horas de investigación manual |
| Falsa dicotomía detección/acción | Los sistemas detectan pero no mitigan | $8 de pérdida por cada  de fraude no mitigado |
| Observabilidad fragmentada | Logs, métricas y traces en sistemas separados | Imposible hacer root-cause analysis |

## 💡 Solución: Observabilidad Inversa

**Forward (tradicional):**
Evento Crudo → Kafka → Transformación → Motor de Riesgo → Alerta → Dashboard

**Inversa (BankShield):**
Alerta en Dashboard → Click → Reverse Trace → Motor de Riesgo → Transformación → Evento Crudo en Kafka → Dispositivo/IP/Geolocalización del atacante

## 🏗️ Arquitectura

### Hot Path — Tiempo Real
Transaction Producer → Apache Kafka → Risk Engine → Apache Flink SQL → PostgreSQL → FastAPI Mitigation

### Cold Path — Analítica
Bronze (JSONL) → Great Expectations → Silver (Parquet/Iceberg) → Gold (Star Schema) → Grafana

### Observabilidad Inversa
OpenTelemetry → Grafana Tempo → Reverse Trace UI

## 🛠️ Stack Tecnológico

| Capa | Tecnología |
|------|-----------|
| Ingesta | Python + confluent-kafka |
| Broker | Apache Kafka 7.5.0 (KRaft) |
| Procesamiento | Apache Flink 1.18.1 + PyFlink UDF |
| Hot Store | PostgreSQL 15 |
| Cold Store | Apache Iceberg + MinIO (S3) |
| Mitigación | FastAPI |
| Calidad | Great Expectations |
| Métricas | Prometheus + Grafana |
| Tracing | Grafana Tempo |
| Orquestación | Docker Compose |

## 🚀 Quick Start

ash
# Clonar repositorio
git clone https://github.com/AllGoHer/ecommerce-fraud-observability.git
cd ecommerce-fraud-observability

# Levantar infraestructura
docker compose up -d --build

# Acceder a interfaces
# - Flink UI:      http://localhost:8081
# - Grafana:       http://localhost:3000  (admin/admin)
# - Prometheus:    http://localhost:9090
# - FastAPI Docs:  http://localhost:8000/docs
# - MinIO Console: http://localhost:9001  (minioadmin/minioadmin)


## 📊 Casos de Fraude Detectados

1. **Card Testing (BIN Attacks):** Múltiples intentos de pago con montos pequeños
2. **Account Takeover (ATO):** Login desde dispositivo nuevo + compra high-value
3. **Friendly Fraud:** Usuario compra, recibe producto, disputa el cargo
4. **Refund Abuse:** Múltiples devoluciones sin retorno físico
5. **Bot Scalping:** Múltiples compras del mismo producto limitado en milisegundos

## 📁 Estructura del Proyecto


ecommerce-fraud-observability/
├── docs/                    # Documentación técnica
├── flink/                   # Motor de procesamiento (Dockerfile + UDF)
├── fastapi-mitigation/      # Mock de Gateway de Pago
├── postgres/                # Base de datos Hot Store
├── producer/                # Simulador de eventos E-Commerce
├── cold-path/               # Procesamiento batch (Bronze/Silver/Gold)
├── great_expectations/      # Validación de calidad de datos
├── grafana/                 # Dashboards y provisioning
├── prometheus/              # Métricas del sistema
└── tempo/                   # Distributed Tracing


## 👨‍💻 Autor

**Allan Gonzales** | Data Engineer | Streaming Specialist
- GitHub: [@AllGoHer](https://github.com/AllGoHer)
- LinkedIn: [Allan Gonzales Heredia](https://www.linkedin.com/in/allan-gonzales-heredia-13a557b5/)

## 📄 Licencia

Este proyecto está bajo la Licencia MIT.
