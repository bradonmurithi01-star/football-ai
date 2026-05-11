import numpy as np
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import SessionLocal
from app.models import Match
import joblib
import xgboost as xgb
from sklearn.linear_model import SGDClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

print("🔄 Training AI Prediction Models...")

def train_models():
    db = SessionLocal()
    
    # Get finished matches
    matches = db.query(Match).filter(
        Match.status == 'finished',
        Match.final_score_home.isnot(None)
    ).limit(500).all()
    
    if len(matches) < 10:
        print(f"⚠️ Only {len(matches)} matches found. Need at least 10 for training.")
        db.close()
        return False
    
    print(f"📊 Found {len(matches)} matches for training")
    
    # Simple training with basic features
    X = []
    y = []
    
    for match in matches:
        # Basic features
        features = [
            match.home_ranking or 10,
            match.away_ranking or 10,
            match.home_odds or 2.5,
            match.draw_odds or 3.2,
            match.away_odds or 2.8,
        ]
        
        # Result
        if match.final_score_home > match.final_score_away:
            result = 0
        elif match.final_score_home == match.final_score_away:
            result = 1
        else:
            result = 2
        
        X.append(features)
        y.append(result)
    
    X = np.array(X)
    y = np.array(y)
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Train models
    print("🤖 Training XGBoost...")
    dtrain = xgb.DMatrix(X_scaled, label=y)
    params = {'max_depth': 4, 'eta': 0.1, 'objective': 'multi:softprob', 'num_class': 3}
    xgb_model = xgb.train(params, dtrain, num_boost_round=50)
    
    print("⚡ Training SGD...")
    sgd_model = SGDClassifier(max_iter=500, random_state=42)
    sgd_model.fit(X_scaled, y)
    
    # Save models
    xgb_model.save_model('xgb_model_cpu.json')
    joblib.dump(sgd_model, 'sgd_model_cpu.pkl')
    joblib.dump(scaler, 'preprocessor_cpu.pkl')
    joblib.dump({'weights': {'xgb': 0.6, 'sgd': 0.4}}, 'ensemble_model_cpu.pkl')
    
    print("✅ Models trained and saved successfully!")
    db.close()
    return True

if __name__ == "__main__":
    train_models()
