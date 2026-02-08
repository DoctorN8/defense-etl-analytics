"""
Data Quality Module (FR-3, FR-7)

Implements comprehensive data quality checks and monitoring.
Logs quality issues to a dedicated quality database for tracking and alerting.

Functional Requirements Addressed:
- FR-3: Data Quality validation and monitoring
- FR-7: Operations/Security-conscious logging and alerting
"""

import logging
from datetime import datetime
from typing import Optional, Dict

import duckdb
import pandas as pd

from .config import Config

logging.basicConfig(level=Config.LOG_LEVEL, format=Config.LOG_FORMAT)
logger = logging.getLogger(__name__)


def initialize_quality_db(conn: duckdb.DuckDBPyConnection) -> None:
    """
    Initialize data quality tracking table.
    
    Creates a table to log all quality issues discovered during ETL.
    """
    conn.execute("""
        CREATE TABLE IF NOT EXISTS data_quality_issues (
            issue_id INTEGER PRIMARY KEY,
            timestamp TIMESTAMP,
            table_name VARCHAR,
            column_name VARCHAR,
            issue_type VARCHAR,
            description TEXT,
            severity VARCHAR
        )
    """)


def log_quality_issue(conn: duckdb.DuckDBPyConnection, table_name: str, 
                     column_name: str, issue_type: str, description: str,
                     severity: str = "WARNING") -> None:
    """
    Log a data quality issue to the quality tracking table.
    
    Args:
        conn: DuckDB connection
        table_name: Name of the table with the issue
        column_name: Name of the column with the issue
        issue_type: Type of issue (NULL_VALUE, RANGE_VIOLATION, FK_VIOLATION, etc.)
        description: Detailed description of the issue
        severity: Severity level (INFO, WARNING, ERROR, CRITICAL)
    """
    initialize_quality_db(conn)
    
    timestamp = datetime.now()
    
    conn.execute("""
        INSERT INTO data_quality_issues 
        (timestamp, table_name, column_name, issue_type, description, severity)
        VALUES (?, ?, ?, ?, ?, ?)
    """, [timestamp, table_name, column_name, issue_type, description, severity])
    
    logger.warning(f"Quality Issue [{severity}] in {table_name}.{column_name}: "
                  f"{issue_type} - {description}")


def check_null_rates(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    Check null rates across all tables and columns.
    
    Returns:
        DataFrame with null rate statistics
    """
    logger.info("Checking null rates...")
    
    tables = ["dim_asset", "fact_events", "fact_incidents"]
    results = []
    
    for table in tables:
        columns = conn.execute(f"DESCRIBE {table}").fetchdf()["column_name"].tolist()
        
        for column in columns:
            total_count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            null_count = conn.execute(
                f"SELECT COUNT(*) FROM {table} WHERE {column} IS NULL"
            ).fetchone()[0]
            
            null_rate = null_count / total_count if total_count > 0 else 0
            
            results.append({
                "table": table,
                "column": column,
                "total_count": total_count,
                "null_count": null_count,
                "null_rate": null_rate
            })
            
            if null_rate > Config.QUALITY_THRESHOLDS["null_rate"]:
                log_quality_issue(
                    conn, table, column, "HIGH_NULL_RATE",
                    f"Null rate {null_rate:.2%} exceeds threshold "
                    f"{Config.QUALITY_THRESHOLDS['null_rate']:.2%}",
                    severity="WARNING"
                )
    
    return pd.DataFrame(results)


def check_referential_integrity(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    Check foreign key integrity across fact tables.
    
    Returns:
        DataFrame with referential integrity check results
    """
    logger.info("Checking referential integrity...")
    
    checks = [
        {
            "fact_table": "fact_events",
            "fact_column": "asset_id",
            "dim_table": "dim_asset",
            "dim_column": "asset_id"
        },
        {
            "fact_table": "fact_incidents",
            "fact_column": "asset_id",
            "dim_table": "dim_asset",
            "dim_column": "asset_id"
        }
    ]
    
    results = []
    
    for check in checks:
        orphaned_count = conn.execute(f"""
            SELECT COUNT(*) 
            FROM {check['fact_table']} f
            WHERE NOT EXISTS (
                SELECT 1 FROM {check['dim_table']} d
                WHERE d.{check['dim_column']} = f.{check['fact_column']}
            )
        """).fetchone()[0]
        
        total_count = conn.execute(f"SELECT COUNT(*) FROM {check['fact_table']}").fetchone()[0]
        integrity_rate = 1 - (orphaned_count / total_count) if total_count > 0 else 1
        
        results.append({
            "fact_table": check["fact_table"],
            "fact_column": check["fact_column"],
            "dim_table": check["dim_table"],
            "orphaned_count": orphaned_count,
            "total_count": total_count,
            "integrity_rate": integrity_rate
        })
        
        if integrity_rate < Config.QUALITY_THRESHOLDS["referential_integrity"]:
            log_quality_issue(
                conn, check["fact_table"], check["fact_column"], "FK_VIOLATION",
                f"Found {orphaned_count} orphaned records (integrity rate: {integrity_rate:.2%})",
                severity="ERROR"
            )
    
    return pd.DataFrame(results)


def check_value_ranges(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    Check that numeric values are within expected ranges.
    
    Returns:
        DataFrame with range validation results
    """
    logger.info("Checking value ranges...")
    
    range_checks = [
        {
            "table": "fact_events",
            "column": "cpu_load_pct",
            "min_value": 0,
            "max_value": 100
        },
        {
            "table": "fact_events",
            "column": "mem_load_pct",
            "min_value": 0,
            "max_value": 100
        },
        {
            "table": "fact_events",
            "column": "duration_min",
            "min_value": 0,
            "max_value": None
        },
        {
            "table": "fact_incidents",
            "column": "resolution_time_min",
            "min_value": 0,
            "max_value": None
        }
    ]
    
    results = []
    
    for check in range_checks:
        total_count = conn.execute(f"SELECT COUNT(*) FROM {check['table']}").fetchone()[0]
        
        conditions = []
        if check["min_value"] is not None:
            conditions.append(f"{check['column']} < {check['min_value']}")
        if check["max_value"] is not None:
            conditions.append(f"{check['column']} > {check['max_value']}")
        
        where_clause = " OR ".join(conditions)
        
        invalid_count = conn.execute(
            f"SELECT COUNT(*) FROM {check['table']} WHERE {where_clause}"
        ).fetchone()[0]
        
        valid_rate = 1 - (invalid_count / total_count) if total_count > 0 else 1
        
        results.append({
            "table": check["table"],
            "column": check["column"],
            "min_value": check["min_value"],
            "max_value": check["max_value"],
            "invalid_count": invalid_count,
            "total_count": total_count,
            "valid_rate": valid_rate
        })
        
        if invalid_count > 0:
            log_quality_issue(
                conn, check["table"], check["column"], "RANGE_VIOLATION",
                f"Found {invalid_count} values outside valid range "
                f"[{check['min_value']}, {check['max_value']}]",
                severity="WARNING"
            )
    
    return pd.DataFrame(results)


def check_enum_values(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    Check that categorical columns contain only valid enum values.
    
    Returns:
        DataFrame with enum validation results
    """
    logger.info("Checking enum values...")
    
    enum_checks = [
        {
            "table": "dim_asset",
            "column": "platform",
            "valid_values": Config.PLATFORMS
        },
        {
            "table": "dim_asset",
            "column": "location",
            "valid_values": Config.LOCATIONS
        },
        {
            "table": "fact_events",
            "column": "event_type",
            "valid_values": Config.EVENT_TYPES
        },
        {
            "table": "fact_events",
            "column": "status",
            "valid_values": Config.EVENT_STATUSES
        },
        {
            "table": "fact_incidents",
            "column": "severity",
            "valid_values": Config.INCIDENT_SEVERITIES
        }
    ]
    
    results = []
    
    for check in enum_checks:
        total_count = conn.execute(f"SELECT COUNT(*) FROM {check['table']}").fetchone()[0]
        
        valid_values_str = ", ".join([f"'{v}'" for v in check["valid_values"]])
        invalid_count = conn.execute(
            f"SELECT COUNT(*) FROM {check['table']} "
            f"WHERE {check['column']} NOT IN ({valid_values_str})"
        ).fetchone()[0]
        
        valid_rate = 1 - (invalid_count / total_count) if total_count > 0 else 1
        
        results.append({
            "table": check["table"],
            "column": check["column"],
            "valid_values": check["valid_values"],
            "invalid_count": invalid_count,
            "total_count": total_count,
            "valid_rate": valid_rate
        })
        
        if invalid_count > 0:
            log_quality_issue(
                conn, check["table"], check["column"], "INVALID_ENUM",
                f"Found {invalid_count} values not in valid enum set",
                severity="WARNING"
            )
    
    return pd.DataFrame(results)


def run_quality_checks(conn: duckdb.DuckDBPyConnection) -> Dict[str, pd.DataFrame]:
    """
    Run all data quality checks and return results.
    
    Args:
        conn: DuckDB connection to the analytical database
    
    Returns:
        Dictionary of check results DataFrames
    """
    logger.info("=" * 80)
    logger.info("Running Data Quality Checks")
    logger.info("=" * 80)
    
    results = {
        "null_rates": check_null_rates(conn),
        "referential_integrity": check_referential_integrity(conn),
        "value_ranges": check_value_ranges(conn),
        "enum_values": check_enum_values(conn)
    }
    
    total_issues = conn.execute(
        "SELECT COUNT(*) FROM data_quality_issues WHERE severity IN ('WARNING', 'ERROR', 'CRITICAL')"
    ).fetchone()[0]
    
    logger.info("=" * 80)
    logger.info(f"Data Quality Checks completed. Total issues found: {total_issues}")
    logger.info("=" * 80)
    
    return results


def get_quality_report(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    Get a summary report of all quality issues.
    
    Returns:
        DataFrame with quality issue summary
    """
    return conn.execute("""
        SELECT 
            table_name,
            issue_type,
            severity,
            COUNT(*) as issue_count,
            MAX(timestamp) as last_occurrence
        FROM data_quality_issues
        GROUP BY table_name, issue_type, severity
        ORDER BY severity DESC, issue_count DESC
    """).fetchdf()
