"""
Dashboards & Reporting Module (FR-5)

Generates automated analytics outputs, visualizations, and data extracts.
Supports business intelligence tools like Tableau with CSV exports.

Functional Requirements Addressed:
- FR-5: Automated analytics and visualization
- Generate aggregated tables for reporting
- Export data for BI tools (Tableau, Power BI)
- Create operational dashboards and plots
"""

import logging
from pathlib import Path
from typing import Dict, List

import duckdb
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from .config import Config

logging.basicConfig(level=Config.LOG_LEVEL, format=Config.LOG_FORMAT)
logger = logging.getLogger(__name__)

plt.style.use(Config.PLOT_STYLE)


def generate_incident_aggregates(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    Generate incident aggregation by platform and severity.
    
    Returns:
        DataFrame with incident counts and rates by platform/severity
    """
    logger.info("Generating incident aggregates...")
    
    incident_agg = conn.execute("""
        SELECT 
            platform,
            severity,
            COUNT(*) as incident_count,
            AVG(resolution_time_min) as avg_resolution_time,
            MIN(resolution_time_min) as min_resolution_time,
            MAX(resolution_time_min) as max_resolution_time
        FROM vw_incident_summary
        GROUP BY platform, severity
        ORDER BY platform, severity
    """).fetchdf()
    
    logger.info(f"Generated incident aggregates: {len(incident_agg)} rows")
    
    return incident_agg


def generate_mttr_by_platform_location(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    Generate Mean Time To Repair (MTTR) by platform and location.
    
    Returns:
        DataFrame with MTTR metrics by platform and location
    """
    logger.info("Generating MTTR by platform and location...")
    
    mttr_df = conn.execute("""
        SELECT 
            platform,
            location,
            COUNT(*) as incident_count,
            AVG(resolution_time_min) as mttr_min,
            STDDEV(resolution_time_min) as mttr_stddev
        FROM vw_incident_summary
        GROUP BY platform, location
        ORDER BY mttr_min DESC
    """).fetchdf()
    
    logger.info(f"Generated MTTR aggregates: {len(mttr_df)} rows")
    
    return mttr_df


def generate_asset_reliability(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    Generate asset-level reliability metrics.
    
    Returns:
        DataFrame with reliability metrics per asset
    """
    logger.info("Generating asset reliability metrics...")
    
    reliability_df = conn.execute("""
        SELECT 
            asset_id,
            platform,
            location,
            total_incidents,
            high_severity_incidents,
            avg_resolution_time_min as mttr_min,
            total_events,
            failed_events,
            failure_rate,
            CASE 
                WHEN failure_rate < 0.05 THEN 'EXCELLENT'
                WHEN failure_rate < 0.10 THEN 'GOOD'
                WHEN failure_rate < 0.20 THEN 'FAIR'
                ELSE 'POOR'
            END as reliability_rating
        FROM vw_asset_health
        ORDER BY failure_rate DESC
    """).fetchdf()
    
    logger.info(f"Generated asset reliability metrics: {len(reliability_df)} rows")
    
    return reliability_df


def generate_daily_incident_trends(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    Generate daily incident trends over time.
    
    Returns:
        DataFrame with daily incident counts by severity
    """
    logger.info("Generating daily incident trends...")
    
    trends_df = conn.execute("""
        SELECT 
            incident_date,
            severity,
            COUNT(*) as incident_count
        FROM vw_incident_summary
        GROUP BY incident_date, severity
        ORDER BY incident_date, severity
    """).fetchdf()
    
    logger.info(f"Generated daily trends: {len(trends_df)} rows")
    
    return trends_df


def export_tableau_extracts(conn: duckdb.DuckDBPyConnection) -> List[Path]:
    """
    Export aggregated tables as CSV files for Tableau/Power BI.
    
    Returns:
        List of exported file paths
    """
    logger.info("=" * 80)
    logger.info("Exporting Tableau Data Extracts")
    logger.info("=" * 80)
    
    exports = []
    
    incident_agg = generate_incident_aggregates(conn)
    incident_agg_path = Config.ANALYTICS_DIR / "incident_aggregates.csv"
    incident_agg.to_csv(incident_agg_path, index=False)
    exports.append(incident_agg_path)
    logger.info(f"Exported: {incident_agg_path}")
    
    mttr_df = generate_mttr_by_platform_location(conn)
    mttr_path = Config.ANALYTICS_DIR / "mttr_by_platform_location.csv"
    mttr_df.to_csv(mttr_path, index=False)
    exports.append(mttr_path)
    logger.info(f"Exported: {mttr_path}")
    
    reliability_df = generate_asset_reliability(conn)
    reliability_path = Config.ANALYTICS_DIR / "asset_reliability.csv"
    reliability_df.to_csv(reliability_path, index=False)
    exports.append(reliability_path)
    logger.info(f"Exported: {reliability_path}")
    
    trends_df = generate_daily_incident_trends(conn)
    trends_path = Config.ANALYTICS_DIR / "daily_incident_trends.csv"
    trends_df.to_csv(trends_path, index=False)
    exports.append(trends_path)
    logger.info(f"Exported: {trends_path}")
    
    asset_health = conn.execute("SELECT * FROM vw_asset_health").fetchdf()
    asset_health_path = Config.ANALYTICS_DIR / "asset_health.csv"
    asset_health.to_csv(asset_health_path, index=False)
    exports.append(asset_health_path)
    logger.info(f"Exported: {asset_health_path}")
    
    logger.info("=" * 80)
    logger.info(f"Exported {len(exports)} Tableau extracts to {Config.ANALYTICS_DIR}")
    logger.info("=" * 80)
    
    return exports


def plot_daily_incident_counts(conn: duckdb.DuckDBPyConnection, save_path: Path = None) -> None:
    """
    Create a time series plot of daily incident counts by severity.
    
    Args:
        conn: DuckDB connection
        save_path: Optional path to save the plot
    """
    logger.info("Generating daily incident count plot...")
    
    trends_df = generate_daily_incident_trends(conn)
    
    pivot_df = trends_df.pivot(index="incident_date", columns="severity", values="incident_count")
    pivot_df = pivot_df.fillna(0)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    for severity in ["LOW", "MEDIUM", "HIGH"]:
        if severity in pivot_df.columns:
            ax.plot(pivot_df.index, pivot_df[severity], marker="o", label=severity, linewidth=2)
    
    ax.set_xlabel("Date", fontsize=12)
    ax.set_ylabel("Incident Count", fontsize=12)
    ax.set_title("Daily Incident Counts by Severity", fontsize=14, fontweight="bold")
    ax.legend(title="Severity", fontsize=10)
    ax.grid(True, alpha=0.3)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=Config.FIGURE_DPI, bbox_inches="tight")
        logger.info(f"Saved plot to: {save_path}")
    else:
        plt.show()
    
    plt.close()


def plot_mttr_heatmap(conn: duckdb.DuckDBPyConnection, save_path: Path = None) -> None:
    """
    Create a heatmap of MTTR by platform and location.
    
    Args:
        conn: DuckDB connection
        save_path: Optional path to save the plot
    """
    logger.info("Generating MTTR heatmap...")
    
    mttr_df = generate_mttr_by_platform_location(conn)
    
    pivot_df = mttr_df.pivot(index="platform", columns="location", values="mttr_min")
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    sns.heatmap(pivot_df, annot=True, fmt=".1f", cmap="YlOrRd", 
                cbar_kws={"label": "MTTR (minutes)"}, ax=ax)
    
    ax.set_title("Mean Time To Repair (MTTR) by Platform and Location", 
                fontsize=14, fontweight="bold")
    ax.set_xlabel("Location", fontsize=12)
    ax.set_ylabel("Platform", fontsize=12)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=Config.FIGURE_DPI, bbox_inches="tight")
        logger.info(f"Saved plot to: {save_path}")
    else:
        plt.show()
    
    plt.close()


def plot_failure_rate_distribution(conn: duckdb.DuckDBPyConnection, save_path: Path = None) -> None:
    """
    Create a distribution plot of asset failure rates.
    
    Args:
        conn: DuckDB connection
        save_path: Optional path to save the plot
    """
    logger.info("Generating failure rate distribution plot...")
    
    reliability_df = generate_asset_reliability(conn)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.hist(reliability_df["failure_rate"], bins=30, edgecolor="black", alpha=0.7)
    
    ax.axvline(reliability_df["failure_rate"].mean(), color="red", 
              linestyle="--", linewidth=2, label=f"Mean: {reliability_df['failure_rate'].mean():.3f}")
    ax.axvline(reliability_df["failure_rate"].median(), color="green", 
              linestyle="--", linewidth=2, label=f"Median: {reliability_df['failure_rate'].median():.3f}")
    
    ax.set_xlabel("Failure Rate", fontsize=12)
    ax.set_ylabel("Number of Assets", fontsize=12)
    ax.set_title("Distribution of Asset Failure Rates", fontsize=14, fontweight="bold")
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3, axis="y")
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=Config.FIGURE_DPI, bbox_inches="tight")
        logger.info(f"Saved plot to: {save_path}")
    else:
        plt.show()
    
    plt.close()


def plot_incident_severity_by_platform(conn: duckdb.DuckDBPyConnection, save_path: Path = None) -> None:
    """
    Create a stacked bar chart of incident severity by platform.
    
    Args:
        conn: DuckDB connection
        save_path: Optional path to save the plot
    """
    logger.info("Generating incident severity by platform plot...")
    
    incident_agg = generate_incident_aggregates(conn)
    
    pivot_df = incident_agg.pivot(index="platform", columns="severity", values="incident_count")
    pivot_df = pivot_df.fillna(0)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    pivot_df.plot(kind="bar", stacked=True, ax=ax, color=["#2ecc71", "#f39c12", "#e74c3c"])
    
    ax.set_xlabel("Platform", fontsize=12)
    ax.set_ylabel("Incident Count", fontsize=12)
    ax.set_title("Incident Count by Platform and Severity", fontsize=14, fontweight="bold")
    ax.legend(title="Severity", fontsize=10)
    ax.grid(True, alpha=0.3, axis="y")
    
    plt.xticks(rotation=0)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=Config.FIGURE_DPI, bbox_inches="tight")
        logger.info(f"Saved plot to: {save_path}")
    else:
        plt.show()
    
    plt.close()


def generate_all_visualizations(conn: duckdb.DuckDBPyConnection) -> List[Path]:
    """
    Generate all standard visualizations and save to analytics directory.
    
    Returns:
        List of saved plot file paths
    """
    logger.info("=" * 80)
    logger.info("Generating All Visualizations")
    logger.info("=" * 80)
    
    plots = []
    
    plot_path = Config.ANALYTICS_DIR / "daily_incident_counts.png"
    plot_daily_incident_counts(conn, save_path=plot_path)
    plots.append(plot_path)
    
    plot_path = Config.ANALYTICS_DIR / "mttr_heatmap.png"
    plot_mttr_heatmap(conn, save_path=plot_path)
    plots.append(plot_path)
    
    plot_path = Config.ANALYTICS_DIR / "failure_rate_distribution.png"
    plot_failure_rate_distribution(conn, save_path=plot_path)
    plots.append(plot_path)
    
    plot_path = Config.ANALYTICS_DIR / "incident_severity_by_platform.png"
    plot_incident_severity_by_platform(conn, save_path=plot_path)
    plots.append(plot_path)
    
    logger.info("=" * 80)
    logger.info(f"Generated {len(plots)} visualizations in {Config.ANALYTICS_DIR}")
    logger.info("=" * 80)
    
    return plots


def generate_executive_summary(conn: duckdb.DuckDBPyConnection) -> Dict:
    """
    Generate executive summary with key metrics.
    
    Returns:
        Dictionary with executive summary metrics
    """
    logger.info("Generating executive summary...")
    
    total_assets = conn.execute("SELECT COUNT(*) FROM dim_asset").fetchone()[0]
    total_incidents = conn.execute("SELECT COUNT(*) FROM fact_incidents").fetchone()[0]
    total_events = conn.execute("SELECT COUNT(*) FROM fact_events").fetchone()[0]
    
    avg_mttr = conn.execute("SELECT AVG(resolution_time_min) FROM fact_incidents").fetchone()[0]
    
    high_severity_count = conn.execute(
        "SELECT COUNT(*) FROM fact_incidents WHERE severity = 'HIGH'"
    ).fetchone()[0]
    
    avg_failure_rate = conn.execute("SELECT AVG(failure_rate) FROM vw_asset_health").fetchone()[0]
    
    critical_assets = conn.execute(
        "SELECT COUNT(*) FROM vw_incident_risk WHERE risk_level = 'CRITICAL'"
    ).fetchone()[0]
    
    summary = {
        "total_assets": total_assets,
        "total_incidents": total_incidents,
        "total_events": total_events,
        "avg_mttr_min": round(avg_mttr, 2) if avg_mttr else 0,
        "high_severity_incidents": high_severity_count,
        "avg_failure_rate": round(avg_failure_rate, 4) if avg_failure_rate else 0,
        "critical_risk_assets": critical_assets
    }
    
    logger.info("Executive Summary:")
    for key, value in summary.items():
        logger.info(f"  {key}: {value}")
    
    return summary


if __name__ == "__main__":
    import duckdb
    
    conn = duckdb.connect(Config.ANALYTICS_DB_PATH)
    
    export_tableau_extracts(conn)
    
    generate_all_visualizations(conn)
    
    summary = generate_executive_summary(conn)
    
    conn.close()
