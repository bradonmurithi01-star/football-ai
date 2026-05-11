"""API endpoints for matches with complete data"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models import Match, LiveSnapshot, ModelPrediction, Team
import numpy as np

# Try to import prediction service, but don't fail if not available
try:
    from app.services.prediction_service import PredictionService, ContinuousLearningService
    PREDICTION_SERVICE_AVAILABLE = True
except ImportError:
    PREDICTION_SERVICE_AVAILABLE = False
    print("⚠️ Prediction service not available")

router = APIRouter(prefix="/api/matches", tags=["matches"])

def get_prediction_service():
    if PREDICTION_SERVICE_AVAILABLE:
        return PredictionService()
    return None

@router.get("/upcoming")
def get_upcoming_matches(
    league_id: Optional[int] = None,
    include_predictions: bool = True,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get upcoming matches with pre-match predictions"""
    query = db.query(Match).filter(
        Match.kickoff > datetime.now(),
        Match.status == 'scheduled'
    )
    
    if league_id:
        query = query.filter(Match.league_id == league_id)
    
    matches = query.order_by(Match.kickoff).limit(limit).all()
    
    result = []
    for match in matches:
        # Get team names
        home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
        away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()
        
        match_data = {
            "match_id": match.match_id,
            "home_team": home_team.name if home_team else f"Team {match.home_team_id}",
            "home_team_id": match.home_team_id,
            "away_team": away_team.name if away_team else f"Team {match.away_team_id}",
            "away_team_id": match.away_team_id,
            "kickoff": match.kickoff.isoformat(),
            "venue": match.venue_name,
            "status": match.status,
            "home_odds": match.home_odds,
            "draw_odds": match.draw_odds,
            "away_odds": match.away_odds
        }
        
        # Get latest prediction from database
        if include_predictions:
            prediction = db.query(ModelPrediction).filter(
                ModelPrediction.match_id == match.match_id,
                ModelPrediction.snapshot_id.is_(None)
            ).order_by(ModelPrediction.prediction_timestamp.desc()).first()
            
            if prediction:
                match_data["prediction"] = {
                    "home_win": prediction.pred_home_win_prob,
                    "draw": prediction.pred_draw_prob,
                    "away_win": prediction.pred_away_win_prob,
                    "timestamp": prediction.prediction_timestamp.isoformat()
                }
                
                # Add simple recommendation
                probs = [prediction.pred_home_win_prob, prediction.pred_draw_prob, prediction.pred_away_win_prob]
                max_prob = max(probs)
                if max_prob > 0.55:
                    outcomes = ["HOME_WIN", "DRAW", "AWAY_WIN"]
                    match_data["recommendation"] = {
                        "outcome": outcomes[probs.index(max_prob)],
                        "confidence": max_prob * 100,
                        "action": "BET"
                    }
        
        result.append(match_data)
    
    return {
        "total": len(result),
        "matches": result,
        "timestamp": datetime.now().isoformat()
    }

@router.get("/live")
def get_live_matches(db: Session = Depends(get_db)):
    """Get live matches with current statistics"""
    matches = db.query(Match).filter(Match.status == 'live').all()
    
    result = []
    for match in matches:
        # Get team names
        home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
        away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()
        
        # Get latest snapshot
        snapshot = db.query(LiveSnapshot).filter(
            LiveSnapshot.match_id == match.match_id
        ).order_by(LiveSnapshot.snapshot_time.desc()).first()
        
        match_data = {
            "match_id": match.match_id,
            "home_team": home_team.name if home_team else f"Team {match.home_team_id}",
            "away_team": away_team.name if away_team else f"Team {match.away_team_id}",
            "score": f"{snapshot.home_score if snapshot else match.final_score_home or 0}-{snapshot.away_score if snapshot else match.final_score_away or 0}",
            "minute": snapshot.current_minute if snapshot else 0,
            "status": "live"
        }
        
        if snapshot:
            match_data["statistics"] = {
                "possession": {
                    "home": snapshot.possession_home,
                    "away": snapshot.possession_away
                },
                "shots": {
                    "home": snapshot.shots_home,
                    "away": snapshot.shots_away
                }
            }
        
        # Get live prediction
        prediction = db.query(ModelPrediction).filter(
            ModelPrediction.match_id == match.match_id,
            ModelPrediction.snapshot_id == snapshot.snapshot_id if snapshot else None
        ).first()
        
        if prediction:
            match_data["live_prediction"] = {
                "home_win": prediction.pred_home_win_prob,
                "draw": prediction.pred_draw_prob,
                "away_win": prediction.pred_away_win_prob
            }
        
        result.append(match_data)
    
    return {
        "total_live_matches": len(result),
        "matches": result,
        "timestamp": datetime.now().isoformat()
    }

@router.get("/finished")
def get_finished_matches(
    league_id: Optional[int] = None,
    days_back: int = 7,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get finished matches with results"""
    cutoff_date = datetime.now() - timedelta(days=days_back)
    
    query = db.query(Match).filter(
        Match.status == 'finished',
        Match.kickoff > cutoff_date
    )
    
    if league_id:
        query = query.filter(Match.league_id == league_id)
    
    matches = query.order_by(Match.kickoff.desc()).limit(limit).all()
    
    result = []
    for match in matches:
        home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
        away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()
        
        result.append({
            "match_id": match.match_id,
            "home_team": home_team.name if home_team else f"Team {match.home_team_id}",
            "away_team": away_team.name if away_team else f"Team {match.away_team_id}",
            "kickoff": match.kickoff.isoformat(),
            "result": {
                "home_score": match.final_score_home,
                "away_score": match.final_score_away
            }
        })
    
    return {
        "total": len(result),
        "matches": result,
        "timestamp": datetime.now().isoformat()
    }

@router.get("/predictions/accuracy")
def get_prediction_accuracy(
    days_back: int = 30,
    db: Session = Depends(get_db)
):
    """Get accuracy statistics for predictions"""
    cutoff_date = datetime.now() - timedelta(days=days_back)
    
    # Get finished matches with predictions
    matches = db.query(Match).filter(
        Match.status == 'finished',
        Match.kickoff > cutoff_date,
        Match.final_score_home.isnot(None)
    ).all()
    
    correct = 0
    total = 0
    
    for match in matches:
        prediction = db.query(ModelPrediction).filter(
            ModelPrediction.match_id == match.match_id
        ).order_by(ModelPrediction.prediction_timestamp.desc()).first()
        
        if prediction:
            total += 1
            
            # Determine actual result
            if match.final_score_home > match.final_score_away:
                actual = "HOME_WIN"
            elif match.final_score_home == match.final_score_away:
                actual = "DRAW"
            else:
                actual = "AWAY_WIN"
            
            # Determine predicted result
            probs = [prediction.pred_home_win_prob, prediction.pred_draw_prob, prediction.pred_away_win_prob]
            pred_idx = np.argmax(probs)
            predicted = ["HOME_WIN", "DRAW", "AWAY_WIN"][pred_idx]
            
            if actual == predicted:
                correct += 1
    
    accuracy = (correct / total * 100) if total > 0 else 0
    
    return {
        "period_days": days_back,
        "total_matches": total,
        "correct_predictions": correct,
        "accuracy_rate": round(accuracy, 2),
        "timestamp": datetime.now().isoformat()
    }


# New predictions endpoint for frontend compatibility
@router.get("/predictions")
def get_predictions(limit: int = 20, db: Session = Depends(get_db)):
    """Get today's predictions (frontend endpoint)"""
    return get_upcoming_matches(limit=limit, db=db)


@router.get("/predictions/{match_id}")
def get_prediction_for_match(match_id: int, db: Session = Depends(get_db)):
    """Get prediction for a specific match"""
    match = db.query(Match).filter(Match.match_id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    
    home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
    away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()
    
    # Try to use prediction service
    prediction_service = get_prediction_service()
    if prediction_service:
        return prediction_service.predict_match(match_id)
    
    # Fallback: get from database
    prediction = db.query(ModelPrediction).filter(
        ModelPrediction.match_id == match_id
    ).order_by(ModelPrediction.prediction_timestamp.desc()).first()
    
    if not prediction:
        # Generate a simple prediction
        home_elo = getattr(match, 'home_elo', 1500.0)
        away_elo = getattr(match, 'away_elo', 1500.0)
        
        elo_diff = (home_elo - away_elo) / 400
        home_strength = 1 / (1 + 10 ** (-elo_diff))
        away_strength = 1 - home_strength
        
        prob_home = (home_strength + 0.1) 
        prob_away = away_strength * 0.9
        prob_draw = 1 - (prob_home + prob_away)
        
        total = prob_home + prob_draw + prob_away
        prob_home = prob_home / total if total > 0 else 0.33
        prob_draw = prob_draw / total if total > 0 else 0.34
        prob_away = prob_away / total if total > 0 else 0.33
        
        return {
            "match_id": match_id,
            "home_team": home_team.name if home_team else f"Team {match.home_team_id}",
            "away_team": away_team.name if away_team else f"Team {match.away_team_id}",
            "predictions": {
                "ensemble": {
                    "prediction": "HOME_WIN" if prob_home > max(prob_draw, prob_away) else ("AWAY_WIN" if prob_away > prob_draw else "DRAW"),
                    "confidence": max(prob_home, prob_draw, prob_away) * 100,
                    "probabilities": {
                        "home": float(prob_home),
                        "draw": float(prob_draw),
                        "away": float(prob_away)
                    }
                }
            },
            "recommended_bet": {
                "outcome": "NO_BET",
                "confidence": max(prob_home, prob_draw, prob_away) * 100,
                "action": "BET" if max(prob_home, prob_draw, prob_away) > 0.55 else "AVOID",
                "reason": f"Based on ELO ratings"
            },
            "timestamp": datetime.now().isoformat()
        }
    
    return {
        "match_id": match_id,
        "home_team": home_team.name if home_team else f"Team {match.home_team_id}",
        "away_team": away_team.name if away_team else f"Team {match.away_team_id}",
        "predictions": {
            "ensemble": {
                "prediction": ["HOME_WIN", "DRAW", "AWAY_WIN"][[prediction.pred_home_win_prob, prediction.pred_draw_prob, prediction.pred_away_win_prob].index(max(prediction.pred_home_win_prob, prediction.pred_draw_prob, prediction.pred_away_win_prob))],
                "confidence": max(prediction.pred_home_win_prob, prediction.pred_draw_prob, prediction.pred_away_win_prob) * 100,
                "probabilities": {
                    "home": float(prediction.pred_home_win_prob),
                    "draw": float(prediction.pred_draw_prob),
                    "away": float(prediction.pred_away_win_prob)
                }
            }
        },
        "recommended_bet": {
            "outcome": "BET" if max(prediction.pred_home_win_prob, prediction.pred_draw_prob, prediction.pred_away_win_prob) > 0.55 else "NO_BET",
            "confidence": max(prediction.pred_home_win_prob, prediction.pred_draw_prob, prediction.pred_away_win_prob) * 100,
            "action": "BET" if max(prediction.pred_home_win_prob, prediction.pred_draw_prob, prediction.pred_away_win_prob) > 0.55 else "AVOID",
            "reason": f"Model confidence: {prediction.confidence_score:.1f}%"
        },
        "timestamp": prediction.prediction_timestamp.isoformat()
    }
