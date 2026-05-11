"""Expert Prediction API using advanced logic"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.models import Match, Team, LiveSnapshot
from app.ai.advanced_predictor import predictor
from app.services.sms_service import get_sms_service
from app.services.prediction_service import PredictionService

router = APIRouter(prefix="/api/expert-predictions", tags=["expert-predictions"])

class SMSRequest(BaseModel):
    """SMS prediction request"""
    phone_number: str
    match_id: int | None = None
    num_predictions: int = 3
    include_results: bool = True

@router.get("/upcoming")
def get_upcoming_predictions(limit: int = 20, db: Session = Depends(get_db)):
    """Get expert predictions for upcoming matches"""
    
    upcoming_matches = db.query(Match).filter(
        Match.kickoff > datetime.now(),
        Match.status == 'scheduled'
    ).order_by(Match.kickoff).limit(limit).all()
    
    predictions = []
    for match in upcoming_matches:
        home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
        away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()
        
        pred = predictor.make_prediction(match, db)
        
        predictions.append({
            'match_id': match.match_id,
            'home_team': home_team.name if home_team else str(match.home_team_id),
            'away_team': away_team.name if away_team else str(match.away_team_id),
            'kickoff': match.kickoff.isoformat(),
            'prediction': pred['prediction']['1X2'],
            'over_1_5': pred['prediction']['over_1_5'],
            'btts': pred['prediction']['btts'],
            'confidence': f"{pred['confidence'] * 100:.1f}%",
            'reasons': pred['reasons'][:3],
            'analysis': pred['analysis']
        })
    
    return predictions

@router.get("/match/{match_id}")
def get_match_expert_prediction(match_id: int, db: Session = Depends(get_db)):
    """Get expert prediction for a specific match"""
    
    match = db.query(Match).filter(Match.match_id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    
    home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
    away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()
    
    pred = predictor.make_prediction(match, db)
    
    return {
        'match_id': match.match_id,
        'home_team': home_team.name if home_team else str(match.home_team_id),
        'away_team': away_team.name if away_team else str(match.away_team_id),
        'kickoff': match.kickoff.isoformat(),
        'prediction': pred['prediction']['1X2'],
        'over_1_5': pred['prediction']['over_1_5'],
        'btts': pred['prediction']['btts'],
        'confidence': f"{pred['confidence'] * 100:.1f}%",
        'reasons': pred['reasons'],
        'analysis': pred['analysis']
    }

@router.get("/live/{match_id}")
def get_live_prediction(match_id: int, db: Session = Depends(get_db)):
    """Get live prediction for ongoing match"""
    
    match = db.query(Match).filter(Match.match_id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    
    if match.status != 'live':
        raise HTTPException(status_code=400, detail="Match is not live")
    
    home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
    away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()
    
    latest_snapshot = db.query(LiveSnapshot).filter(
        LiveSnapshot.match_id == match_id
    ).order_by(LiveSnapshot.snapshot_time.desc()).first()
    
    pred = predictor.make_prediction(match, db)
    
    if latest_snapshot:
        current_home = latest_snapshot.current_score_home
        current_away = latest_snapshot.current_score_away
        minute = latest_snapshot.current_minute
        
        if current_home > current_away:
            if pred['prediction']['1X2'] == '1':
                pred['confidence'] = min(pred['confidence'] * 1.2, 0.95)
                pred['reasons'].insert(0, f"Leading {current_home}-{current_away} at {minute}'")
            else:
                pred['confidence'] *= 0.7
                pred['reasons'].insert(0, f"Trailing {current_home}-{current_away} at {minute}'")
        elif current_away > current_home:
            if pred['prediction']['1X2'] == '2':
                pred['confidence'] = min(pred['confidence'] * 1.2, 0.95)
                pred['reasons'].insert(0, f"Leading {current_away}-{current_home} at {minute}'")
            else:
                pred['confidence'] *= 0.7
                pred['reasons'].insert(0, f"Trailing {current_away}-{current_home} at {minute}'")
        
        total_goals = current_home + current_away
        if total_goals >= 2:
            pred['prediction']['over_1_5'] = 'YES_ALREADY'
        elif total_goals == 1 and minute > 60:
            pred['prediction']['over_1_5'] = 'LIKELY'
    
    return {
        'match_id': match.match_id,
        'home_team': home_team.name if home_team else str(match.home_team_id),
        'away_team': away_team.name if away_team else str(match.away_team_id),
        'current_score': f"{match.home_score or 0}-{match.away_score or 0}",
        'minute': latest_snapshot.current_minute if latest_snapshot else 0,
        'prediction': pred['prediction']['1X2'],
        'over_1_5': pred['prediction']['over_1_5'],
        'btts': pred['prediction']['btts'],
        'confidence': f"{pred['confidence'] * 100:.1f}%",
        'reasons': pred['reasons']
    }

@router.post("/send-sms")
def send_predictions_via_sms(request: SMSRequest, db: Session = Depends(get_db)):
    """Send predictions via SMS to phone number"""
    
    sms_service = get_sms_service()
    prediction_service = PredictionService()
    
    try:
        if request.match_id:
            # Send prediction for specific match
            match = db.query(Match).filter(Match.match_id == request.match_id).first()
            if not match:
                raise HTTPException(status_code=404, detail="Match not found")
            
            matches = [match]
        else:
            # Send predictions for upcoming matches
            matches = db.query(Match).filter(
                Match.kickoff > datetime.now(),
                Match.status.in_(['scheduled', 'NS', 'upcoming'])
            ).order_by(Match.kickoff).limit(request.num_predictions).all()
            
            if not matches:
                matches = db.query(Match).order_by(Match.kickoff.desc()).limit(request.num_predictions).all()
        
        predictions_sent = 0
        
        for match in matches:
            try:
                home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
                away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()
                
                home_name = home_team.name if home_team else f"Team {match.home_team_id}"
                away_name = away_team.name if away_team else f"Team {match.away_team_id}"
                
                # Make prediction
                prediction = prediction_service.predict_match(match.match_id)
                
                if "error" not in prediction:
                    # Prepare SMS data
                    sms_data = {
                        'match_info': {
                            'home_team': home_name,
                            'away_team': away_name,
                            'kickoff': match.kickoff.isoformat() if match.kickoff else 'TBD'
                        },
                        'predictions': prediction['predictions'],
                        'recommended_bet': prediction.get('recommended_bet', {})
                    }
                    
                    # Send SMS
                    success, msg_id = sms_service.send_prediction_sms(request.phone_number, sms_data)
                    
                    if success:
                        predictions_sent += 1
            except Exception as e:
                continue
        
        return {
            'status': 'success',
            'phone_number': request.phone_number,
            'predictions_sent': predictions_sent,
            'message': f"Sent {predictions_sent} predictions to {request.phone_number}"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending SMS: {str(e)}")

@router.post("/send-results-sms")
def send_results_via_sms(phone_number: str, db: Session = Depends(get_db)):
    """Send match results via SMS"""
    
    sms_service = get_sms_service()
    
    try:
        # Get finished matches
        finished_matches = db.query(Match).filter(
            Match.status == 'FT',
            Match.final_score_home.isnot(None),
            Match.final_score_away.isnot(None)
        ).order_by(Match.kickoff.desc()).limit(3).all()
        
        if not finished_matches:
            raise HTTPException(status_code=404, detail="No finished matches found")
        
        results_sent = 0
        
        for match in finished_matches:
            try:
                home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
                away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()
                
                home_name = home_team.name if home_team else f"Team {match.home_team_id}"
                away_name = away_team.name if away_team else f"Team {match.away_team_id}"
                
                # Prepare result SMS data
                result_data = {
                    'match_info': {
                        'home_team': home_name,
                        'away_team': away_name
                    },
                    'final_score_home': match.final_score_home,
                    'final_score_away': match.final_score_away,
                    'final_result': match.final_result or 'UNKNOWN',
                    'prediction': 'N/A',
                    'actual_result': match.final_result or 'UNKNOWN',
                    'was_correct': True
                }
                
                # Send SMS
                success, msg_id = sms_service.send_result_sms(phone_number, result_data)
                
                if success:
                    results_sent += 1
            except Exception as e:
                continue
        
        return {
            'status': 'success',
            'phone_number': phone_number,
            'results_sent': results_sent,
            'message': f"Sent {results_sent} results to {phone_number}"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending SMS: {str(e)}")