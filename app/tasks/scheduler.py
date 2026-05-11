"""Scheduled tasks for data collection - adapted for new grouped live monitor."""

from celery import shared_task
from datetime import datetime, timedelta
from app.database import SessionLocal
from app.models import Match
from app.tasks.data_collection import fetch_upcoming_matches, fetch_match_details
import logging

logger = logging.getLogger(__name__)


@shared_task
def schedule_pre_match_collection():
    """
    Schedule pre‑match data collection for upcoming matches.
    This task is optional; the new beat schedule already runs
    `fetch_upcoming_and_predict` every 15 minutes. Keep this only if
    you need additional league‑specific fetching.
    """
    logger.info("Running scheduled pre‑match data collection")

    try:
        # Fetch upcoming matches for major leagues (adjust league IDs as needed)
        leagues = [39, 40, 41, 42, 43]  # Premier League, La Liga, etc.

        for league_id in leagues:
            fetch_upcoming_matches.delay(league_id, days_ahead=7)

    except Exception as e:
        logger.exception(f"Error in schedule_pre_match_collection: {e}")


@shared_task
def schedule_match_details_collection():
    """
    Collect detailed data for matches that need it (e.g., missing pre_match data).
    This can be kept if you still need to populate additional fields not covered by
    the new pre‑match task.
    """
    logger.info("Running scheduled match details collection")

    db = SessionLocal()
    try:
        # Get matches that don't have pre_match data yet (adjust condition as needed)
        matches_without_data = db.query(Match).filter(
            ~Match.match_data.any(data_type='pre_match')
        ).limit(10).all()

        for match in matches_without_data:
            fetch_match_details.delay(match.match_id)

        logger.info(f"Scheduled details collection for {len(matches_without_data)} matches")

    except Exception as e:
        logger.exception(f"Error in schedule_match_details_collection: {e}")
    finally:
        db.close()


# ============================================================================
# REMOVED tasks (no longer needed):
# - schedule_live_collection:   replaced by monitor_live_matches_grouped (every 5 min)
# - update_live_fixtures:       redundant, status updates happen in the grouped monitor
# ============================================================================