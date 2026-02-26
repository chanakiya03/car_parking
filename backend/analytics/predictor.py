"""
ML-Based Occupancy Prediction System
Uses RandomForestRegressor to predict parking occupancy.
Features: hour, day_of_week, past_occupancy
Target: predicted_occupancy_percentage
"""

import os
import json
import logging
import pickle
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Lazy imports for heavy ML libraries
np = None
pd = None
RandomForestRegressor = None
train_test_split = None

def _ensure_ml_imports():
    """Lazy import heavy ML libraries only when needed."""
    global np, pd, RandomForestRegressor, train_test_split
    if np is None:
        import numpy as np
    if pd is None:
        import pandas as pd
    if RandomForestRegressor is None:
        from sklearn.ensemble import RandomForestRegressor
    if train_test_split is None:
        from sklearn.model_selection import train_test_split

MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')
MODEL_PATH = os.path.join(MODEL_DIR, 'occupancy_model.pkl')
DATA_PATH = os.path.join(MODEL_DIR, 'training_data.csv')


def generate_synthetic_data(num_days=90, total_slots=100):
    """
    Generate synthetic parking data for model training.
    Simulates realistic parking patterns:
    - Peak hours: 9-11 AM & 5-7 PM (weekdays)
    - Low hours: Late night (11 PM - 5 AM)
    - Weekends: Lower overall occupancy
    """
    _ensure_ml_imports()
    os.makedirs(MODEL_DIR, exist_ok=True)
    
    data = []
    base_date = datetime.now() - timedelta(days=num_days)

    for day in range(num_days):
        current_date = base_date + timedelta(days=day)
        day_of_week = current_date.weekday()  # 0=Monday, 6=Sunday
        is_weekend = day_of_week >= 5

        for hour in range(24):
            # Base occupancy pattern
            if is_weekend:
                if 10 <= hour <= 20:
                    base_occ = np.random.uniform(30, 60)
                else:
                    base_occ = np.random.uniform(5, 25)
            else:
                if 9 <= hour <= 11:  # Morning peak
                    base_occ = np.random.uniform(65, 95)
                elif 17 <= hour <= 19:  # Evening peak
                    base_occ = np.random.uniform(70, 95)
                elif 12 <= hour <= 16:  # Midday
                    base_occ = np.random.uniform(50, 80)
                elif 7 <= hour <= 8:  # Early morning
                    base_occ = np.random.uniform(30, 55)
                elif 20 <= hour <= 22:  # Late evening
                    base_occ = np.random.uniform(25, 50)
                else:  # Night
                    base_occ = np.random.uniform(3, 15)

            # Add some noise
            occupancy = max(0, min(100, base_occ + np.random.normal(0, 5)))

            data.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'hour': hour,
                'day_of_week': day_of_week,
                'is_weekend': int(is_weekend),
                'occupancy_percentage': round(occupancy, 1),
                'occupied_slots': int(round(occupancy / 100 * total_slots)),
            })

    df = pd.DataFrame(data)
    df.to_csv(DATA_PATH, index=False)
    logger.info(f"Generated {len(df)} records of synthetic training data")
    return df


def train_model():
    """Train the RandomForestRegressor model on parking data."""
    _ensure_ml_imports()
    os.makedirs(MODEL_DIR, exist_ok=True)

    # Load or generate training data
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)
    else:
        df = generate_synthetic_data()

    # Features
    features = ['hour', 'day_of_week', 'is_weekend']

    # Add rolling average (past occupancy) - average of same hour in last 7 days
    df['past_occupancy'] = df.groupby('hour')['occupancy_percentage'].transform(
        lambda x: x.rolling(7, min_periods=1).mean()
    )
    features.append('past_occupancy')

    X = df[features].values
    y = df['occupancy_percentage'].values

    # Split and train
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)

    # Evaluate
    score = model.score(X_test, y_test)
    logger.info(f"Model R² Score: {score:.4f}")

    # Save model
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(model, f)

    logger.info(f"Model saved to {MODEL_PATH}")
    return model, score


def load_model():
    """Load the trained model, train if not exists. Resilient to unpickling errors."""
    if not os.path.exists(MODEL_PATH):
        logger.info("Model not found, training new one...")
        model, _ = train_model()
        return model

    try:
        with open(MODEL_PATH, 'rb') as f:
            return pickle.load(f)
    except Exception as e:
        logger.error(f"Error loading model: {e}. Retraining...")
        # If model is corrupt or version mismatch, delete and retrain
        try:
            os.remove(MODEL_PATH)
        except:
            pass
        model, _ = train_model()
        return model


def predict_occupancy_24h(current_occupancy=None):
    """
    Predict occupancy for the next 24 hours.
    
    Returns: List of {hour, predicted_occupancy, predicted_slots}
    """
    _ensure_ml_imports()
    model = load_model()
    now = datetime.now()
    predictions = []

    for i in range(24):
        future = now + timedelta(hours=i)
        hour = future.hour
        day_of_week = future.weekday()
        is_weekend = int(day_of_week >= 5)
        past_occ = current_occupancy if current_occupancy else 50.0

        features = np.array([[hour, day_of_week, is_weekend, past_occ]])
        predicted = float(model.predict(features)[0])
        predicted = max(0, min(100, predicted))

        predictions.append({
            'hour': f"{hour:02d}:00",
            'time_label': future.strftime('%I %p'),
            'predicted_occupancy': round(predicted, 1),
            'predicted_slots': int(round(predicted / 100 * 100)),  # Assuming 100 total slots
        })

    return predictions


def get_peak_hours():
    """Analyze and return peak parking hours."""
    _ensure_ml_imports()
    model = load_model()
    now = datetime.now()
    day_of_week = now.weekday()
    is_weekend = int(day_of_week >= 5)

    hourly_predictions = []
    for hour in range(24):
        features = np.array([[hour, day_of_week, is_weekend, 50.0]])
        predicted = float(model.predict(features)[0])
        hourly_predictions.append({
            'hour': hour,
            'time_label': f"{hour:02d}:00",
            'predicted_occupancy': round(max(0, min(100, predicted)), 1),
        })

    # Sort by occupancy to find peaks
    sorted_hours = sorted(hourly_predictions, key=lambda x: x['predicted_occupancy'], reverse=True)
    peak_hours = sorted_hours[:5]
    low_hours = sorted_hours[-5:]

    return {
        'all_hours': hourly_predictions,
        'peak_hours': peak_hours,
        'low_hours': low_hours,
    }


def get_revenue_forecast(rate_per_hour=20, total_slots=100):
    """Forecast revenue based on predicted occupancy."""
    predictions = predict_occupancy_24h()
    total_predicted_revenue = 0

    for pred in predictions:
        occupied = pred['predicted_slots']
        revenue = occupied * rate_per_hour
        pred['predicted_revenue'] = revenue
        total_predicted_revenue += revenue

    return {
        'hourly_forecast': predictions,
        'total_24h_revenue': total_predicted_revenue,
        'average_hourly_revenue': round(total_predicted_revenue / 24, 2),
    }
