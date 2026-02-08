"""
NG Defense ETL & Analytics Pipeline

A production-ready ETL pipeline for defense asset telemetry, events, and incidents.
Demonstrates data engineering best practices for L3Harris Technologies.

Modules:
    - config: Configuration and constants
    - etl: Extract, Transform, Load pipeline (FR-1 to FR-4)
    - quality: Data quality checks and validation (FR-3, FR-7)
    - ontology: Semantic layer and data catalog (FR-8)
    - ml: Machine learning models for predictive analytics (FR-6)
    - dashboards: Analytics exports and visualizations (FR-5)
"""

__version__ = "1.0.0"
__author__ = "Your Name"

from .config import Config
from .etl import run_etl_pipeline
from .quality import log_quality_issue
from .ml import train_severity_model, predict_severity

__all__ = [
    "Config",
    "run_etl_pipeline",
    "log_quality_issue",
    "train_severity_model",
    "predict_severity",
]
