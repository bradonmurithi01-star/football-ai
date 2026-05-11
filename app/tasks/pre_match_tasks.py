from app.core.celery import celery_app
from app.services.mcp_client import MCPClient
from app.services.prediction_service import PredictionService
from app.database import SessionLocal
from app.models import Match
import logging
import json
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

@celery_app.task(queue='pre_match')
def fetch_upcoming_and_predict(days_ahead: int = 3):
    db = SessionLocal()
    try:
        apifootball = MCPClient('apifootball')
        today = datetime.now().date()
        prediction_service = PredictionService()
        processed = 0
        skipped = 0

        # Fetch day by day to avoid timeout
        for i in range(days_ahead + 1):
            fetch_date = today + timedelta(days=i)
            date_str = fetch_date.isoformat()
            logger.info(f"Fetching fixtures for {date_str}")

            result = apifootball.call_tool('get_fixtures', {
                'date': date_str  # use exact date parameter
            })
            data = json.loads(result[0]) if result else {}
            fixtures = data.get('fixtures', [])
            logger.info(f"  Got {len(fixtures)} fixtures")

            for fixture in fixtures:
                # Only process upcoming (NS, TBD, etc.) – but if date is today/tomorrow, they might be NS
                status = fixture.get('status')
                if status not in ('NS', 'TBD', 'SCHEDULED'):
                    continue

                match_id = fixture['fixture_id']
                league_id = fixture.get('league', {}).get('id')
                season = fixture.get('league', {}).get('season')
                if not league_id or not season:
                    logger.warning(f"Match {match_id} missing league_id or season, skipping")
                    skipped += 1
                    continue

                existing = db.query(Match).filter_by(match_id=match_id).first()
                if not existing:
                    match = Match(
                        match_id=match_id,
                        kickoff=fixture['date'],
                        league_id=league_id,
                        season=season,
                        home_team_id=fixture['home_team']['id'],
                        away_team_id=fixture['away_team']['id'],
                        status=status
                    )
                    db.add(match)
                    db.commit()
                    logger.debug(f"Added match {match_id}")

                # Run prediction
                try:
                    pred_result = prediction_service.predict_match(match_id)
                    if "error" in pred_result:
                        logger.warning(f"Prediction failed for {match_id}: {pred_result['error']}")
                    else:
                        logger.info(f"Prediction for {match_id}: {pred_result['prediction']} ({pred_result['confidence']}%)")
                    processed += 1
                except Exception as e:
                    logger.exception(f"Error predicting match {match_id}")
                    skipped += 1

        logger.info(f"Processed {processed} matches, skipped {skipped}")
        return processed

    except Exception as e:
        logger.exception("Pre‑match task failed")
        db.rollback()
        raise
    finally:
        db.close()