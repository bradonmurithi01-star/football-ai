"""Live match data collection – grouped monitoring every 5 minutes, no per‑second polling."""

import json
import logging
from datetime import datetime
from celery import shared_task
from app.database import SessionLocal
from app.models import Match
from app.services.mcp_client import MCPClient

logger = logging.getLogger(__name__)

# In‑memory set to avoid duplicate result fetches (use Redis in production)
_finished_processed = set()

@shared_task(bind=True, max_retries=3, default_retry_delay=2)
def fetch_match_result(self, match_id: int):
    """Fetch final result for a finished match using get_statistics endpoint."""
    db = SessionLocal()
    try:
        apifootball = MCPClient('apifootball')
        result = apifootball.call_tool('get_statistics', {'fixture_id': match_id})
        data = json.loads(result[0]) if result else {}
        if not data or 'goals_home' not in data:
            logger.warning(f"No result data for match {match_id}")
            return

        match = db.query(Match).filter(Match.match_id == match_id).first()
        if not match:
            logger.error(f"Match {match_id} not found in database")
            return

        match.final_score_home = data.get('goals_home')
        match.final_score_away = data.get('goals_away')
        match.status = 'FT'
        if match.final_score_home is not None and match.final_score_away is not None:
            match.btts = (match.final_score_home > 0 and match.final_score_away > 0)
            match.over_2_5 = (match.final_score_home + match.final_score_away > 2.5)

        db.commit()
        logger.info(f"Stored result for match {match_id}: {match.final_score_home}-{match.final_score_away}")

    except Exception as e:
        logger.exception(f"Error fetching result for match {match_id}")
        db.rollback()
        raise self.retry(exc=e, countdown=5)
    finally:
        db.close()


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def monitor_live_matches_grouped(self):
    """Fetch ALL live matches in one call every 5 min, update DB, trigger result fetch when finished."""
    db = SessionLocal()
    try:
        apifootball = MCPClient('apifootball')
        result = apifootball.call_tool('get_live_matches', {})
        live_data = json.loads(result[0]) if result else {}
        live_matches = live_data.get('matches', [])

        logger.info(f"Monitoring {len(live_matches)} live matches")

        for live_match in live_matches:
            match_id = live_match.get('fixture_id')
            status = live_match.get('status', '')   # '1H', 'HT', 'FT', etc.
            is_finished = (status == 'FT')

            db_match = db.query(Match).filter(Match.match_id == match_id).first()
            if db_match:
                if db_match.status != 'live' and not is_finished:
                    db_match.status = 'live'
                    db_match.home_score = live_match.get('home_score', 0)
                    db_match.away_score = live_match.get('away_score', 0)
                    db.commit()
                    logger.info(f"Match {match_id} is now LIVE")
                elif is_finished and db_match.status != 'FT':
                    db_match.status = 'FT'
                    db.commit()
                    logger.info(f"Match {match_id} finished")

            if is_finished and match_id not in _finished_processed:
                logger.info(f"Match {match_id} finished – fetching result")
                fetch_match_result.delay(match_id)
                _finished_processed.add(match_id)

        return len(live_matches)

    except Exception as e:
        logger.exception("Error in grouped live monitor")
        raise self.retry(exc=e, countdown=10)
    finally:
        db.close()