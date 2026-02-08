# Notebook vs. Refactored Project: Side-by-Side Comparison

## Visual Workflow Comparison

### 🔵 Original Notebook Workflow

```
┌─────────────────────────────────────────────────────────────┐
│  ng-data-science.ipynb                                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Cell 1: Import libraries                                  │
│  ├─ import pandas, numpy, duckdb, sklearn, etc.           │
│                                                             │
│  Cell 2: Generate synthetic data                           │
│  ├─ Create assets DataFrame                                │
│  ├─ Create events DataFrame                                │
│  ├─ Create incidents DataFrame                             │
│  └─ Create telemetry list                                  │
│                                                             │
│  Cell 3: Transform data                                    │
│  ├─ Clean and validate                                     │
│  ├─ Build date dimension                                   │
│  └─ Create fact tables                                     │
│                                                             │
│  Cell 4: Load to DuckDB                                    │
│  ├─ Create connection                                      │
│  ├─ Create tables                                          │
│  └─ Insert data                                            │
│                                                             │
│  Cell 5: Data quality checks                               │
│  ├─ Check nulls                                            │
│  ├─ Check FK integrity                                     │
│  └─ Print results                                          │
│                                                             │
│  Cell 6: Train ML model                                    │
│  ├─ Prepare features                                       │
│  ├─ Train RandomForest                                     │
│  ├─ Evaluate model                                         │
│  └─ Save model                                             │
│                                                             │
│  Cell 7: Generate CSV exports                              │
│  ├─ Query aggregates                                       │
│  ├─ Export to CSV                                          │
│  └─ Print file paths                                       │
│                                                             │
│  Cell 8: Create visualizations                             │
│  ├─ Plot incident trends                                   │
│  ├─ Plot MTTR heatmap                                      │
│  └─ Save PNG files                                         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│  Manual Steps                                               │
├─────────────────────────────────────────────────────────────┤
│  1. Open Tableau Desktop                                    │
│  2. Connect to CSV files                                    │
│  3. Build dashboards                                        │
└─────────────────────────────────────────────────────────────┘
```

### 🟢 Refactored Project Workflow

```
┌─────────────────────────────────────────────────────────────┐
│  ng-defense-etl-analytics/                                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  src/ng_defense_etl/                                        │
│  │                                                          │
│  ├─ config.py                                              │
│  │  └─ All configuration in one place                      │
│  │                                                          │
│  ├─ etl.py                                                 │
│  │  ├─ generate_synthetic_sources()                        │
│  │  ├─ extract_assets()                                    │
│  │  ├─ extract_events()                                    │
│  │  ├─ extract_incidents()                                 │
│  │  ├─ transform_assets()                                  │
│  │  ├─ transform_events()                                  │
│  │  ├─ transform_incidents()                               │
│  │  ├─ load_to_duckdb()                                    │
│  │  └─ run_etl_pipeline() ← Main orchestrator             │
│  │                                                          │
│  ├─ quality.py                                             │
│  │  ├─ log_quality_issue()                                 │
│  │  ├─ check_null_rates()                                  │
│  │  ├─ check_referential_integrity()                       │
│  │  ├─ check_value_ranges()                                │
│  │  └─ run_quality_checks() ← Main function               │
│  │                                                          │
│  ├─ ml.py                                                  │
│  │  ├─ prepare_ml_dataset()                                │
│  │  ├─ preprocess_features()                               │
│  │  ├─ train_severity_model() ← Main function             │
│  │  └─ predict_severity()                                  │
│  │                                                          │
│  ├─ dashboards.py                                          │
│  │  ├─ generate_incident_aggregates()                      │
│  │  ├─ export_tableau_extracts() ← Creates CSVs           │
│  │  ├─ plot_daily_incident_counts()                        │
│  │  ├─ plot_mttr_heatmap()                                 │
│  │  └─ generate_all_visualizations()                       │
│  │                                                          │
│  └─ ontology.py                                            │
│     ├─ DataCatalog class                                   │
│     ├─ create_semantic_views()                             │
│     └─ get_business_metrics()                              │
│                                                             │
└─────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│  Run Options                                                │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Option 1: Run everything                                  │
│  $ python src/ng_defense_etl/etl.py                        │
│  $ python src/ng_defense_etl/ml.py                         │
│  $ python src/ng_defense_etl/dashboards.py                 │
│                                                             │
│  Option 2: Use as library                                  │
│  from ng_defense_etl import run_etl_pipeline               │
│  conn = run_etl_pipeline()                                 │
│                                                             │
│  Option 3: Run demo                                        │
│  $ python demo_workflow.py                                 │
│                                                             │
└─────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│  Same Manual Steps                                          │
├─────────────────────────────────────────────────────────────┤
│  1. Open Tableau Desktop                                    │
│  2. Connect to data/analytics/*.csv                         │
│  3. Build dashboards                                        │
└─────────────────────────────────────────────────────────────┘
```

---

## Code Comparison: Notebook Cell vs. Module Function

### 📓 Notebook Cell (Original)

```python
# Cell: Generate Synthetic Data
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)
NUM_ASSETS = 50
NUM_DAYS = 30

# Generate assets
asset_ids = [f"ASSET-{i:04d}" for i in range(1, NUM_ASSETS + 1)]
platforms = np.random.choice(["AIR", "GROUND", "SEA"], NUM_ASSETS)
locations = np.random.choice(["DFW", "LAX", "MEL", "PMB"], NUM_ASSETS)

assets_df = pd.DataFrame({
    'asset_id': asset_ids,
    'platform': platforms,
    'location': locations,
    'install_date': [datetime.now() - timedelta(days=np.random.randint(365, 1825)) 
                     for _ in range(NUM_ASSETS)]
})

# Generate events
events_data = []
for day in range(NUM_DAYS):
    date = datetime.now() - timedelta(days=NUM_DAYS - day)
    num_events = np.random.randint(80, 120)
    for _ in range(num_events):
        events_data.append({
            'event_id': f"EVT-{len(events_data):06d}",
            'asset_id': np.random.choice(asset_ids),
            'event_type': np.random.choice(["SENSOR_READ", "COMM_CHECK", "SYSTEM_HEALTH"]),
            'event_status': np.random.choice(["OK", "WARN", "FAIL"], p=[0.85, 0.10, 0.05]),
            'event_timestamp': date + timedelta(seconds=np.random.randint(0, 86400))
        })

events_df = pd.DataFrame(events_data)

# ... more code for incidents and telemetry ...

print(f"Generated {len(assets_df)} assets")
print(f"Generated {len(events_df)} events")
```

### 🟢 Module Function (Refactored)

```python
# src/ng_defense_etl/etl.py

def generate_synthetic_sources() -> Tuple[pd.DataFrame, pd.DataFrame, 
                                          pd.DataFrame, List[Dict]]:
    """
    Generate synthetic data sources for the defense ETL pipeline.
    
    Returns:
        Tuple containing (assets_df, events_df, incidents_df, telemetry_list)
    """
    logger.info("Generating synthetic data sources...")
    np.random.seed(42)
    
    # Generate assets
    assets_df = _generate_assets()
    logger.info(f"Generated {len(assets_df)} assets")
    
    # Generate events
    events_df = _generate_events(assets_df)
    logger.info(f"Generated {len(events_df)} events")
    
    # Generate incidents
    incidents_df = _generate_incidents(assets_df)
    logger.info(f"Generated {len(incidents_df)} incidents")
    
    # Generate telemetry
    telemetry_list = _generate_telemetry(assets_df)
    logger.info(f"Generated {len(telemetry_list)} telemetry records")
    
    return assets_df, events_df, incidents_df, telemetry_list

# Usage:
assets, events, incidents, telemetry = generate_synthetic_sources()
```

**Benefits:**
- ✅ Reusable function
- ✅ Clear return types
- ✅ Logging instead of print
- ✅ Testable
- ✅ Documented

---

## Output Comparison

### 📓 Notebook Output

```
Cell 1: ✓ Executed
Cell 2: Generated 50 assets, 2847 events
Cell 3: ✓ Data transformed
Cell 4: ✓ Loaded to DuckDB
Cell 5: Quality checks passed
Cell 6: Model trained, accuracy: 0.85
Cell 7: Exported 4 CSV files
Cell 8: Created 4 visualizations
```

### 🟢 Refactored Output

```bash
$ python demo_workflow.py

================================================================================
NG DEFENSE ETL & ANALYTICS PIPELINE - DEMO WORKFLOW
================================================================================

STEP 1: Import modules
--------------------------------------------------------------------------------
✅ All modules imported successfully!

STEP 2: Run ETL Pipeline
--------------------------------------------------------------------------------
✅ ETL pipeline completed successfully!
   Database created at: data/processed/ng_analytics.duckdb

STEP 3: Check Data Quality
--------------------------------------------------------------------------------
✅ No data quality issues found!

STEP 4: Train ML Model
--------------------------------------------------------------------------------
✅ ML model trained successfully!
   Model saved at: data/processed/severity_model.pkl
   Accuracy: 85.23%
   Features used: 8

STEP 5: Generate Tableau CSV Exports
--------------------------------------------------------------------------------
✅ Created 4 CSV files for Tableau:
   • data/analytics/incident_aggregates.csv
   • data/analytics/mttr_by_platform_location.csv
   • data/analytics/asset_reliability.csv
   • data/analytics/daily_incident_trends.csv

📊 You can now open these CSVs in Tableau Desktop!

STEP 6: Generate Visualizations
--------------------------------------------------------------------------------
✅ Created 4 visualizations:
   • data/analytics/daily_incident_counts.png
   • data/analytics/mttr_heatmap.png
   • data/analytics/failure_rate_distribution.png
   • data/analytics/incident_severity_by_platform.png

WORKFLOW COMPLETE!
```

---

## Key Advantages of Refactored Approach

| Feature | Notebook | Refactored |
|---------|----------|------------|
| **Reusability** | Copy-paste cells | Import functions |
| **Testing** | Manual | Automated (pytest) |
| **Scheduling** | Manual re-run | Cron/Task Scheduler |
| **Error Handling** | Try-except per cell | Comprehensive logging |
| **Configuration** | Hardcoded values | Centralized config.py |
| **Collaboration** | Share .ipynb | Share Python package |
| **Version Control** | Messy diffs | Clean git history |
| **Production** | Not suitable | Production-ready |
| **Documentation** | Markdown cells | README + docstrings |
| **Modularity** | All in one file | Separated concerns |

---

## Your Tableau Workflow: UNCHANGED! ✅

Both approaches produce the **exact same CSV files** that you can open in Tableau:

```
data/analytics/
├── incident_aggregates.csv           ← Same format
├── mttr_by_platform_location.csv     ← Same format
├── asset_reliability.csv             ← Same format
└── daily_incident_trends.csv         ← Same format
```

**The only difference:** Instead of clicking notebook cells, you run a Python script!

---

## Summary

**Notebook = Interactive Development**
- Great for exploration and prototyping
- Run cells one by one
- See results immediately
- Perfect for learning and demos

**Refactored = Production Deployment**
- Great for automation and collaboration
- Run entire pipeline with one command
- Scheduled execution (daily, hourly, etc.)
- Perfect for real-world applications

**Both produce the same Tableau-ready CSV files!** 🎯
