"""
Ontology & Semantic Layer Module (FR-8)

Defines business entities, semantic views, and data catalog mappings.
Provides a business-friendly layer on top of the technical data model.

Functional Requirements Addressed:
- FR-8: Semantic layer and business ontology
- Data catalog and lineage documentation
- Business-friendly views for analytics and reporting
"""

import logging
from typing import Dict, List

import duckdb
import pandas as pd

from .config import Config

logging.basicConfig(level=Config.LOG_LEVEL, format=Config.LOG_FORMAT)
logger = logging.getLogger(__name__)


class DataCatalog:
    """
    Data catalog providing metadata and documentation for all entities.
    """
    
    ENTITIES = {
        "dim_asset": {
            "business_name": "Defense Asset",
            "description": "Physical or logical defense assets including aircraft, vehicles, and systems",
            "owner": "Asset Management Team",
            "classification": "CONTROLLED UNCLASSIFIED",
            "refresh_frequency": "Real-time",
            "columns": {
                "asset_id": "Unique asset identifier",
                "platform": "Asset platform type (AIR, GROUND, SEA)",
                "location": "Asset home location code",
                "commissioned_date": "Date asset was commissioned into service"
            }
        },
        "dim_date": {
            "business_name": "Date Dimension",
            "description": "Calendar date dimension for time-series analysis",
            "owner": "Data Engineering Team",
            "classification": "PUBLIC",
            "refresh_frequency": "Daily",
            "columns": {
                "date_key": "Date value (primary key)",
                "year": "Calendar year",
                "quarter": "Calendar quarter (1-4)",
                "month": "Calendar month (1-12)",
                "day": "Day of month",
                "day_of_week": "Day of week (0=Monday, 6=Sunday)",
                "week_of_year": "ISO week number"
            }
        },
        "fact_events": {
            "business_name": "Asset Events",
            "description": "Telemetry and operational events from asset sensors and systems",
            "owner": "Operations Team",
            "classification": "CONTROLLED UNCLASSIFIED",
            "refresh_frequency": "Real-time",
            "columns": {
                "event_id": "Unique event identifier",
                "asset_id": "Foreign key to dim_asset",
                "event_date": "Date of event occurrence",
                "event_type": "Type of event (SENSOR_READ, COMM_CHECK, SYSTEM_HEALTH)",
                "status": "Event status (OK, WARN, FAIL)",
                "duration_min": "Event duration in minutes",
                "cpu_load_pct": "CPU load percentage at event time",
                "mem_load_pct": "Memory load percentage at event time"
            }
        },
        "fact_incidents": {
            "business_name": "Maintenance Incidents",
            "description": "Maintenance and operational incidents requiring resolution",
            "owner": "Maintenance Team",
            "classification": "CONTROLLED UNCLASSIFIED",
            "refresh_frequency": "Near real-time (5 min)",
            "columns": {
                "incident_id": "Unique incident identifier",
                "asset_id": "Foreign key to dim_asset",
                "incident_date": "Date of incident occurrence",
                "severity": "Incident severity (LOW, MEDIUM, HIGH)",
                "code": "Incident error code",
                "resolution_time_min": "Time to resolve incident in minutes"
            }
        }
    }
    
    @classmethod
    def get_entity_metadata(cls, entity_name: str) -> Dict:
        """Get metadata for a specific entity."""
        return cls.ENTITIES.get(entity_name, {})
    
    @classmethod
    def list_entities(cls) -> List[str]:
        """List all entities in the catalog."""
        return list(cls.ENTITIES.keys())
    
    @classmethod
    def get_catalog_df(cls) -> pd.DataFrame:
        """Get the full data catalog as a DataFrame."""
        catalog_rows = []
        for entity_name, metadata in cls.ENTITIES.items():
            for column_name, column_desc in metadata.get("columns", {}).items():
                catalog_rows.append({
                    "entity": entity_name,
                    "business_name": metadata["business_name"],
                    "column": column_name,
                    "description": column_desc,
                    "owner": metadata["owner"],
                    "classification": metadata["classification"]
                })
        return pd.DataFrame(catalog_rows)


def create_semantic_views(conn: duckdb.DuckDBPyConnection) -> None:
    """
    Create business-friendly semantic views on top of the star schema.
    
    Views created:
    - vw_asset_health: Asset health metrics and reliability
    - vw_incident_summary: Incident summary with asset context
    - vw_event_summary: Event summary with asset context
    - vw_incident_risk: Assets with high incident risk
    """
    logger.info("Creating semantic views...")
    
    conn.execute("DROP VIEW IF EXISTS vw_asset_health")
    conn.execute("""
        CREATE VIEW vw_asset_health AS
        SELECT 
            a.asset_id,
            a.platform,
            a.location,
            a.commissioned_date,
            COUNT(DISTINCT i.incident_id) as total_incidents,
            COUNT(DISTINCT CASE WHEN i.severity = 'HIGH' THEN i.incident_id END) as high_severity_incidents,
            AVG(i.resolution_time_min) as avg_resolution_time_min,
            COUNT(DISTINCT e.event_id) as total_events,
            COUNT(DISTINCT CASE WHEN e.status = 'FAIL' THEN e.event_id END) as failed_events,
            CAST(COUNT(DISTINCT CASE WHEN e.status = 'FAIL' THEN e.event_id END) AS FLOAT) / 
                NULLIF(COUNT(DISTINCT e.event_id), 0) as failure_rate
        FROM dim_asset a
        LEFT JOIN fact_incidents i ON a.asset_id = i.asset_id
        LEFT JOIN fact_events e ON a.asset_id = e.asset_id
        GROUP BY a.asset_id, a.platform, a.location, a.commissioned_date
    """)
    
    conn.execute("DROP VIEW IF EXISTS vw_incident_summary")
    conn.execute("""
        CREATE VIEW vw_incident_summary AS
        SELECT 
            i.incident_id,
            i.incident_date,
            i.severity,
            i.code,
            i.resolution_time_min,
            a.asset_id,
            a.platform,
            a.location,
            d.year,
            d.quarter,
            d.month,
            d.day_of_week
        FROM fact_incidents i
        JOIN dim_asset a ON i.asset_id = a.asset_id
        JOIN dim_date d ON i.incident_date = d.date_key
    """)
    
    conn.execute("DROP VIEW IF EXISTS vw_event_summary")
    conn.execute("""
        CREATE VIEW vw_event_summary AS
        SELECT 
            e.event_id,
            e.event_date,
            e.event_type,
            e.status,
            e.duration_min,
            e.cpu_load_pct,
            e.mem_load_pct,
            a.asset_id,
            a.platform,
            a.location,
            d.year,
            d.quarter,
            d.month,
            d.day_of_week
        FROM fact_events e
        JOIN dim_asset a ON e.asset_id = a.asset_id
        JOIN dim_date d ON e.event_date = d.date_key
    """)
    
    conn.execute("DROP VIEW IF EXISTS vw_incident_risk")
    conn.execute("""
        CREATE VIEW vw_incident_risk AS
        SELECT 
            asset_id,
            platform,
            location,
            total_incidents,
            high_severity_incidents,
            avg_resolution_time_min,
            failure_rate,
            CASE 
                WHEN high_severity_incidents >= 3 AND failure_rate > 0.1 THEN 'CRITICAL'
                WHEN high_severity_incidents >= 2 OR failure_rate > 0.15 THEN 'HIGH'
                WHEN total_incidents >= 5 OR failure_rate > 0.05 THEN 'MEDIUM'
                ELSE 'LOW'
            END as risk_level
        FROM vw_asset_health
        WHERE total_incidents > 0
        ORDER BY high_severity_incidents DESC, failure_rate DESC
    """)
    
    logger.info("Semantic views created successfully")


def get_business_metrics(conn: duckdb.DuckDBPyConnection) -> Dict[str, pd.DataFrame]:
    """
    Generate key business metrics from semantic views.
    
    Returns:
        Dictionary of metric DataFrames
    """
    logger.info("Generating business metrics...")
    
    metrics = {}
    
    metrics["platform_reliability"] = conn.execute("""
        SELECT 
            platform,
            COUNT(DISTINCT asset_id) as asset_count,
            AVG(failure_rate) as avg_failure_rate,
            AVG(total_incidents) as avg_incidents_per_asset,
            SUM(high_severity_incidents) as total_high_severity
        FROM vw_asset_health
        GROUP BY platform
        ORDER BY avg_failure_rate DESC
    """).fetchdf()
    
    metrics["location_performance"] = conn.execute("""
        SELECT 
            location,
            COUNT(DISTINCT asset_id) as asset_count,
            AVG(avg_resolution_time_min) as avg_mttr_min,
            AVG(total_incidents) as avg_incidents_per_asset
        FROM vw_asset_health
        GROUP BY location
        ORDER BY avg_mttr_min DESC
    """).fetchdf()
    
    metrics["incident_trends"] = conn.execute("""
        SELECT 
            incident_date,
            COUNT(*) as incident_count,
            COUNT(CASE WHEN severity = 'HIGH' THEN 1 END) as high_severity_count,
            AVG(resolution_time_min) as avg_resolution_time
        FROM vw_incident_summary
        GROUP BY incident_date
        ORDER BY incident_date
    """).fetchdf()
    
    metrics["high_risk_assets"] = conn.execute("""
        SELECT 
            asset_id,
            platform,
            location,
            risk_level,
            total_incidents,
            high_severity_incidents,
            failure_rate
        FROM vw_incident_risk
        WHERE risk_level IN ('HIGH', 'CRITICAL')
        ORDER BY 
            CASE risk_level 
                WHEN 'CRITICAL' THEN 1 
                WHEN 'HIGH' THEN 2 
            END,
            high_severity_incidents DESC
    """).fetchdf()
    
    logger.info(f"Generated {len(metrics)} business metric reports")
    
    return metrics


def get_data_lineage() -> Dict[str, List[str]]:
    """
    Document data lineage for key entities.
    
    Returns:
        Dictionary mapping target entities to their source dependencies
    """
    return {
        "dim_asset": [
            "Source: data/raw/assets.csv",
            "Transform: Standardize platform and location codes",
            "Quality: Check for null asset_id"
        ],
        "fact_events": [
            "Source: data/raw/events.csv",
            "Transform: Validate duration and load percentages",
            "Quality: Check FK integrity with dim_asset",
            "Quality: Validate value ranges (0-100% for loads)"
        ],
        "fact_incidents": [
            "Source: data/raw/incidents.csv",
            "Transform: Normalize severity and code values",
            "Quality: Check FK integrity with dim_asset",
            "Quality: Validate resolution time > 0"
        ],
        "vw_asset_health": [
            "Source: dim_asset, fact_events, fact_incidents",
            "Transform: Aggregate incident and event metrics by asset",
            "Metrics: failure_rate, avg_resolution_time, incident counts"
        ],
        "vw_incident_risk": [
            "Source: vw_asset_health",
            "Transform: Calculate risk level based on incidents and failure rate",
            "Business Rules: CRITICAL if high_severity >= 3 AND failure_rate > 0.1"
        ]
    }


def print_data_catalog():
    """Print the data catalog in a readable format."""
    print("\n" + "=" * 80)
    print("DATA CATALOG - NG Defense ETL & Analytics")
    print("=" * 80)
    
    for entity_name, metadata in DataCatalog.ENTITIES.items():
        print(f"\n{entity_name.upper()}")
        print(f"  Business Name: {metadata['business_name']}")
        print(f"  Description: {metadata['description']}")
        print(f"  Owner: {metadata['owner']}")
        print(f"  Classification: {metadata['classification']}")
        print(f"  Refresh: {metadata['refresh_frequency']}")
        print(f"  Columns:")
        for col_name, col_desc in metadata['columns'].items():
            print(f"    - {col_name}: {col_desc}")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    print_data_catalog()
