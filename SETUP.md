# NG Defense ETL & Analytics - Setup Guide

## Quick Setup Instructions

### 1. Install Dependencies

```bash
# Navigate to project directory
cd ng-defense-etl-analytics

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Verify Installation

```bash
# Test imports
python -c "import pandas, numpy, duckdb, sklearn; print('All dependencies installed successfully!')"
```

### 3. Run the Complete Pipeline

```bash
# Set Python path (Windows PowerShell)
$env:PYTHONPATH="$PWD\src"

# Run ETL pipeline
python -c "import sys; sys.path.insert(0, 'src'); from ng_defense_etl.etl import run_etl_pipeline; conn = run_etl_pipeline(generate_data=True); conn.close()"

# Or on Linux/Mac
export PYTHONPATH=$PWD/src
python -c "import sys; sys.path.insert(0, 'src'); from ng_defense_etl.etl import run_etl_pipeline; conn = run_etl_pipeline(generate_data=True); conn.close()"
```

### 4. Alternative: Install as Package

```bash
# Install in development mode
pip install -e .
```

Then create a `setup.py` file:

```python
from setuptools import setup, find_packages

setup(
    name="ng-defense-etl",
    version="1.0.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "numpy>=1.21.0",
        "pandas>=1.3.0",
        "duckdb>=0.8.0",
        "scikit-learn>=1.0.0",
        "matplotlib>=3.4.0",
        "seaborn>=0.11.0",
        "joblib>=1.0.0",
    ],
)
```

### 5. Run Individual Components

```python
# In Python or Jupyter
import sys
sys.path.insert(0, 'src')

from ng_defense_etl.etl import run_etl_pipeline
from ng_defense_etl.ontology import create_semantic_views, get_business_metrics
from ng_defense_etl.ml import train_severity_model, batch_predict
from ng_defense_etl.dashboards import export_tableau_extracts, generate_all_visualizations

# Run ETL
conn = run_etl_pipeline(generate_data=True)

# Create semantic views
create_semantic_views(conn)

# Get business metrics
metrics = get_business_metrics(conn)
print(metrics['platform_reliability'])

# Train ML model
model, eval_metrics = train_severity_model(conn, save_model=True)

# Generate dashboards
export_tableau_extracts(conn)
generate_all_visualizations(conn)

conn.close()
```

### 6. Run Tests

```bash
# Install pytest if not already installed
pip install pytest pytest-cov

# Run all tests
pytest tests/ -v

# Run with coverage
pytest --cov=ng_defense_etl tests/
```

## Project Structure Overview

```
ng-defense-etl-analytics/
├── src/ng_defense_etl/          # Main package
│   ├── config.py                # Configuration
│   ├── etl.py                   # ETL pipeline
│   ├── quality.py               # Data quality
│   ├── ontology.py              # Semantic layer
│   ├── ml.py                    # ML models
│   └── dashboards.py            # Analytics & viz
├── data/                        # Data directories
│   ├── raw/                     # Source data
│   ├── processed/               # DuckDB & models
│   └── analytics/               # Exports & plots
├── tests/                       # Unit tests
├── notebooks/                   # Jupyter notebooks
├── requirements.txt             # Dependencies
└── README.md                    # Documentation
```

## Expected Outputs

After running the pipeline, you should see:

### Data Files
- `data/raw/assets.csv` - Asset master data
- `data/raw/events.csv` - Event logs
- `data/raw/incidents.csv` - Incident records
- `data/raw/telemetry.jsonl` - Telemetry feed
- `data/processed/ng_analytics.duckdb` - Analytical database
- `data/processed/severity_model.pkl` - Trained ML model

### Analytics Outputs
- `data/analytics/incident_aggregates.csv`
- `data/analytics/mttr_by_platform_location.csv`
- `data/analytics/asset_reliability.csv`
- `data/analytics/daily_incident_trends.csv`
- `data/analytics/asset_health.csv`
- `data/analytics/*.png` - Visualization plots

## Troubleshooting

### ModuleNotFoundError: No module named 'ng_defense_etl'

**Solution**: Set PYTHONPATH or install as package
```bash
# Windows PowerShell
$env:PYTHONPATH="$PWD\src"

# Linux/Mac
export PYTHONPATH=$PWD/src
```

### ModuleNotFoundError: No module named 'duckdb' (or other dependencies)

**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Permission errors when creating directories

**Solution**: Ensure you have write permissions in the project directory

### DuckDB database locked

**Solution**: Close any open connections
```python
conn.close()
```

## Next Steps

1. **Customize the pipeline**: Modify `config.py` to adjust parameters
2. **Add real data sources**: Replace synthetic data generation with real data connectors
3. **Enhance ML models**: Add more features, try different algorithms
4. **Create dashboards**: Connect Tableau/Power BI to the CSV exports
5. **Schedule automation**: Set up cron jobs or Task Scheduler for daily runs
6. **Add monitoring**: Integrate with alerting systems (PagerDuty, Slack)

## Contact

For questions or issues, please refer to the main README.md or contact the project maintainer.
