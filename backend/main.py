import logging
import time

from fastapi import FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = FastAPI(title="backend-observability-demo")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("backend")

REQUEST_COUNT = Counter(
    "backend_http_requests_total",
    "Total HTTP requests served by backend",
    ["method", "path", "status"],
)

REQUEST_LATENCY = Histogram(
    "backend_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
)

@app.get("/")
def index():
    started = time.perf_counter()
    logger.info("Incoming request to /")
    duration = time.perf_counter() - started
    REQUEST_COUNT.labels(method="GET", path="/", status="200").inc()
    REQUEST_LATENCY.labels(method="GET", path="/").observe(duration)
    return {"status": "ok", "message": "backend is running"}


@app.get("/health")
def health():
    started = time.perf_counter()
    logger.info("Health check")
    duration = time.perf_counter() - started
    REQUEST_COUNT.labels(method="GET", path="/health", status="200").inc()
    REQUEST_LATENCY.labels(method="GET", path="/health").observe(duration)
    return {"status": "healthy"}


@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
