"""
Configuration module for NG Defense ETL Pipeline.

Contains all constants, paths, and configuration parameters.
Supports environment-based configuration for dev/prod deployments.
"""

import os
from pathlib import Path
from typing import Dict, List


class Config:
    """Central configuration for the NG Defense ETL pipeline."""
    
    # Project paths
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    DATA_DIR = PROJECT_ROOT / "data"
    RAW_DATA_DIR = DATA_DIR / "raw"
    PROCESSED_DATA_DIR = DATA_DIR / "processed"
    ANALYTICS_DIR = DATA_DIR / "analytics"
    
    # Database paths
    ANALYTICS_DB_PATH = str(PROCESSED_DATA_DIR / "ng_analytics.duckdb")
    QUALITY_DB_PATH = str(PROCESSED_DATA_DIR / "data_quality.duckdb")
    
    # Synthetic data generation parameters
    NUM_ASSETS = 50
    NUM_DAYS = 30
    EVENTS_PER_DAY_RANGE = (80, 120)
    INCIDENTS_PER_DAY_RANGE = (10, 20)
    
    # Asset configuration
    PLATFORMS: List[str] = ["AIR", "GROUND", "SEA"]
    LOCATIONS: List[str] = ["DFW", "LAX", "MEL", "PMB"]
    
    # Event types and statuses
    EVENT_TYPES: List[str] = ["SENSOR_READ", "COMM_CHECK", "SYSTEM_HEALTH"]
    EVENT_STATUSES: List[str] = ["OK", "WARN", "FAIL"]
    EVENT_STATUS_WEIGHTS: List[float] = [0.85, 0.10, 0.05]
    
    # Incident configuration
    INCIDENT_SEVERITIES: List[str] = ["LOW", "MEDIUM", "HIGH"]
    INCIDENT_SEVERITY_WEIGHTS: List[float] = [0.50, 0.35, 0.15]
    RESOLUTION_TIME_RANGE: tuple = (30, 360)  # minutes
    
    # Data quality thresholds
    QUALITY_THRESHOLDS: Dict[str, float] = {
        "null_rate": 0.05,          # Max 5% nulls allowed
        "duplicate_rate": 0.01,      # Max 1% duplicates
        "outlier_rate": 0.10,        # Max 10% outliers
        "referential_integrity": 1.0 # 100% FK integrity required
    }
    
    # ML Model configuration
    ML_MODEL_PATH = PROCESSED_DATA_DIR / "severity_model.pkl"
    ML_TEST_SIZE = 0.3
    ML_RANDOM_STATE = 42
    ML_MAX_DEPTH = 5
    
    # Visualization settings
    PLOT_STYLE = "seaborn-v0_8-darkgrid"
    FIGURE_DPI = 100
    
    # Logging configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Ontology/Semantic Layer
    ONTOLOGY_MAPPINGS: Dict[str, Dict[str, str]] = {
        "asset": {
            "description": "Physical or logical defense asset (aircraft, vehicle, system)",
            "business_owner": "Asset Management Team",
            "data_classification": "CONTROLLED UNCLASSIFIED",
            "refresh_frequency": "Real-time"
        },
        "event": {
            "description": "Telemetry or operational event from asset sensors",
            "business_owner": "Operations Team",
            "data_classification": "CONTROLLED UNCLASSIFIED",
            "refresh_frequency": "Real-time"
        },
        "incident": {
            "description": "Maintenance or operational incident requiring resolution",
            "business_owner": "Maintenance Team",
            "data_classification": "CONTROLLED UNCLASSIFIED",
            "refresh_frequency": "Near real-time (5 min)"
        }
    }
    
    @classmethod
    def ensure_directories(cls):
        """Create all required directories if they don't exist."""
        for directory in [cls.RAW_DATA_DIR, cls.PROCESSED_DATA_DIR, cls.ANALYTICS_DIR]:
            directory.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_db_connection_string(cls, db_type: str = "analytics") -> str:
        """Get database connection string."""
        if db_type == "analytics":
            return cls.ANALYTICS_DB_PATH
        elif db_type == "quality":
            return cls.QUALITY_DB_PATH
        else:
            raise ValueError(f"Unknown database type: {db_type}")


# Initialize directories on import
Config.ensure_directories()
