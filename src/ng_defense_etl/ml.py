"""
Machine Learning Module (FR-6)

Implements predictive models for incident severity and risk assessment.
Demonstrates ML integration within an operational ETL pipeline.

Functional Requirements Addressed:
- FR-6: Machine Learning model integration
- Incident severity prediction
- Model training, evaluation, and inference
"""

import logging
from pathlib import Path
from typing import Dict, Tuple

import duckdb
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from .config import Config

logging.basicConfig(level=Config.LOG_LEVEL, format=Config.LOG_FORMAT)
logger = logging.getLogger(__name__)


def prepare_ml_dataset(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    Prepare ML training dataset by joining incidents with asset features.
    
    Features include:
    - Asset platform and location
    - Historical incident counts
    - Event failure rates
    - Average resolution times
    
    Args:
        conn: DuckDB connection to analytical database
    
    Returns:
        DataFrame with features and target variable (severity)
    """
    logger.info("Preparing ML dataset...")
    
    ml_df = conn.execute("""
        SELECT 
            i.incident_id,
            i.severity,
            i.resolution_time_min,
            a.platform,
            a.location,
            ah.total_incidents,
            ah.high_severity_incidents,
            ah.avg_resolution_time_min,
            ah.total_events,
            ah.failed_events,
            ah.failure_rate
        FROM fact_incidents i
        JOIN dim_asset a ON i.asset_id = a.asset_id
        LEFT JOIN vw_asset_health ah ON a.asset_id = ah.asset_id
    """).fetchdf()
    
    ml_df = ml_df.fillna(0)
    
    logger.info(f"Prepared ML dataset with {len(ml_df)} records and {len(ml_df.columns)} features")
    
    return ml_df


def preprocess_features(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, StandardScaler, Dict]:
    """
    Preprocess features for ML model training.
    
    Steps:
    1. One-hot encode categorical variables (platform, location)
    2. Scale numeric features
    3. Encode target variable (severity)
    
    Args:
        df: Raw feature DataFrame
    
    Returns:
        Tuple of (X_scaled, y_encoded, scaler, encoding_map)
    """
    logger.info("Preprocessing features...")
    
    df_processed = df.copy()
    
    df_processed = pd.get_dummies(df_processed, columns=["platform", "location"], drop_first=True)
    
    severity_map = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
    y = df_processed["severity"].map(severity_map).values
    
    feature_cols = [col for col in df_processed.columns 
                   if col not in ["incident_id", "severity"]]
    X = df_processed[feature_cols].values
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    encoding_map = {
        "severity_map": severity_map,
        "feature_columns": feature_cols
    }
    
    logger.info(f"Preprocessed features: {X_scaled.shape[1]} features, {len(y)} samples")
    
    return X_scaled, y, scaler, encoding_map


def train_severity_model(conn: duckdb.DuckDBPyConnection, 
                         save_model: bool = True) -> Tuple[RandomForestClassifier, Dict]:
    """
    Train a Random Forest classifier to predict incident severity.
    
    Args:
        conn: DuckDB connection to analytical database
        save_model: Whether to save the trained model to disk
    
    Returns:
        Tuple of (trained_model, evaluation_metrics)
    """
    logger.info("=" * 80)
    logger.info("Training Incident Severity Prediction Model")
    logger.info("=" * 80)
    
    ml_df = prepare_ml_dataset(conn)
    
    X, y, scaler, encoding_map = preprocess_features(ml_df)
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, 
        test_size=Config.ML_TEST_SIZE, 
        random_state=Config.ML_RANDOM_STATE,
        stratify=y
    )
    
    logger.info(f"Training set: {len(X_train)} samples")
    logger.info(f"Test set: {len(X_test)} samples")
    
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=Config.ML_MAX_DEPTH,
        random_state=Config.ML_RANDOM_STATE,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    
    severity_labels = ["LOW", "MEDIUM", "HIGH"]
    
    logger.info("\nClassification Report:")
    report = classification_report(y_test, y_pred, target_names=severity_labels)
    logger.info(f"\n{report}")
    
    conf_matrix = confusion_matrix(y_test, y_pred)
    logger.info("\nConfusion Matrix:")
    logger.info(f"\n{conf_matrix}")
    
    feature_importance = pd.DataFrame({
        "feature": encoding_map["feature_columns"],
        "importance": model.feature_importances_
    }).sort_values("importance", ascending=False)
    
    logger.info("\nTop 10 Feature Importances:")
    logger.info(f"\n{feature_importance.head(10)}")
    
    train_score = model.score(X_train, y_train)
    test_score = model.score(X_test, y_test)
    
    logger.info(f"\nTraining Accuracy: {train_score:.4f}")
    logger.info(f"Test Accuracy: {test_score:.4f}")
    
    evaluation_metrics = {
        "train_accuracy": train_score,
        "test_accuracy": test_score,
        "classification_report": report,
        "confusion_matrix": conf_matrix,
        "feature_importance": feature_importance
    }
    
    if save_model:
        model_artifacts = {
            "model": model,
            "scaler": scaler,
            "encoding_map": encoding_map
        }
        
        Config.ML_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(model_artifacts, Config.ML_MODEL_PATH)
        logger.info(f"\nModel saved to: {Config.ML_MODEL_PATH}")
    
    logger.info("=" * 80)
    logger.info("Model Training Completed")
    logger.info("=" * 80)
    
    return model, evaluation_metrics


def load_model() -> Dict:
    """
    Load a trained model from disk.
    
    Returns:
        Dictionary containing model, scaler, and encoding_map
    """
    if not Config.ML_MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found at {Config.ML_MODEL_PATH}. Train a model first.")
    
    logger.info(f"Loading model from: {Config.ML_MODEL_PATH}")
    model_artifacts = joblib.load(Config.ML_MODEL_PATH)
    
    return model_artifacts


def predict_severity(asset_features: Dict) -> Dict:
    """
    Predict incident severity for a given asset.
    
    Args:
        asset_features: Dictionary containing asset features:
            - platform: str
            - location: str
            - total_incidents: int
            - high_severity_incidents: int
            - avg_resolution_time_min: float
            - total_events: int
            - failed_events: int
            - failure_rate: float
    
    Returns:
        Dictionary with prediction and probabilities
    """
    model_artifacts = load_model()
    model = model_artifacts["model"]
    scaler = model_artifacts["scaler"]
    encoding_map = model_artifacts["encoding_map"]
    
    feature_df = pd.DataFrame([asset_features])
    
    feature_df = pd.get_dummies(feature_df, columns=["platform", "location"], drop_first=True)
    
    for col in encoding_map["feature_columns"]:
        if col not in feature_df.columns:
            feature_df[col] = 0
    
    feature_df = feature_df[encoding_map["feature_columns"]]
    
    X = scaler.transform(feature_df.values)
    
    prediction = model.predict(X)[0]
    probabilities = model.predict_proba(X)[0]
    
    severity_map_inv = {v: k for k, v in encoding_map["severity_map"].items()}
    predicted_severity = severity_map_inv[prediction]
    
    result = {
        "predicted_severity": predicted_severity,
        "confidence": float(probabilities[prediction]),
        "probabilities": {
            "LOW": float(probabilities[0]),
            "MEDIUM": float(probabilities[1]),
            "HIGH": float(probabilities[2])
        }
    }
    
    logger.info(f"Prediction: {predicted_severity} (confidence: {result['confidence']:.2%})")
    
    return result


def batch_predict(conn: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """
    Generate predictions for all assets in the database.
    
    Args:
        conn: DuckDB connection to analytical database
    
    Returns:
        DataFrame with asset_id and predicted severity
    """
    logger.info("Generating batch predictions...")
    
    model_artifacts = load_model()
    model = model_artifacts["model"]
    scaler = model_artifacts["scaler"]
    encoding_map = model_artifacts["encoding_map"]
    
    asset_features = conn.execute("""
        SELECT 
            a.asset_id,
            a.platform,
            a.location,
            COALESCE(ah.total_incidents, 0) as total_incidents,
            COALESCE(ah.high_severity_incidents, 0) as high_severity_incidents,
            COALESCE(ah.avg_resolution_time_min, 0) as avg_resolution_time_min,
            COALESCE(ah.total_events, 0) as total_events,
            COALESCE(ah.failed_events, 0) as failed_events,
            COALESCE(ah.failure_rate, 0) as failure_rate
        FROM dim_asset a
        LEFT JOIN vw_asset_health ah ON a.asset_id = ah.asset_id
    """).fetchdf()
    
    asset_ids = asset_features["asset_id"].values
    
    feature_df = asset_features.drop("asset_id", axis=1)
    feature_df = pd.get_dummies(feature_df, columns=["platform", "location"], drop_first=True)
    
    for col in encoding_map["feature_columns"]:
        if col not in feature_df.columns:
            feature_df[col] = 0
    
    feature_df = feature_df[encoding_map["feature_columns"]]
    
    X = scaler.transform(feature_df.values)
    
    predictions = model.predict(X)
    probabilities = model.predict_proba(X)
    
    severity_map_inv = {v: k for k, v in encoding_map["severity_map"].items()}
    
    results_df = pd.DataFrame({
        "asset_id": asset_ids,
        "predicted_severity": [severity_map_inv[p] for p in predictions],
        "confidence": [probabilities[i, predictions[i]] for i in range(len(predictions))],
        "prob_low": probabilities[:, 0],
        "prob_medium": probabilities[:, 1],
        "prob_high": probabilities[:, 2]
    })
    
    logger.info(f"Generated predictions for {len(results_df)} assets")
    
    return results_df


if __name__ == "__main__":
    import duckdb
    
    conn = duckdb.connect(Config.ANALYTICS_DB_PATH)
    
    model, metrics = train_severity_model(conn)
    
    predictions = batch_predict(conn)
    print("\nSample Predictions:")
    print(predictions.head(10))
    
    conn.close()
