"""
Unit tests for ETL module.
"""

import os
import sys
import tempfile
from pathlib import Path

import duckdb
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ng_defense_etl.config import Config
from ng_defense_etl.etl import (
    build_dim_date,
    extract_assets,
    extract_events,
    extract_incidents,
    generate_synthetic_sources,
    persist_synthetic_data,
    transform_assets,
    transform_events,
    transform_incidents,
)


@pytest.fixture
def temp_data_dir(tmp_path):
    """Create a temporary data directory for testing."""
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    return tmp_path


@pytest.fixture
def sample_data():
    """Generate sample data for testing."""
    assets_df, events_df, incidents_df, telemetry_list = generate_synthetic_sources()
    return assets_df, events_df, incidents_df, telemetry_list


def test_generate_synthetic_sources():
    """Test synthetic data generation."""
    assets_df, events_df, incidents_df, telemetry_list = generate_synthetic_sources()
    
    assert len(assets_df) == Config.NUM_ASSETS
    assert len(events_df) > 0
    assert len(incidents_df) > 0
    assert len(telemetry_list) > 0
    
    assert "asset_id" in assets_df.columns
    assert "platform" in assets_df.columns
    assert "event_id" in events_df.columns
    assert "incident_id" in incidents_df.columns


def test_build_dim_date():
    """Test date dimension building."""
    from datetime import datetime
    
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 1, 31)
    
    dim_date = build_dim_date(start_date, end_date)
    
    assert len(dim_date) == 31
    assert "date_key" in dim_date.columns
    assert "year" in dim_date.columns
    assert "month" in dim_date.columns
    assert dim_date["year"].iloc[0] == 2024
    assert dim_date["month"].iloc[0] == 1


def test_transform_assets(sample_data):
    """Test asset transformation."""
    assets_df, _, _, _ = sample_data
    
    conn = duckdb.connect(":memory:")
    
    dim_asset = transform_assets(assets_df, conn)
    
    assert len(dim_asset) == len(assets_df)
    assert dim_asset["platform"].str.isupper().all()
    assert dim_asset["location"].str.isupper().all()
    
    conn.close()


def test_transform_events(sample_data):
    """Test event transformation."""
    assets_df, events_df, _, _ = sample_data
    
    conn = duckdb.connect(":memory:")
    
    dim_asset = transform_assets(assets_df, conn)
    fact_events = transform_events(events_df, dim_asset, conn)
    
    assert len(fact_events) > 0
    assert fact_events["asset_id"].isin(dim_asset["asset_id"]).all()
    
    conn.close()


def test_transform_incidents(sample_data):
    """Test incident transformation."""
    assets_df, _, incidents_df, _ = sample_data
    
    conn = duckdb.connect(":memory:")
    
    dim_asset = transform_assets(assets_df, conn)
    fact_incidents = transform_incidents(incidents_df, dim_asset, conn)
    
    assert len(fact_incidents) > 0
    assert fact_incidents["asset_id"].isin(dim_asset["asset_id"]).all()
    assert fact_incidents["severity"].str.isupper().all()
    
    conn.close()


def test_data_persistence(sample_data, temp_data_dir):
    """Test data persistence to disk."""
    assets_df, events_df, incidents_df, telemetry_list = sample_data
    
    original_raw_dir = Config.RAW_DATA_DIR
    Config.RAW_DATA_DIR = temp_data_dir / "raw"
    Config.RAW_DATA_DIR.mkdir(exist_ok=True)
    
    persist_synthetic_data(assets_df, events_df, incidents_df, telemetry_list)
    
    assert (Config.RAW_DATA_DIR / "assets.csv").exists()
    assert (Config.RAW_DATA_DIR / "events.csv").exists()
    assert (Config.RAW_DATA_DIR / "incidents.csv").exists()
    assert (Config.RAW_DATA_DIR / "telemetry.jsonl").exists()
    
    Config.RAW_DATA_DIR = original_raw_dir


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
