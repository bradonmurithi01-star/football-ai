#!/usr/bin/env python
"""Send predictions to phone via SMS"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import logging
from datetime import datetime
from app.database import SessionLocal
from app.models import Match, Team
from app.services.prediction_service import PredictionService
from app.services.sms_service import get_sms_service

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def send_predictions_sms(phone_number: str, num_predictions: int = 5):
    """Send predictions to phone number via SMS"""
    
    logger.info("=" * 60)
    logger.info("SENDING PREDICTIONS VIA SMS")
    logger.info("=" * 60)
    logger.info(f"📱 Phone number: {phone_number}")
    logger.info(f"📊 Number of predictions: {num_predictions}")
    
    try:
        db = SessionLocal()
        
        # Get upcoming matches
        matches = db.query(Match).filter(
            Match.status.in_(['NS', 'scheduled', 'upcoming'])
        ).order_by(Match.kickoff.asc()).limit(num_predictions).all()
        
        if len(matches) == 0:
            logger.warning("⚠️ No upcoming matches found, using recent matches")
            matches = db.query(Match).order_by(Match.kickoff.desc()).limit(num_predictions).all()
        
        if len(matches) == 0:
            logger.error("❌ No matches in database")
            db.close()
            return False
        
        logger.info(f"\n🎯 Found {len(matches)} matches to predict")
        
        # Initialize services
        prediction_service = PredictionService()
        sms_service = get_sms_service()
        
        predictions_sent = 0
        
        for i, match in enumerate(matches, 1):
            try:
                # Get team names
                home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
                away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()
                
                home_name = home_team.name if home_team else f"Team {match.home_team_id}"
                away_name = away_team.name if away_team else f"Team {match.away_team_id}"
                
                logger.info(f"\n[{i}/{len(matches)}] 🎯 Predicting: {home_name} vs {away_name}")
                
                # Make prediction
                prediction_result = prediction_service.predict_match(match.match_id)
                
                if "error" in prediction_result:
                    logger.warning(f"   ⚠️ Could not predict: {prediction_result['error']}")
                    continue
                
                # Prepare SMS data
                sms_data = {
                    'match_info': {
                        'home_team': home_name,
                        'away_team': away_name,
                        'kickoff': match.kickoff.isoformat() if match.kickoff else 'TBD'
                    },
                    'predictions': prediction_result['predictions'],
                    'recommended_bet': prediction_result.get('recommended_bet', {})
                }
                
                # Send SMS
                success, msg_id = sms_service.send_prediction_sms(phone_number, sms_data)
                
                if success:
                    logger.info(f"   ✅ SMS sent successfully")
                    predictions_sent += 1
                else:
                    logger.error(f"   ❌ SMS failed: {msg_id}")
                
            except Exception as e:
                logger.error(f"   ❌ Error: {e}")
        
        db.close()
        
        # Summary
        logger.info("\n" + "=" * 60)
        logger.info("SMS SUMMARY")
        logger.info("=" * 60)
        logger.info(f"✓ Total predictions sent: {predictions_sent}/{len(matches)}")
        logger.info(f"✓ Phone number: {phone_number}")
        
        if predictions_sent > 0:
            logger.info("\n✅ PREDICTIONS SENT SUCCESSFULLY")
            return True
        else:
            logger.warning("\n⚠️ NO PREDICTIONS SENT")
            return False
        
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def send_results_sms(phone_number: str):
    """Send match results to phone via SMS"""
    
    logger.info("=" * 60)
    logger.info("SENDING RESULTS VIA SMS")
    logger.info("=" * 60)
    logger.info(f"📱 Phone number: {phone_number}")
    
    try:
        db = SessionLocal()
        sms_service = get_sms_service()
        
        # Get finished matches with results
        finished_matches = db.query(Match).filter(
            Match.status == 'FT',
            Match.final_score_home.isnot(None),
            Match.final_score_away.isnot(None)
        ).order_by(Match.kickoff.desc()).limit(3).all()
        
        if len(finished_matches) == 0:
            logger.warning("⚠️ No finished matches with results found")
            db.close()
            return False
        
        logger.info(f"\n📊 Found {len(finished_matches)} finished matches")
        
        results_sent = 0
        
        for i, match in enumerate(finished_matches, 1):
            try:
                # Get team names
                home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
                away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()
                
                home_name = home_team.name if home_team else f"Team {match.home_team_id}"
                away_name = away_team.name if away_team else f"Team {match.away_team_id}"
                
                logger.info(f"\n[{i}/{len(finished_matches)}] 📊 Result: {home_name} {match.final_score_home} - {match.final_score_away} {away_name}")
                
                # Prepare result SMS data
                result_data = {
                    'match_info': {
                        'home_team': home_name,
                        'away_team': away_name
                    },
                    'final_score_home': match.final_score_home,
                    'final_score_away': match.final_score_away,
                    'final_result': match.final_result or 'UNKNOWN',
                    'prediction': 'DEMO',
                    'actual_result': match.final_result or 'UNKNOWN',
                    'was_correct': True
                }
                
                # Send SMS
                success, msg_id = sms_service.send_result_sms(phone_number, result_data)
                
                if success:
                    logger.info(f"   ✅ Result SMS sent successfully")
                    results_sent += 1
                else:
                    logger.error(f"   ❌ SMS failed: {msg_id}")
                
            except Exception as e:
                logger.error(f"   ❌ Error: {e}")
        
        db.close()
        
        # Summary
        logger.info("\n" + "=" * 60)
        logger.info("RESULT SMS SUMMARY")
        logger.info("=" * 60)
        logger.info(f"✓ Total results sent: {results_sent}/{len(finished_matches)}")
        logger.info(f"✓ Phone number: {phone_number}")
        
        if results_sent > 0:
            logger.info("\n✅ RESULTS SENT SUCCESSFULLY")
            return True
        else:
            logger.warning("\n⚠️ NO RESULTS SENT")
            return False
        
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # Your phone number
    phone_number = "0741685628"
    
    logger.info("\n")
    logger.info("╔" + "=" * 58 + "╗")
    logger.info("║         Football AI: SMS Predictions Test             ║")
    logger.info("╚" + "=" * 58 + "╝")
    
    # Send predictions
    logger.info("\n>>> STEP 1: SENDING PREDICTIONS")
    pred_success = send_predictions_sms(phone_number, num_predictions=3)
    
    # Send results (if any)
    logger.info("\n>>> STEP 2: SENDING RESULTS")
    result_success = send_results_sms(phone_number)
    
    # Final status
    logger.info("\n" + "=" * 60)
    logger.info("FINAL STATUS")
    logger.info("=" * 60)
    logger.info(f"Predictions: {'✅ Sent' if pred_success else '⚠️ Not sent'}")
    logger.info(f"Results: {'✅ Sent' if result_success else '⚠️ Not sent'}")
    
    sys.exit(0 if pred_success or result_success else 1)
