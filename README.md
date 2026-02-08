# NG Defense ETL & Analytics Pipeline

A production-ready ETL pipeline demonstrating data engineering best practices for defense asset telemetry, events, and incident management. Built to showcase capabilities relevant to **L3Harris Technologies** and similar defense/aerospace organizations.

## 🎯 Project Overview

This project simulates a real-world scenario where an engineering organization needs daily integrated analytics from heterogeneous data sources:

- **Relational operations database** (SQL-like) for assets, events, and incidents
- **CSV log extracts** from external systems
- **JSON-based telemetry feeds** from sensors and monitoring systems

The pipeline consolidates these sources into a **star schema data warehouse**, implements comprehensive **data quality checks**, generates **automated analytics outputs**, and integrates a **machine learning model** for predictive incident severity assessment.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     DATA SOURCES                                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ Assets   │  │ Events   │  │Incidents │  │Telemetry │       │
│  │  (CSV)   │  │  (CSV)   │  │  (CSV)   │  │  (JSON)  │       │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘       │
└───────┼─────────────┼─────────────┼─────────────┼──────────────┘
        │             │             │             │
        └─────────────┴─────────────┴─────────────┘
                      │
        ┌─────────────▼──────────────┐
        │   EXTRACT & VALIDATE       │
        │   (etl.py, quality.py)     │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │   TRANSFORM & ENRICH       │
        │   (Star Schema Design)     │
        │   - dim_asset              │
        │   - dim_date               │
        │   - fact_events            │
        │   - fact_incidents         │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │   LOAD TO WAREHOUSE        │
        │   (DuckDB Analytics DB)    │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │   SEMANTIC LAYER           │
        │   (ontology.py)            │
        │   - vw_asset_health        │
        │   - vw_incident_risk       │
        │   - Business metrics       │
        └─────────────┬──────────────┘
                      │
        ┌─────────────┴──────────────┐
        │                            │
┌───────▼────────┐         ┌────────▼────────┐
│  ANALYTICS     │         │  ML MODELS      │
│  (dashboards)  │         │  (ml.py)        │
│  - Tableau CSVs│         │  - Severity     │
│  - Plots       │         │    Prediction   │
│  - Reports     │         │  - Risk Scoring │
└────────────────┘         └─────────────────┘
```

## 📋 Functional Requirements

| ID | Requirement | Implementation |
|----|-------------|----------------|
| **FR-1** | Data Ingestion from heterogeneous sources | `etl.py`: Extract functions for CSV, JSON, SQL sources |
| **FR-2** | Data Transformation & Standardization | `etl.py`: Transform functions with business logic |
| **FR-3** | Data Quality Validation | `quality.py`: Null checks, FK integrity, range validation |
| **FR-4** | Load to Analytical Warehouse | `etl.py`: DuckDB star schema implementation |
| **FR-5** | Automated Analytics & Visualization | `dashboards.py`: Tableau exports, plots, reports |
| **FR-6** | ML Model Integration | `ml.py`: Random Forest severity prediction |
| **FR-7** | Operations & Security Logging | `quality.py`: Quality issue tracking, audit logs |
| **FR-8** | Semantic Layer & Data Catalog | `ontology.py`: Business views, metadata, lineage |

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip or conda

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd ng-defense-etl-analytics

# Install dependencies
pip install -r requirements.txt

# Or using conda
conda env create -f environment.yml
conda activate ng-defense-etl
```

### Running the Pipeline

#### Option 1: Run Complete Pipeline (Recommended for First Time)

```bash
# Run the full ETL pipeline with all components
python -m ng_defense_etl.etl
```

This will:
1. Generate synthetic data sources
2. Extract data from raw files
3. Transform and validate data
4. Load to DuckDB warehouse
5. Run quality checks
6. Create semantic views

#### Option 2: Run Individual Components

```bash
# Run ETL only
python -m ng_defense_etl.etl

# Train ML model
python -m ng_defense_etl.ml

# Generate dashboards and exports
python -m ng_defense_etl.dashboards

# View data catalog
python -m ng_defense_etl.ontology
```

#### Option 3: Interactive Notebook

```bash
# Launch Jupyter
jupyter notebook notebooks/ng-defense-etl-portfolio.ipynb
```

## 📁 Project Structure

```
ng-defense-etl-analytics/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── .gitignore                         # Git ignore rules
│
├── src/
│   └── ng_defense_etl/               # Main package
│       ├── __init__.py               # Package initialization
│       ├── config.py                 # Configuration & constants
│       ├── etl.py                    # ETL pipeline (FR-1 to FR-4)
│       ├── quality.py                # Data quality checks (FR-3, FR-7)
│       ├── ontology.py               # Semantic layer (FR-8)
│       ├── ml.py                     # ML models (FR-6)
│       └── dashboards.py             # Analytics & viz (FR-5)
│
├── notebooks/
│   └── ng-defense-etl-portfolio.ipynb # Interactive demo notebook
│
├── data/
│   ├── raw/                          # Source data files
│   │   ├── assets.csv
│   │   ├── events.csv
│   │   ├── incidents.csv
│   │   └── telemetry.jsonl
│   ├── processed/                    # Processed data & models
│   │   ├── ng_analytics.duckdb       # Main analytical database
│   │   └── severity_model.pkl        # Trained ML model
│   └── analytics/                    # Exports & visualizations
│       ├── *.csv                     # Tableau extracts
│       └── *.png                     # Generated plots
│
└── tests/
    ├── test_etl.py                   # ETL unit tests
    └── test_quality.py               # Quality check tests
```

## 🔧 Key Features

### 1. Heterogeneous Data Integration
- **CSV ingestion**: Asset master data, event logs, incident records
- **JSON streaming**: Real-time telemetry feeds
- **SQL compatibility**: DuckDB for analytical queries

### 2. Star Schema Data Warehouse
- **Dimensions**: `dim_asset`, `dim_date`
- **Facts**: `fact_events`, `fact_incidents`
- **Optimized for analytics**: Fast aggregations, time-series analysis

### 3. Comprehensive Data Quality
- **Null rate monitoring**: Track missing data across all tables
- **Referential integrity**: FK validation between facts and dimensions
- **Range validation**: Ensure numeric values within expected bounds
- **Enum validation**: Verify categorical values against valid sets
- **Quality issue tracking**: Persistent log of all quality violations

### 4. Semantic Layer & Business Ontology
- **Business-friendly views**: `vw_asset_health`, `vw_incident_risk`, `vw_incident_summary`
- **Data catalog**: Metadata, ownership, classification for all entities
- **Data lineage**: Source-to-target mappings and transformations

### 5. Machine Learning Integration
- **Incident severity prediction**: Random Forest classifier
- **Feature engineering**: Asset reliability metrics, historical patterns
- **Model evaluation**: Classification reports, confusion matrices
- **Batch scoring**: Predict risk for all assets

### 6. Automated Analytics & Reporting
- **Tableau/Power BI exports**: Pre-aggregated CSV extracts
- **Visualizations**: Time-series plots, heatmaps, distributions
- **Executive summaries**: Key metrics and KPIs
- **Operational dashboards**: MTTR, failure rates, incident trends

## 📊 Sample Outputs

### Data Quality Report
```
Table: fact_events
  - Null Rate: 0.02% (within threshold)
  - FK Integrity: 100% (all events linked to valid assets)
  - Range Violations: 0 (CPU/Memory loads within 0-100%)

Table: fact_incidents
  - Null Rate: 0.01%
  - FK Integrity: 100%
  - High Severity Incidents: 127 (15% of total)
```

### ML Model Performance
```
Incident Severity Prediction Model
  - Training Accuracy: 0.89
  - Test Accuracy: 0.85
  - Precision (HIGH): 0.82
  - Recall (HIGH): 0.79
  - F1-Score (HIGH): 0.80
```

### Executive Summary
```
Total Assets: 50
Total Incidents: 847
Average MTTR: 145.3 minutes
High Severity Incidents: 127
Critical Risk Assets: 5
Average Failure Rate: 0.048
```

## 🔄 Operational Deployment

### Scheduling with Cron (Linux/Mac)

```bash
# Edit crontab
crontab -e

# Run ETL daily at 2 AM
0 2 * * * cd /path/to/ng-defense-etl-analytics && /path/to/python -m ng_defense_etl.etl >> /var/log/ng-etl.log 2>&1

# Generate dashboards daily at 3 AM
0 3 * * * cd /path/to/ng-defense-etl-analytics && /path/to/python -m ng_defense_etl.dashboards >> /var/log/ng-dashboards.log 2>&1
```

### Scheduling with Task Scheduler (Windows)

```powershell
# Create scheduled task for daily ETL
schtasks /create /tn "NG-ETL-Daily" /tr "python -m ng_defense_etl.etl" /sc daily /st 02:00
```

### Monitoring & Alerting

```bash
# Check for quality issues
python -c "from ng_defense_etl.quality import get_quality_report; import duckdb; conn = duckdb.connect('data/processed/ng_analytics.duckdb'); print(get_quality_report(conn))"

# Check ETL logs
tail -f /var/log/ng-etl.log

# Alert on critical quality issues (integrate with PagerDuty, Slack, etc.)
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run specific test module
pytest tests/test_etl.py -v

# Run with coverage
pytest --cov=ng_defense_etl tests/
```

## 🔐 Security & Compliance

- **Data Classification**: All entities tagged with classification levels (CONTROLLED UNCLASSIFIED)
- **Audit Logging**: All quality issues and ETL runs logged with timestamps
- **No PII/PHI**: Synthetic data only, no real sensitive information
- **Access Control**: Database-level permissions (configure in production)

## 📈 Performance Characteristics

- **ETL Runtime**: ~5-10 seconds for 50 assets, 30 days of data
- **Database Size**: ~5 MB for sample dataset
- **ML Training**: ~2-3 seconds for Random Forest model
- **Scalability**: DuckDB handles millions of rows efficiently

## 🛠️ Technology Stack

- **Python 3.8+**: Core language
- **DuckDB**: Embedded analytical database
- **Pandas**: Data manipulation
- **NumPy**: Numerical operations
- **Scikit-learn**: Machine learning
- **Matplotlib/Seaborn**: Visualization
- **Joblib**: Model serialization
- **Jupyter**: Interactive notebooks

## 🎓 Skills Demonstrated

This project showcases:

✅ **Data Engineering**: ETL pipeline design, star schema modeling, data quality  
✅ **SQL & Databases**: DuckDB, complex queries, view creation  
✅ **Python Development**: Modular design, OOP, logging, error handling  
✅ **Machine Learning**: Feature engineering, model training, evaluation  
✅ **Data Visualization**: Matplotlib, Seaborn, business dashboards  
✅ **Software Engineering**: Git, testing, documentation, project structure  
✅ **Domain Knowledge**: Defense/aerospace asset management, telemetry, incidents  
✅ **Requirements Traceability**: FR mapping, documentation, test coverage  

## 📞 Contact & Portfolio

**Your Name**  
Email: your.email@example.com  
LinkedIn: linkedin.com/in/yourprofile  
GitHub: github.com/yourusername  

## 📄 License

This project is for portfolio demonstration purposes.

---

**Built for L3Harris Technologies and similar defense/aerospace data engineering roles.**
