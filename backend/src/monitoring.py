"""
Monitoring Module
Prometheus metrics for monitoring
"""

from prometheus_client import Counter, Histogram, Gauge

# Request metrics
REQUEST_COUNT = Counter(
    "hemoscan_requests_total", "Total number of scan requests", ["method", "endpoint"]
)

REQUEST_LATENCY = Histogram(
    "hemoscan_request_duration_seconds",
    "Request latency in seconds",
    ["method", "endpoint"],
)

REQUEST_ERRORS = Counter(
    "hemoscan_errors_total", "Total number of errors", ["error_type"]
)

# Quality control metrics
QC_FAILURES = Counter(
    "hemoscan_qc_failures_total", "Total number of quality control failures", ["reason"]
)

# Model metrics
MODEL_PREDICTIONS = Counter(
    "hemoscan_predictions_total", "Total number of predictions", ["anemia_stage"]
)

PREDICTION_UNCERTAINTY = Histogram(
    "hemoscan_prediction_uncertainty",
    "Prediction uncertainty distribution",
    buckets=[0.0, 0.2, 0.4, 0.6, 0.7, 0.8, 0.9, 1.0],
)

# System metrics
ACTIVE_SCANS = Gauge("hemoscan_active_scans", "Number of currently active scans")

# Provide a single `metrics` namespace for backward compatibility
from types import SimpleNamespace

metrics = SimpleNamespace(
    REQUEST_COUNT=REQUEST_COUNT,
    REQUEST_LATENCY=REQUEST_LATENCY,
    REQUEST_ERRORS=REQUEST_ERRORS,
    QC_FAILURES=QC_FAILURES,
    MODEL_PREDICTIONS=MODEL_PREDICTIONS,
    PREDICTION_UNCERTAINTY=PREDICTION_UNCERTAINTY,
    ACTIVE_SCANS=ACTIVE_SCANS,
)
