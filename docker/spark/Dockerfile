FROM apache/spark:4.0.0

USER root

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 \
        python3-pip \
        curl \
        procps \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

ENV PYSPARK_PYTHON=python3
ENV PYSPARK_DRIVER_PYTHON=python3
ENV SPARK_HOME=/opt/spark
ENV PATH="${SPARK_HOME}/bin:${SPARK_HOME}/sbin:${PATH}"

WORKDIR /opt/project

COPY pyproject.toml /opt/project/pyproject.toml
COPY src /opt/project/src

RUN pip3 install --no-cache-dir \
    pyspark>=4.0.0 \
    boto3>=1.34.0 \
    faker>=25.0.0 \
    pydantic>=2.7.0 \
    pyyaml>=6.0.1 \
    psycopg2-binary>=2.9.9 \
    click>=8.1.7

CMD ["/bin/bash"]