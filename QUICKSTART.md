# Quick Start Guide

## Installation

```bash
cd ng-defense-etl-analytics
pip install -r requirements.txt
```

Or install as a package:

```bash
pip install -e .
```

## Running the Pipeline

### Option 1: Run as Python Module

```bash
cd ng-defense-etl-analytics
python -m src.ng_defense_etl.etl
```

### Option 2: Run Individual Modules

```bash
cd ng-defense-etl-analytics

# Run ETL pipeline
python src/ng_defense_etl/etl.py

# Run data quality checks
python src/ng_defense_etl/quality.py

# Train ML model
python src/ng_defense_etl/ml.py

# Generate dashboards
python src/ng_defense_etl/dashboards.py

# View data catalog
python src/ng_defense_etl/ontology.py
```

### Option 3: Use as Library

```python
import sys
sys.path.insert(0, 'src')

from ng_defense_etl import run_etl_pipeline
from ng_defense_etl.ml import train_severity_model
from ng_defense_etl.dashboards import generate_all_visualizations

# Run the pipeline
conn = run_etl_pipeline(generate_data=True)

# Train ML model
model, metrics = train_severity_model(conn)

# Generate visualizations
plots = generate_all_visualizations(conn)
```

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src/ng_defense_etl --cov-report=html

# Run specific test file
pytest tests/test_etl.py -v
```

## Expected Outputs

After running the pipeline, you'll find:

```
data/
├── raw/
│   ├── assets.csv
│   ├── events.csv
│   ├── incidents.csv
│   └── telemetry.jsonl
│
├── processed/
│   ├── ng_analytics.duckdb
│   └── severity_model.pkl
│
└── analytics/
    ├── incident_aggregates.csv
    ├── mttr_by_platform_location.csv
    ├── asset_reliability.csv
    ├── daily_incident_counts.png
    ├── mttr_heatmap.png
    ├── failure_rate_distribution.png
    └── incident_severity_by_platform.png
```

## Checking Results

### View Data Quality Report

```python
import duckdb
conn = duckdb.connect('data/processed/ng_analytics.duckdb')
print(conn.execute("SELECT * FROM data_quality_issues").df())
```

### View Business Metrics

```python
from ng_defense_etl.ontology import get_business_metrics
metrics = get_business_metrics(conn)
print(metrics['platform_reliability'])
```

### Check ML Model Performance

```python
from ng_defense_etl.ml import train_severity_model
model, metrics = train_severity_model(conn, save_model=True)
print(metrics['classification_report'])
```

## Troubleshooting

### ModuleNotFoundError

If you get `ModuleNotFoundError: No module named 'ng_defense_etl'`:

```bash
# Option 1: Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"  # Linux/Mac
$env:PYTHONPATH="$PWD\src"  # Windows PowerShell

# Option 2: Install as package
pip install -e .
```

### Missing Dependencies

```bash
pip install --upgrade -r requirements.txt
```

### Permission Errors

Make sure you have write permissions to the `data/` directory.

## Next Steps

1. Review the code in `src/ng_defense_etl/`
2. Explore the generated visualizations in `data/analytics/`
3. Query the DuckDB database to explore the data
4. Modify `config.py` to customize the pipeline
5. Add your own data sources and transformations
6. Deploy to production with cron/Task Scheduler

## Production Deployment

### Linux/Mac (cron)

```bash
# Edit crontab
crontab -e

# Add daily run at 2 AM
0 2 * * * cd /path/to/ng-defense-etl-analytics && /path/to/python src/ng_defense_etl/etl.py >> logs/etl.log 2>&1
```

### Windows (Task Scheduler)

```powershell
# Create scheduled task
$action = New-ScheduledTaskAction -Execute "python" -Argument "C:\path\to\ng-defense-etl-analytics\src\ng_defense_etl\etl.py"
$trigger = New-ScheduledTaskTrigger -Daily -At 2am
Register-ScheduledTask -Action $action -Trigger $trigger -TaskName "NG-ETL-Pipeline"
```

## Support

For issues or questions:
1. Check SETUP.md for detailed instructions
2. Review PROJECT_SUMMARY.md for architecture overview
3. Read the module docstrings for API documentation
4. Check the tests/ directory for usage examples
