FROM flink:1.18.1-scala_2.12-java11

USER root

# ============================================================
# 1. Instalar Python 3.10 + herramientas base
# ============================================================
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    python3-dev \
    wget \
    curl \
    && ln -s /usr/bin/python3.10 /usr/bin/python \
    && ln -s /usr/bin/pip3 /usr/bin/pip \
    && rm -rf /var/lib/apt/lists/*

# ============================================================
# 2. Instalar PyFlink + dependencias para UDF
# ============================================================
RUN pip install --no-cache-dir \
    apache-flink==1.18.1 \
    numpy==1.24.4 \
    pandas==2.0.3 \
    psycopg2-binary==2.9.9

# ============================================================
# 3. Descargar conectores de Flink al classpath
# ============================================================
# Kafka Connector
RUN wget -q -P /opt/flink/lib/ \
    https://repo1.maven.org/maven2/org/apache/flink/flink-sql-connector-kafka/3.1.0-1.18/flink-sql-connector-kafka-3.1.0-1.18.jar

# JDBC Connector
RUN wget -q -P /opt/flink/lib/ \
    https://repo1.maven.org/maven2/org/apache/flink/flink-connector-jdbc/3.1.1-1.18/flink-connector-jdbc-3.1.1-1.18.jar

# PostgreSQL Driver
RUN wget -q -P /opt/flink/lib/ \
    https://repo1.maven.org/maven2/org/postgresql/postgresql/42.7.1/postgresql-42.7.1.jar

# ============================================================
# 4. Descargar Iceberg Runtime para Flink 1.18
# ============================================================
RUN wget -q -P /opt/flink/lib/ \
    https://repo1.maven.org/maven2/org/apache/iceberg/iceberg-flink-runtime-1.18/1.4.3/iceberg-flink-runtime-1.18-1.4.3.jar

# Iceberg Bundled Guava (dependencia interna)
RUN wget -q -P /opt/flink/lib/ \
    https://repo1.maven.org/maven2/org/apache/iceberg/iceberg-bundled-guava/1.4.3/iceberg-bundled-guava-1.4.3.jar

# ============================================================
# 5. Descargar Hadoop Common (necesario para Iceberg + S3/MinIO)
# ============================================================
RUN wget -q -P /opt/flink/lib/ \
    https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-common/3.3.6/hadoop-common-3.3.6.jar

RUN wget -q -P /opt/flink/lib/ \
    https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-mapreduce-client-core/3.3.6/hadoop-mapreduce-client-core-3.3.6.jar

# ============================================================
# 6. Descargar S3 Bundle de Iceberg (para MinIO)
# ============================================================
RUN wget -q -P /opt/flink/lib/ \
    https://repo1.maven.org/maven2/org/apache/iceberg/iceberg-aws-bundle/1.4.3/iceberg-aws-bundle-1.4.3.jar

# ============================================================
# 7. Descargar Prometheus Reporter para métricas
# ============================================================
RUN wget -q -P /opt/flink/lib/ \
    https://repo1.maven.org/maven2/org/apache/flink/flink-metrics-prometheus/1.18.1/flink-metrics-prometheus-1.18.1.jar

USER flink