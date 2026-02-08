"""
Unit tests for Data Quality module.
"""

import sys
from pathlib import Path

import duckdb
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ng_defense_etl.config import Config
from ng_defense_etl.etl import generate_synthetic_sources, transform_assets
from ng_defense_etl.quality import (
    check_enum_values,
    check_null_rates,
    check_referential_integrity,
    check_value_ranges,
    initialize_quality_db,
    log_quality_issue,
)


@pytest.fixture
def test_db():
    """Create an in-memory test database."""
    conn = duckdb.connect(":memory:")
    
    assets_df, events_df, incidents_df, _ = generate_synthetic_sources()
    
    dim_asset = transform_assets(assets_df, conn)
    
    conn.execute("CREATE TABLE dim_asset AS SELECT * FROM dim_asset")
    conn.execute("CREATE TABLE fact_events AS SELECT * FROM events_df")
    conn.execute("CREATE TABLE fact_incidents AS SELECT * FROM incidents_df")
    
    yield conn
    
    conn.close()


def test_initialize_quality_db():
    """Test quality database initialization."""
    conn = duckdb.connect(":memory:")
    
    initialize_quality_db(conn)
    
    tables = conn.execute("SHOW TABLES").fetchdf()
    assert "data_quality_issues" in tables["name"].values
    
    conn.close()


def test_log_quality_issue():
    """Test quality issue logging."""
    conn = duckdb.connect(":memory:")
    
    log_quality_issue(
        conn,
        table_name="test_table",
        column_name="test_column",
        issue_type="NULL_VALUE",
        description="Test issue",
        severity="WARNING"
    )
    
    issues = conn.execute("SELECT * FROM data_quality_issues").fetchdf()
    
    assert len(issues) == 1
    assert issues["table_name"].iloc[0] == "test_table"
    assert issues["issue_type"].iloc[0] == "NULL_VALUE"
    assert issues["severity"].iloc[0] == "WARNING"
    
    conn.close()


def test_check_null_rates(test_db):
    """Test null rate checking."""
    null_rates = check_null_rates(test_db)
    
    assert isinstance(null_rates, pd.DataFrame)
    assert "table" in null_rates.columns
    assert "column" in null_rates.columns
    assert "null_rate" in null_rates.columns
    assert (null_rates["null_rate"] >= 0).all()
    assert (null_rates["null_rate"] <= 1).all()


def test_check_referential_integrity(test_db):
    """Test referential integrity checking."""
    integrity_results = check_referential_integrity(test_db)
    
    assert isinstance(integrity_results, pd.DataFrame)
    assert "fact_table" in integrity_results.columns
    assert "orphaned_count" in integrity_results.columns
    assert "integrity_rate" in integrity_results.columns
    assert (integrity_results["integrity_rate"] >= 0).all()
    assert (integrity_results["integrity_rate"] <= 1).all()


def test_check_value_ranges(test_db):
    """Test value range checking."""
    range_results = check_value_ranges(test_db)
    
    assert isinstance(range_results, pd.DataFrame)
    assert "table" in range_results.columns
    assert "column" in range_results.columns
    assert "valid_rate" in range_results.columns


def test_check_enum_values(test_db):
    """Test enum value checking."""
    enum_results = check_enum_values(test_db)
    
    assert isinstance(enum_results, pd.DataFrame)
    assert "table" in enum_results.columns
    assert "column" in enum_results.columns
    assert "valid_rate" in enum_results.columns


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
