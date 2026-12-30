# 🏗️ Arquitectura - Plataforma Inversa de Observabilidad

## Visión General

Plataforma de ingeniería de datos para E-Commerce que implementa **Observabilidad Inversa**: la capacidad de rastrear una alerta de fraude desde el dashboard hasta el evento crudo en Kafka, pasando por cada transformación, regla de negocio y decisión del motor de riesgo.

## Pilares Arquitectónicos

1. **Event Lineage Tracking**: Cada evento lleva un `trace_id` que viaja por todas las capas.
2. **Motor de Riesgo Explicable**: Cada decisión viene acompañada de las reglas disparadas y features calculadas.
3. **Mitigación Automatizada**: Acciones en <500ms sobre el gateway de pago.
4. **Observabilidad de 3 Dimensiones**: Métricas (Prometheus), Logs (structured), Traces (Tempo).

## Diagrama de Arquitectura

```mermaid
graph TD
    A[🛒 E-Commerce Events] -->|confluent-kafka| B[(Apache Kafka KRaft)]
    B --> C[Apache Flink SQL + PyFlink UDF]
    C -->|Hot Path| D[(PostgreSQL)]
    D --> E{FastAPI Mitigation}
    E -->|APPROVE| F[✅ OK]
    E -->|BLOCK| G[🚫 Bloqueo]

    B -->|Cold Path| H[🥉 Bronze JSONL]
    H -->|Great Expectations| I[🥈 Silver Parquet]
    I --> J[🥇 Gold Iceberg]
    J --> K[Grafana Dashboards]

    L[OpenTelemetry] --> M[Grafana Tempo]
    M --> N[🔍 Reverse Trace UI]

    O[Prometheus] --> P[Grafana System Metrics]