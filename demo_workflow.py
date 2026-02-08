"""
Demo Workflow: Shows how the refactored project works
This replaces running individual notebook cells with function calls.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'src'))

print("=" * 80)
print("NG DEFENSE ETL & ANALYTICS PIPELINE - DEMO WORKFLOW")
print("=" * 80)
print()

print("This script demonstrates how the refactored project works.")
print("It replaces your notebook cells with modular function calls.")
print()

print("STEP 1: Import modules (like importing libraries in notebook)")
print("-" * 80)
try:
    from ng_defense_etl import run_etl_pipeline
    from ng_defense_etl.ml import train_severity_model
    from ng_defense_etl.dashboards import (
        export_tableau_extracts,
        generate_all_visualizations,
        generate_executive_summary
    )
    from ng_defense_etl.quality import get_quality_report
    from ng_defense_etl.ontology import get_business_metrics
    print("✅ All modules imported successfully!")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("\nPlease install dependencies first:")
    print("  pip install numpy pandas duckdb scikit-learn matplotlib seaborn joblib")
    sys.exit(1)

print()
print("STEP 2: Run ETL Pipeline (replaces notebook cells 1-4)")
print("-" * 80)
print("This does:")
print("  • Generate synthetic data (assets, events, incidents, telemetry)")
print("  • Transform and validate data")
print("  • Load into DuckDB star schema")
print("  • Run data quality checks")
print()

try:
    conn = run_etl_pipeline(generate_data=True)
    print("✅ ETL pipeline completed successfully!")
    print(f"   Database created at: data/processed/ng_analytics.duckdb")
except Exception as e:
    print(f"❌ ETL pipeline failed: {e}")
    sys.exit(1)

print()
print("STEP 3: Check Data Quality (replaces notebook quality check cells)")
print("-" * 80)
try:
    quality_report = get_quality_report(conn)
    if len(quality_report) == 0:
        print("✅ No data quality issues found!")
    else:
        print(f"⚠️  Found {len(quality_report)} quality issues:")
        print(quality_report.to_string(index=False))
except Exception as e:
    print(f"❌ Quality check failed: {e}")

print()
print("STEP 4: Train ML Model (replaces notebook ML cells)")
print("-" * 80)
try:
    model, metrics = train_severity_model(conn, save_model=True)
    print("✅ ML model trained successfully!")
    print(f"   Model saved at: data/processed/severity_model.pkl")
    print(f"   Accuracy: {metrics['accuracy']:.2%}")
    print(f"   Features used: {len(metrics['feature_names'])}")
except Exception as e:
    print(f"❌ ML training failed: {e}")

print()
print("STEP 5: Generate Tableau CSV Exports (replaces notebook export cells)")
print("-" * 80)
try:
    csv_files = export_tableau_extracts(conn)
    print(f"✅ Created {len(csv_files)} CSV files for Tableau:")
    for csv_file in csv_files:
        print(f"   • {csv_file}")
    print()
    print("📊 You can now open these CSVs in Tableau Desktop!")
except Exception as e:
    print(f"❌ CSV export failed: {e}")

print()
print("STEP 6: Generate Visualizations (replaces notebook plot cells)")
print("-" * 80)
try:
    plots = generate_all_visualizations(conn)
    print(f"✅ Created {len(plots)} visualizations:")
    for plot in plots:
        print(f"   • {plot}")
except Exception as e:
    print(f"❌ Visualization generation failed: {e}")

print()
print("STEP 7: Generate Executive Summary (bonus feature)")
print("-" * 80)
try:
    summary = generate_executive_summary(conn)
    print("✅ Executive Summary:")
    print(f"   • Total Assets: {summary['total_assets']}")
    print(f"   • Total Events: {summary['total_events']}")
    print(f"   • Total Incidents: {summary['total_incidents']}")
    print(f"   • Average MTTR: {summary['avg_mttr_minutes']:.1f} minutes")
    print(f"   • High Severity Incidents: {summary['high_severity_incidents']}")
    print(f"   • Overall Failure Rate: {summary['overall_failure_rate']:.2%}")
except Exception as e:
    print(f"❌ Summary generation failed: {e}")

print()
print("STEP 8: View Business Metrics (semantic layer)")
print("-" * 80)
try:
    metrics = get_business_metrics(conn)
    print("✅ Business metrics generated:")
    print(f"   • Platform Reliability: {len(metrics['platform_reliability'])} rows")
    print(f"   • Location Performance: {len(metrics['location_performance'])} rows")
    print(f"   • Incident Trends: {len(metrics['incident_trends'])} rows")
    print(f"   • High Risk Assets: {len(metrics['high_risk_assets'])} rows")
except Exception as e:
    print(f"❌ Metrics generation failed: {e}")

print()
print("=" * 80)
print("WORKFLOW COMPLETE!")
print("=" * 80)
print()
print("What you can do now:")
print("  1. Open Tableau Desktop")
print("  2. Connect to: data/analytics/*.csv")
print("  3. Build your dashboards as usual!")
print()
print("Or query the database directly:")
print("  import duckdb")
print("  conn = duckdb.connect('data/processed/ng_analytics.duckdb')")
print("  conn.execute('SELECT * FROM dim_asset LIMIT 5').df()")
print()
print("Or explore the visualizations:")
print("  Open: data/analytics/*.png")
print()

conn.close()
