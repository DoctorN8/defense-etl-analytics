# Project Architecture & Data Flow

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         DATA SOURCES (Simulated)                        │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌────────────┐ │
│  │ Assets DB    │  │ Events Log   │  │ Incidents DB │  │ Telemetry  │ │
│  │ (CSV)        │  │ (CSV)        │  │ (CSV)        │  │ (JSONL)    │ │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └─────┬──────┘ │
│         │                 │                 │                 │        │
└─────────┼─────────────────┼─────────────────┼─────────────────┼────────┘
          │                 │                 │                 │
          ▼                 ▼                 ▼                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         EXTRACTION LAYER                                │
│                      (src/ng_defense_etl/etl.py)                        │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  extract_assets()    extract_events()    extract_incidents()           │
│         │                    │                    │                     │
│         └────────────────────┴────────────────────┘                     │
│                              │                                          │
│                              ▼                                          │
│                    extract_telemetry()                                  │
│                                                                         │
└─────────────────────────────────────┬───────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      TRANSFORMATION LAYER                               │
│                      (src/ng_defense_etl/etl.py)                        │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐        │
│  │ transform_      │  │ transform_      │  │ transform_      │        │
│  │ assets()        │  │ events()        │  │ incidents()     │        │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘        │
│           │                    │                    │                  │
│           │    ┌───────────────┴────────────────┐   │                  │
│           │    │  build_dim_date()              │   │                  │
│           │    └───────────────┬────────────────┘   │                  │
│           │                    │                    │                  │
│           └────────────────────┴────────────────────┘                  │
│                                │                                        │
│                                ▼                                        │
│                    ┌───────────────────────┐                           │
│                    │  Data Quality Checks  │                           │
│                    │  (quality.py)         │                           │
│                    └───────────┬───────────┘                           │
│                                │                                        │
└────────────────────────────────┼───────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         LOADING LAYER                                   │
│                      (src/ng_defense_etl/etl.py)                        │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│                        load_to_duckdb()                                 │
│                                │                                        │
│                                ▼                                        │
│                    ┌───────────────────────┐                           │
│                    │   DuckDB Database     │                           │
│                    │  (Star Schema)        │                           │
│                    └───────────┬───────────┘                           │
│                                │                                        │
└────────────────────────────────┼───────────────────────────────────────┘
                                 │
                 ┌───────────────┼───────────────┐
                 │               │               │
                 ▼               ▼               ▼
┌──────────────────────┐ ┌──────────────┐ ┌─────────────────────┐
│   SEMANTIC LAYER     │ │  ML LAYER    │ │  ANALYTICS LAYER    │
│   (ontology.py)      │ │  (ml.py)     │ │  (dashboards.py)    │
├──────────────────────┤ ├──────────────┤ ├─────────────────────┤
│                      │ │              │ │                     │
│ • Business Views     │ │ • Feature    │ │ • Aggregations      │
│ • Data Catalog       │ │   Engineering│ │ • CSV Exports       │
│ • Metrics            │ │ • Model      │ │ • Visualizations    │
│ • Lineage            │ │   Training   │ │ • Reports           │
│                      │ │ • Predictions│ │                     │
└──────────┬───────────┘ └──────┬───────┘ └──────────┬──────────┘
           │                    │                    │
           ▼                    ▼                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                            OUTPUTS                                      │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌────────────┐ │
│  │ Business     │  │ ML Model     │  │ CSV Extracts │  │ PNG Charts │ │
│  │ Metrics      │  │ (.pkl)       │  │ (Tableau)    │  │ (Reports)  │ │
│  └──────────────┘  └──────────────┘  └──────────────┘  └────────────┘ │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Star Schema Design

```
                    ┌─────────────────────────┐
                    │      dim_date           │
                    ├─────────────────────────┤
                    │ date_key (PK)           │
                    │ full_date               │
                    │ year                    │
                    │ month                   │
                    │ day                     │
                    │ day_of_week             │
                    │ week_of_year            │
                    └────────────┬────────────┘
                                 │
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
        │                        │                        │
┌───────▼──────────┐    ┌────────▼─────────┐    ┌────────▼─────────┐
│   dim_asset      │    │  fact_events     │    │ fact_incidents   │
├──────────────────┤    ├──────────────────┤    ├──────────────────┤
│ asset_key (PK)   │◄───┤ event_key (PK)   │    │ incident_key (PK)│
│ asset_id         │    │ asset_key (FK)   │    │ asset_key (FK)   │
│ platform         │    │ date_key (FK)    │◄───┤ date_key (FK)    │
│ location         │    │ event_type       │    │ severity         │
│ install_date     │    │ event_status     │    │ resolution_time  │
│ operational_days │    │ event_timestamp  │    │ incident_date    │
└──────────────────┘    └──────────────────┘    └──────────────────┘
```

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         DAILY ETL WORKFLOW                              │
└─────────────────────────────────────────────────────────────────────────┘

  1. EXTRACT                2. TRANSFORM              3. LOAD
  ───────────               ────────────              ───────

  ┌─────────┐               ┌─────────┐               ┌─────────┐
  │ Read    │──────────────►│ Clean   │──────────────►│ Insert  │
  │ CSV/    │               │ Validate│               │ DuckDB  │
  │ JSON    │               │ Enrich  │               │ Tables  │
  └─────────┘               └─────────┘               └─────────┘
      │                         │                         │
      │                         │                         │
      ▼                         ▼                         ▼
  Raw Files              Transformed DFs            Star Schema
  data/raw/              (pandas)                   data/processed/


  4. QUALITY                5. ANALYTICS              6. ML
  ──────────               ────────────              ────

  ┌─────────┐               ┌─────────┐               ┌─────────┐
  │ Check   │               │ Query   │               │ Train   │
  │ Nulls   │               │ Agg     │               │ Model   │
  │ FKs     │               │ Export  │               │ Predict │
  └─────────┘               └─────────┘               └─────────┘
      │                         │                         │
      │                         │                         │
      ▼                         ▼                         ▼
  Quality Log            CSV Exports                Model File
  (DuckDB table)         data/analytics/            .pkl file


  7. VISUALIZE              8. REPORT                 9. DEPLOY
  ────────────             ─────────                 ─────────

  ┌─────────┐               ┌─────────┐               ┌─────────┐
  │ Plot    │               │ Summary │               │ Tableau │
  │ Charts  │               │ Metrics │               │ Power BI│
  │ Graphs  │               │ KPIs    │               │ Email   │
  └─────────┘               └─────────┘               └─────────┘
      │                         │                         │
      │                         │                         │
      ▼                         ▼                         ▼
  PNG Files              Executive Report          Dashboards
  data/analytics/        (JSON/Dict)               (External)
```

---

## Module Dependencies

```
┌─────────────────────────────────────────────────────────────────────────┐
│                            config.py                                    │
│                    (Configuration & Constants)                          │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
                             │ imported by all modules
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│   etl.py      │    │  quality.py   │    │ ontology.py   │
│               │    │               │    │               │
│ • extract     │───►│ • check_nulls │    │ • catalog     │
│ • transform   │    │ • check_fks   │    │ • views       │
│ • load        │    │ • log_issues  │    │ • metrics     │
└───────┬───────┘    └───────────────┘    └───────────────┘
        │
        │ provides DuckDB connection
        │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│   ml.py       │    │ dashboards.py │    │  __init__.py  │
│               │    │               │    │               │
│ • prepare     │    │ • aggregate   │    │ • exports     │
│ • train       │    │ • export_csv  │    │ • public API  │
│ • predict     │    │ • visualize   │    │               │
└───────────────┘    └───────────────┘    └───────────────┘
```

---

## Execution Flow

### Sequential Execution (Recommended)

```
python src/ng_defense_etl/etl.py
    │
    ├─► generate_synthetic_sources()
    ├─► extract_*()
    ├─► transform_*()
    ├─► load_to_duckdb()
    └─► run_quality_checks()
         │
         └─► Creates: data/processed/ng_analytics.duckdb

python src/ng_defense_etl/ml.py
    │
    ├─► prepare_ml_dataset()
    ├─► preprocess_features()
    └─► train_severity_model()
         │
         └─► Creates: data/processed/severity_model.pkl

python src/ng_defense_etl/dashboards.py
    │
    ├─► generate_*_aggregates()
    ├─► export_tableau_extracts()
    └─► generate_all_visualizations()
         │
         └─► Creates: data/analytics/*.csv and *.png
```

### Parallel Execution (Advanced)

```
┌─────────────────────────────────────────────────────────────┐
│  python src/ng_defense_etl/etl.py                           │
│      │                                                       │
│      └─► Creates DuckDB database                            │
│                                                              │
│  ┌───────────────────────┬────────────────────────────┐     │
│  │                       │                            │     │
│  ▼                       ▼                            ▼     │
│  python ml.py      python dashboards.py      python ontology.py
│  (can run in parallel after ETL completes)                  │
└─────────────────────────────────────────────────────────────┘
```

---

## File System Layout

```
ng-defense-etl-analytics/
│
├── src/ng_defense_etl/          ← Python package (your code)
│   ├── __init__.py
│   ├── config.py                ← Configuration
│   ├── etl.py                   ← ETL pipeline
│   ├── quality.py               ← Data quality
│   ├── ontology.py              ← Semantic layer
│   ├── ml.py                    ← Machine learning
│   └── dashboards.py            ← Analytics & viz
│
├── data/                        ← Data files (gitignored)
│   ├── raw/                     ← Source data
│   ├── processed/               ← Transformed data
│   └── analytics/               ← Outputs
│
├── tests/                       ← Unit tests
│   ├── test_etl.py
│   └── test_quality.py
│
├── notebooks/                   ← Jupyter notebooks
│
├── docs/                        ← Documentation
│   ├── README.md
│   ├── SETUP.md
│   ├── QUICKSTART.md
│   ├── HOW_TO_USE.md
│   └── ARCHITECTURE.md (this file)
│
├── requirements.txt             ← Dependencies
├── setup.py                     ← Package installer
├── .gitignore                   ← Git ignore rules
└── demo_workflow.py             ← Demo script
```

---

## Technology Stack

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         APPLICATION LAYER                               │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  Python 3.8+                                                            │
│  ├─ Pandas (data manipulation)                                          │
│  ├─ NumPy (numerical operations)                                        │
│  └─ Logging (observability)                                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                         DATA LAYER                                      │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  DuckDB (embedded analytical database)                                  │
│  ├─ OLAP queries                                                        │
│  ├─ Star schema                                                         │
│  └─ SQL interface                                                       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                         ML LAYER                                        │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  Scikit-learn (machine learning)                                        │
│  ├─ RandomForestClassifier                                              │
│  ├─ StandardScaler                                                      │
│  └─ Model evaluation                                                    │
│                                                                         │
│  Joblib (model persistence)                                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                         VISUALIZATION LAYER                             │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  Matplotlib (plotting)                                                  │
│  Seaborn (statistical visualization)                                    │
│  Tableau Desktop (external BI tool)                                     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                         TESTING LAYER                                   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  Pytest (unit testing)                                                  │
│  Pytest-cov (code coverage)                                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Summary

This architecture provides:

✅ **Modularity**: Each module has a single responsibility  
✅ **Scalability**: Can handle larger datasets with DuckDB  
✅ **Testability**: Unit tests for each module  
✅ **Maintainability**: Clear separation of concerns  
✅ **Extensibility**: Easy to add new features  
✅ **Production-Ready**: Logging, error handling, configuration  
✅ **BI Integration**: CSV exports for Tableau/Power BI  
✅ **ML Integration**: Trained models for predictions  
✅ **Data Quality**: Built-in validation and monitoring  
✅ **Semantic Layer**: Business-friendly views and metrics  
