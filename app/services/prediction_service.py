import numpy as np
import xgboost as xgb
import joblib
import os
from datetime import datetime
from contextlib import contextmanager

from app.database import SessionLocal
from app.models import Match, Team, ModelPrediction


@contextmanager
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class PredictionService:
    def __init__(self):
        self.models_loaded = False
        self.load_models()

    # ===============================
    # MODEL LOADING
    # ===============================
    def load_models(self):
        try:
            if os.path.exists('xgb_model_cpu.json'):
                self.xgb_model = xgb.Booster()
                self.xgb_model.load_model('xgb_model_cpu.json')

                self.scaler = joblib.load('preprocessor_cpu.pkl')
                self.sgd_model = joblib.load('sgd_model_cpu.pkl')
                self.ensemble_weights = joblib.load('ensemble_model_cpu.pkl')

                self.models_loaded = True
                print("✅ Models loaded (XGB + SGD + Ensemble)")
            else:
                print("⚠️ No trained models found, fallback will be used")
        except Exception as e:
            print(f"❌ Model loading failed: {e}")

    # ===============================
    # FEATURE ENGINEERING
    # ===============================
    def build_features(self, match, db):
        """Construct feature vector for ML models"""

        # Teams
        home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
        away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()

        # Safe defaults
        home_elo = getattr(match, 'home_elo', 1500)
        away_elo = getattr(match, 'away_elo', 1500)

        home_form = getattr(match, 'home_form_points', 5)
        away_form = getattr(match, 'away_form_points', 5)

        home_goals = getattr(match, 'home_goals_avg', 1.2)
        away_goals = getattr(match, 'away_goals_avg', 1.2)

        h2h_home_win_rate = getattr(match, 'h2h_home_win_rate', 0.4)

        # Feature vector
        features = np.array([
            home_elo,
            away_elo,
            home_form,
            away_form,
            home_goals,
            away_goals,
            h2h_home_win_rate
        ]).reshape(1, -1)

        return features, home_team, away_team

    # ===============================
    # ENSEMBLE PREDICTION
    # ===============================
    def ensemble_predict(self, scaled_features):
        """Combine XGB + SGD predictions"""

        # XGBoost
        dmatrix = xgb.DMatrix(scaled_features)
        xgb_pred = self.xgb_model.predict(dmatrix)[0]

        # SGD (probabilities)
        sgd_pred = self.sgd_model.predict_proba(scaled_features)[0]

        # Weighted ensemble
        w_xgb, w_sgd = self.ensemble_weights

        final_probs = (w_xgb * xgb_pred) + (w_sgd * sgd_pred)

        # Normalize
        final_probs = final_probs / np.sum(final_probs)

        return final_probs

    # ===============================
    # FALLBACK MODEL (ELO)
    # ===============================
    def fallback_prediction(self, home_elo, away_elo):
        elo_diff = (home_elo - away_elo) / 400
        home_prob = 1 / (1 + 10 ** (-elo_diff))

        prob_home = home_prob + 0.08
        prob_away = (1 - home_prob) * 0.92
        prob_draw = 1 - (prob_home + prob_away)

        probs = np.array([prob_home, prob_draw, prob_away])
        return probs / np.sum(probs)

    # ===============================
    # BETTING DECISION ENGINE
    # ===============================
    def betting_decision(self, probs, match):
        home, draw, away = probs

        max_prob = max(probs)
        prediction = ["HOME_WIN", "DRAW", "AWAY_WIN"][np.argmax(probs)]

        # Strategy logic (your system)
        if max_prob < 0.55:
            return "NO_BET", "Low confidence"

        # Goal-based fallback (if teams score a lot)
        if getattr(match, 'home_goals_avg', 1) > 1.2 and getattr(match, 'away_goals_avg', 1) > 1.0:
            return "OVER_1.5", "Both teams attacking"

        return prediction, "Strong probability edge"

    # ===============================
    # MAIN PREDICTION FUNCTION
    # ===============================
    def predict_match(self, match_id: int):
        with get_db() as db:

            match = db.query(Match).filter(Match.match_id == match_id).first()
            if not match:
                return {"error": "Match not found"}

            features, home_team, away_team = self.build_features(match, db)

            # Prediction
            if self.models_loaded:
                scaled = self.scaler.transform(features)
                probs = self.ensemble_predict(scaled)
                model_version = "ensemble-v1"
            else:
                probs = self.fallback_prediction(
                    getattr(match, 'home_elo', 1500),
                    getattr(match, 'away_elo', 1500)
                )
                model_version = "fallback-v2"

            prob_home, prob_draw, prob_away = probs
            confidence = max(probs) * 100

            prediction = ["HOME_WIN", "DRAW", "AWAY_WIN"][np.argmax(probs)]

            # Betting logic
            bet, reason = self.betting_decision(probs, match)

            # Save prediction
            try:
                db.add(ModelPrediction(
                    match_id=match_id,
                    model_version=model_version,
                    pred_home_win_prob=prob_home,
                    pred_draw_prob=prob_draw,
                    pred_away_win_prob=prob_away,
                    confidence_score=confidence,
                    prediction_timestamp=datetime.now()
                ))
                db.commit()
            except Exception as e:
                db.rollback()
                print(f"⚠️ DB Save failed: {e}")

            return {
                "match": {
                    "home": home_team.name if home_team else "Unknown",
                    "away": away_team.name if away_team else "Unknown"
                },
                "prediction": prediction,
                "confidence": round(confidence, 2),
                "probabilities": {
                    "home": float(prob_home),
                    "draw": float(prob_draw),
                    "away": float(prob_away)
                },
                "betting": {
                    "decision": bet,
                    "reason": reason
                },
                "model_used": model_version,
                "timestamp": datetime.now().isoformat()
            }


# ===============================
# CONTINUOUS LEARNING (BASE)
# ===============================
class ContinuousLearningService:

    def retrain_if_needed(self):
        print("📚 Checking for new completed matches...")

        # TODO:
        # 1. Fetch matches with results but not trained
        # 2. Extract features + labels
        # 3. Retrain model
        # 4. Save updated models

        pass