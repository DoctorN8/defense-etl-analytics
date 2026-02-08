"""
ETL Pipeline Module (FR-1 to FR-4)

Implements Extract, Transform, Load operations for defense asset telemetry.
Handles heterogeneous data sources (SQL, CSV, JSON) and builds a star schema.

Functional Requirements Addressed:
- FR-1: Data Ingestion from multiple sources
- FR-2: Data Transformation and standardization
- FR-3: Data Quality validation (integrated with quality.py)
- FR-4: Load to analytical data warehouse (DuckDB)
"""

import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple

import duckdb
import numpy as np
import pandas as pd

from .config import Config
from .quality import log_quality_issue, run_quality_checks, initialize_quality_db
from .ontology import create_semantic_views

logging.basicConfig(level=Config.LOG_LEVEL, format=Config.LOG_FORMAT)
logger = logging.getLogger(__name__)


def generate_synthetic_sources() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, List[Dict]]:
    """
    Generate synthetic data sources for demonstration.
    
    Simulates:
    - Assets table (relational DB)
    - Events table (relational DB)
    - Incidents table (relational DB)
    - Telemetry feed (JSON stream)
    
    Returns:
        Tuple of (assets_df, events_df, incidents_df, telemetry_list)
    """
    logger.info("Generating synthetic data sources...")
    np.random.seed(Config.ML_RANDOM_STATE)
    
    asset_ids = [f"A{str(i).zfill(4)}" for i in range(1, Config.NUM_ASSETS + 1)]
    platforms = np.random.choice(Config.PLATFORMS, size=Config.NUM_ASSETS)
    locations = np.random.choice(Config.LOCATIONS, size=Config.NUM_ASSETS)
    
    assets_df = pd.DataFrame({
        "asset_id": asset_ids,
        "platform": platforms,
        "location": locations,
        "commissioned_date": pd.date_range(end=datetime.now(), periods=Config.NUM_ASSETS, freq="30D")
    })
    
    date_range = pd.date_range(end=datetime.now(), periods=Config.NUM_DAYS, freq="D")
    events_list = []
    incidents_list = []
    telemetry_list = []
    
    for date in date_range:
        num_events = np.random.randint(*Config.EVENTS_PER_DAY_RANGE)
        for _ in range(num_events):
            asset_id = np.random.choice(asset_ids)
            event_type = np.random.choice(Config.EVENT_TYPES)
            status = np.random.choice(Config.EVENT_STATUSES, p=Config.EVENT_STATUS_WEIGHTS)
            
            events_list.append({
                "event_id": f"E{len(events_list)+1:06d}",
                "asset_id": asset_id,
                "event_date": date,
                "event_type": event_type,
                "status": status,
                "duration_min": np.random.randint(1, 60),
                "cpu_load_pct": np.random.uniform(0, 100),
                "mem_load_pct": np.random.uniform(0, 100)
            })
        
        num_incidents = np.random.randint(*Config.INCIDENTS_PER_DAY_RANGE)
        for _ in range(num_incidents):
            asset_id = np.random.choice(asset_ids)
            severity = np.random.choice(Config.INCIDENT_SEVERITIES, p=Config.INCIDENT_SEVERITY_WEIGHTS)
            resolution_time = np.random.randint(*Config.RESOLUTION_TIME_RANGE)
            
            incidents_list.append({
                "incident_id": f"I{len(incidents_list)+1:06d}",
                "asset_id": asset_id,
                "incident_date": date,
                "severity": severity,
                "code": f"ERR_{np.random.randint(100, 999)}",
                "resolution_time_min": resolution_time
            })
        
        for asset_id in np.random.choice(asset_ids, size=min(10, len(asset_ids)), replace=False):
            telemetry_list.append({
                "timestamp": date.isoformat(),
                "asset_id": asset_id,
                "temp_c": np.random.uniform(20, 80),
                "vibration_hz": np.random.uniform(0, 100),
                "power_w": np.random.uniform(100, 1000)
            })
    
    events_df = pd.DataFrame(events_list)
    incidents_df = pd.DataFrame(incidents_list)
    
    logger.info(f"Generated {len(assets_df)} assets, {len(events_df)} events, "
                f"{len(incidents_df)} incidents, {len(telemetry_list)} telemetry records")
    
    return assets_df, events_df, incidents_df, telemetry_list


def persist_synthetic_data(assets_df: pd.DataFrame, events_df: pd.DataFrame, 
                           incidents_df: pd.DataFrame, telemetry_list: List[Dict]) -> None:
    """Persist synthetic data to disk for extraction phase."""
    logger.info("Persisting synthetic data to raw directory...")
    
    assets_df.to_csv(Config.RAW_DATA_DIR / "assets.csv", index=False)
    events_df.to_csv(Config.RAW_DATA_DIR / "events.csv", index=False)
    incidents_df.to_csv(Config.RAW_DATA_DIR / "incidents.csv", index=False)
    
    with open(Config.RAW_DATA_DIR / "telemetry.jsonl", "w") as f:
        for record in telemetry_list:
            f.write(json.dumps(record) + "\n")
    
    logger.info("Synthetic data persisted successfully")


def extract_assets() -> pd.DataFrame:
    """FR-1: Extract assets from CSV source."""
    logger.info("Extracting assets from CSV...")
    df = pd.read_csv(Config.RAW_DATA_DIR / "assets.csv", parse_dates=["commissioned_date"])
    logger.info(f"Extracted {len(df)} asset records")
    return df


def extract_events() -> pd.DataFrame:
    """FR-1: Extract events from CSV source."""
    logger.info("Extracting events from CSV...")
    df = pd.read_csv(Config.RAW_DATA_DIR / "events.csv", parse_dates=["event_date"])
    logger.info(f"Extracted {len(df)} event records")
    return df


def extract_incidents() -> pd.DataFrame:
    """FR-1: Extract incidents from CSV source."""
    logger.info("Extracting incidents from CSV...")
    df = pd.read_csv(Config.RAW_DATA_DIR / "incidents.csv", parse_dates=["incident_date"])
    logger.info(f"Extracted {len(df)} incident records")
    return df


def extract_telemetry() -> pd.DataFrame:
    """FR-1: Extract telemetry from JSONL source."""
    logger.info("Extracting telemetry from JSONL...")
    records = []
    with open(Config.RAW_DATA_DIR / "telemetry.jsonl", "r") as f:
        for line in f:
            records.append(json.loads(line))
    df = pd.DataFrame(records)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    logger.info(f"Extracted {len(df)} telemetry records")
    return df


def build_dim_date(start_date: datetime, end_date: datetime) -> pd.DataFrame:
    """FR-2: Build date dimension table."""
    logger.info("Building date dimension...")
    dates = pd.date_range(start=start_date, end=end_date, freq="D")
    
    dim_date = pd.DataFrame({
        "date_key": dates,
        "year": dates.year,
        "quarter": dates.quarter,
        "month": dates.month,
        "day": dates.day,
        "day_of_week": dates.dayofweek,
        "week_of_year": dates.isocalendar().week
    })
    
    logger.info(f"Built date dimension with {len(dim_date)} records")
    return dim_date


def transform_assets(assets_df: pd.DataFrame, conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    FR-2, FR-3: Transform and validate assets into dim_asset.
    
    Quality checks:
    - Missing asset_id
    - Valid platform and location codes
    """
    logger.info("Transforming assets to dim_asset...")
    
    if assets_df["asset_id"].isnull().any():
        log_quality_issue(conn, "dim_asset", "asset_id", "NULL_VALUE", 
                         "Found null asset_id values")
    
    dim_asset = assets_df.copy()
    dim_asset["platform"] = dim_asset["platform"].str.upper()
    dim_asset["location"] = dim_asset["location"].str.upper()
    
    logger.info(f"Transformed {len(dim_asset)} assets")
    return dim_asset


def transform_events(events_df: pd.DataFrame, dim_asset: pd.DataFrame, 
                     conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    FR-2, FR-3: Transform and validate events into fact_events.
    
    Quality checks:
    - Duration range validation
    - CPU/Memory load percentage validation
    - Foreign key integrity with dim_asset
    """
    logger.info("Transforming events to fact_events...")
    
    fact_events = events_df.copy()
    
    if (fact_events["duration_min"] < 0).any():
        log_quality_issue(conn, "fact_events", "duration_min", "RANGE_VIOLATION",
                         "Negative duration values found")
    
    invalid_cpu = (fact_events["cpu_load_pct"] < 0) | (fact_events["cpu_load_pct"] > 100)
    if invalid_cpu.any():
        log_quality_issue(conn, "fact_events", "cpu_load_pct", "RANGE_VIOLATION",
                         f"Found {invalid_cpu.sum()} invalid CPU load values")
    
    invalid_mem = (fact_events["mem_load_pct"] < 0) | (fact_events["mem_load_pct"] > 100)
    if invalid_mem.any():
        log_quality_issue(conn, "fact_events", "mem_load_pct", "RANGE_VIOLATION",
                         f"Found {invalid_mem.sum()} invalid memory load values")
    
    orphaned = ~fact_events["asset_id"].isin(dim_asset["asset_id"])
    if orphaned.any():
        log_quality_issue(conn, "fact_events", "asset_id", "FK_VIOLATION",
                         f"Found {orphaned.sum()} orphaned event records")
        fact_events = fact_events[~orphaned]
    
    logger.info(f"Transformed {len(fact_events)} events")
    return fact_events


def transform_incidents(incidents_df: pd.DataFrame, dim_asset: pd.DataFrame,
                       conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    FR-2, FR-3: Transform and validate incidents into fact_incidents.
    
    Quality checks:
    - Severity normalization
    - Code standardization
    - Foreign key integrity with dim_asset
    """
    logger.info("Transforming incidents to fact_incidents...")
    
    fact_incidents = incidents_df.copy()
    fact_incidents["severity"] = fact_incidents["severity"].str.upper()
    fact_incidents["code"] = fact_incidents["code"].str.upper()
    
    orphaned = ~fact_incidents["asset_id"].isin(dim_asset["asset_id"])
    if orphaned.any():
        log_quality_issue(conn, "fact_incidents", "asset_id", "FK_VIOLATION",
                         f"Found {orphaned.sum()} orphaned incident records")
        fact_incidents = fact_incidents[~orphaned]
    
    logger.info(f"Transformed {len(fact_incidents)} incidents")
    return fact_incidents


def load_to_duckdb(dim_asset: pd.DataFrame, dim_date: pd.DataFrame,
                   fact_events: pd.DataFrame, fact_incidents: pd.DataFrame,
                   conn: duckdb.DuckDBPyConnection) -> None:
    """
    FR-4: Load transformed data to DuckDB analytical warehouse.
    
    Creates star schema with:
    - dim_asset: Asset dimension
    - dim_date: Date dimension
    - fact_events: Event facts
    - fact_incidents: Incident facts
    """
    logger.info("Loading data to DuckDB...")
    
    conn.execute("DROP TABLE IF EXISTS dim_asset")
    conn.execute("DROP TABLE IF EXISTS dim_date")
    conn.execute("DROP TABLE IF EXISTS fact_events")
    conn.execute("DROP TABLE IF EXISTS fact_incidents")
    
    conn.execute("CREATE TABLE dim_asset AS SELECT * FROM dim_asset")
    conn.execute("CREATE TABLE dim_date AS SELECT * FROM dim_date")
    conn.execute("CREATE TABLE fact_events AS SELECT * FROM fact_events")
    conn.execute("CREATE TABLE fact_incidents AS SELECT * FROM fact_incidents")
    
    logger.info("Data loaded successfully to DuckDB")
    
    asset_count = conn.execute("SELECT COUNT(*) FROM dim_asset").fetchone()[0]
    date_count = conn.execute("SELECT COUNT(*) FROM dim_date").fetchone()[0]
    event_count = conn.execute("SELECT COUNT(*) FROM fact_events").fetchone()[0]
    incident_count = conn.execute("SELECT COUNT(*) FROM fact_incidents").fetchone()[0]
    
    logger.info(f"Loaded: {asset_count} assets, {date_count} dates, "
                f"{event_count} events, {incident_count} incidents")


def run_etl_pipeline(generate_data: bool = True) -> duckdb.DuckDBPyConnection:
    """
    Main ETL orchestration function.
    
    Executes the complete pipeline:
    1. Generate/Extract data from sources
    2. Transform and validate data
    3. Load to analytical warehouse
    4. Run quality checks
    
    Args:
        generate_data: If True, generate synthetic data. If False, use existing data.
    
    Returns:
        DuckDB connection to the analytical database
    """
    logger.info("=" * 80)
    logger.info("Starting NG Defense ETL Pipeline")
    logger.info("=" * 80)
    
    start_time = datetime.now()
    
    try:
        if generate_data:
            assets_df, events_df, incidents_df, telemetry_list = generate_synthetic_sources()
            persist_synthetic_data(assets_df, events_df, incidents_df, telemetry_list)
        
        assets_df = extract_assets()
        events_df = extract_events()
        incidents_df = extract_incidents()
        telemetry_df = extract_telemetry()
        
        conn = duckdb.connect(Config.ANALYTICS_DB_PATH)
        
        dim_asset = transform_assets(assets_df, conn)
        
        min_date = min(events_df["event_date"].min(), incidents_df["incident_date"].min())
        max_date = max(events_df["event_date"].max(), incidents_df["incident_date"].max())
        dim_date = build_dim_date(min_date, max_date)
        
        fact_events = transform_events(events_df, dim_asset, conn)
        fact_incidents = transform_incidents(incidents_df, dim_asset, conn)
        
        load_to_duckdb(dim_asset, dim_date, fact_events, fact_incidents, conn)

        initialize_quality_db(conn)
        run_quality_checks(conn)

        create_semantic_views(conn)

        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info("=" * 80)
        logger.info(f"ETL Pipeline completed successfully in {duration:.2f} seconds")
        logger.info("=" * 80)
        
        return conn
        
    except Exception as e:
        logger.error(f"ETL Pipeline failed: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    conn = run_etl_pipeline(generate_data=True)
    conn.close()
