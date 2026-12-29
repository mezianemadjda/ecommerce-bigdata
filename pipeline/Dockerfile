FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends openjdk-17-jre-headless && rm -rf /var/lib/apt/lists/*
COPY pipeline/requirements.txt /tmp/pipeline.txt
COPY analytics/requirements.txt /tmp/analytics.txt
RUN pip install --no-cache-dir -r /tmp/pipeline.txt -r /tmp/analytics.txt
WORKDIR /work
CMD ["sleep", "infinity"]
