# How to Use This Project: Simple Examples

## 🎯 Your Goal: Get CSV Files for Tableau

You want to run the pipeline and get CSV files to open in Tableau. Here's how:

---

## Method 1: Run Everything (Easiest) ⭐

Open your terminal and run these 3 commands:

```bash
cd ng-defense-etl-analytics

python src/ng_defense_etl/etl.py
python src/ng_defense_etl/ml.py
python src/ng_defense_etl/dashboards.py
```

**That's it!** Now open Tableau and load the CSV files from `data/analytics/`

---

## Method 2: Run Demo Script (Recommended for First Time)

```bash
cd ng-defense-etl-analytics
python demo_workflow.py
```

This runs everything and shows you what's happening at each step.

---

## Method 3: Use in a Jupyter Notebook (Most Similar to Original)

Create a new notebook `my_analysis.ipynb`:

```python
# Cell 1: Setup
import sys
sys.path.insert(0, 'src')

from ng_defense_etl import run_etl_pipeline
from ng_defense_etl.ml import train_severity_model
from ng_defense_etl.dashboards import export_tableau_extracts

# Cell 2: Run ETL
conn = run_etl_pipeline(generate_data=True)
print("✅ Data loaded to DuckDB")

# Cell 3: Train Model
model, metrics = train_severity_model(conn)
print(f"✅ Model accuracy: {metrics['accuracy']:.2%}")

# Cell 4: Export CSVs for Tableau
csv_files = export_tableau_extracts(conn)
print(f"✅ Created {len(csv_files)} CSV files")
for f in csv_files:
    print(f"   • {f}")

# Cell 5: Query the data
import pandas as pd
incidents = conn.execute("SELECT * FROM fact_incidents LIMIT 10").df()
print(incidents)
```

---

## Method 4: Query the Database Directly

After running the pipeline, you can query the DuckDB database:

```python
import duckdb

# Connect to the database
conn = duckdb.connect('data/processed/ng_analytics.duckdb')

# Query assets
assets = conn.execute("SELECT * FROM dim_asset").df()
print(assets.head())

# Query incidents by severity
incidents = conn.execute("""
    SELECT severity, COUNT(*) as count
    FROM fact_incidents
    GROUP BY severity
    ORDER BY count DESC
""").df()
print(incidents)

# Query MTTR by platform
mttr = conn.execute("""
    SELECT 
        a.platform,
        AVG(i.resolution_time_minutes) as avg_mttr
    FROM fact_incidents i
    JOIN dim_asset a ON i.asset_key = a.asset_key
    GROUP BY a.platform
    ORDER BY avg_mttr DESC
""").df()
print(mttr)

conn.close()
```

---

## What Gets Created

After running the pipeline, you'll have these files:

```
ng-defense-etl-analytics/
└── data/
    ├── raw/                              # Source data
    │   ├── assets.csv
    │   ├── events.csv
    │   ├── incidents.csv
    │   └── telemetry.jsonl
    │
    ├── processed/                        # Transformed data
    │   ├── ng_analytics.duckdb          # ← Query this with SQL
    │   └── severity_model.pkl           # ← ML model
    │
    └── analytics/                        # Tableau-ready files
        ├── incident_aggregates.csv       # ← Open in Tableau
        ├── mttr_by_platform_location.csv # ← Open in Tableau
        ├── asset_reliability.csv         # ← Open in Tableau
        ├── daily_incident_trends.csv     # ← Open in Tableau
        ├── daily_incident_counts.png     # ← Visualization
        ├── mttr_heatmap.png              # ← Visualization
        ├── failure_rate_distribution.png # ← Visualization
        └── incident_severity_by_platform.png # ← Visualization
```

---

## Opening in Tableau

1. **Open Tableau Desktop**
2. Click **Connect** → **To a File** → **Text file**
3. Navigate to: `ng-defense-etl-analytics/data/analytics/`
4. Select any CSV file (e.g., `incident_aggregates.csv`)
5. Build your dashboard as usual!

---

## Scheduling (Run Daily)

### Windows (Task Scheduler)

```powershell
# Create a batch file: run_pipeline.bat
cd C:\path\to\ng-defense-etl-analytics
python src\ng_defense_etl\etl.py
python src\ng_defense_etl\ml.py
python src\ng_defense_etl\dashboards.py

# Schedule it
schtasks /create /tn "NG-ETL-Pipeline" /tr "C:\path\to\run_pipeline.bat" /sc daily /st 02:00
```

### Linux/Mac (cron)

```bash
# Edit crontab
crontab -e

# Add this line (runs daily at 2 AM)
0 2 * * * cd /path/to/ng-defense-etl-analytics && python src/ng_defense_etl/etl.py && python src/ng_defense_etl/ml.py && python src/ng_defense_etl/dashboards.py
```

---

## Customizing the Pipeline

### Change Data Generation Parameters

Edit `src/ng_defense_etl/config.py`:

```python
class Config:
    NUM_ASSETS = 100        # Change from 50 to 100
    NUM_DAYS = 60           # Change from 30 to 60
    PLATFORMS = ["AIR", "GROUND", "SEA", "SPACE"]  # Add SPACE
```

### Add Your Own Data Source

Edit `src/ng_defense_etl/etl.py`:

```python
def extract_my_data() -> pd.DataFrame:
    """Extract data from my custom source."""
    df = pd.read_csv('my_data.csv')
    return df

def run_etl_pipeline(generate_data: bool = True):
    # ... existing code ...
    
    # Add your extraction
    my_data = extract_my_data()
    
    # Transform and load
    # ... rest of pipeline ...
```

### Add Custom Visualizations

Edit `src/ng_defense_etl/dashboards.py`:

```python
def plot_my_custom_chart(conn: duckdb.DuckDBPyConnection):
    """Create my custom visualization."""
    data = conn.execute("SELECT * FROM my_table").df()
    
    plt.figure(figsize=(10, 6))
    plt.plot(data['x'], data['y'])
    plt.title('My Custom Chart')
    plt.savefig(Config.ANALYTICS_DIR / 'my_chart.png')
    plt.close()
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'ng_defense_etl'"

**Solution 1:** Set PYTHONPATH
```bash
# Windows PowerShell
$env:PYTHONPATH="$PWD\src"

# Linux/Mac
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"
```

**Solution 2:** Install as package
```bash
pip install -e .
```

**Solution 3:** Add to sys.path in your script
```python
import sys
sys.path.insert(0, 'src')
```

### "No module named 'pandas'" (or other dependencies)

```bash
pip install -r requirements.txt
```

### "Permission denied" when writing files

Make sure you have write permissions to the `data/` directory:

```bash
# Linux/Mac
chmod -R 755 data/

# Windows: Right-click data folder → Properties → Security → Edit
```

---

## Quick Reference

| Task | Command |
|------|---------|
| Run full pipeline | `python src/ng_defense_etl/etl.py` |
| Train ML model | `python src/ng_defense_etl/ml.py` |
| Generate CSVs | `python src/ng_defense_etl/dashboards.py` |
| Run tests | `pytest tests/ -v` |
| View data catalog | `python src/ng_defense_etl/ontology.py` |
| Run demo | `python demo_workflow.py` |

---

## Summary

**The refactored project does the same thing as your notebook, but:**
- ✅ More organized (separate modules)
- ✅ More reusable (import functions)
- ✅ More testable (unit tests)
- ✅ More professional (production-ready)
- ✅ **Same output: CSV files for Tableau!**

**Your Tableau workflow doesn't change at all!** 🎯
