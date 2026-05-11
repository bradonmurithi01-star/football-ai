"""Pre-match data collection tasks"""

import json
import logging
from datetime import datetime, timedelta
from celery import shared_task
from app.database import SessionLocal
from app.models import Match, MatchData, ModelPrediction
from app.services.mcp_client import MCPClient
import numpy as np

logger = logging.getLogger(__name__)

@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def fetch_upcoming_matches(self, league_id: int = 39, days_ahead: int = 7):
    """Fetch upcoming matches for a league"""
    db = SessionLocal()
    try:
        logger.info(f"Fetching upcoming matches for league {league_id}")
        
        apifootball = MCPClient('apifootball')
        
        from_date = datetime.now().date()
        to_date = from_date + timedelta(days=days_ahead)
        
        # Fetch fixtures
        result = apifootball.call_tool('get_fixtures', {
            'league_id': league_id,
            'season': '2025',
            'date_from': from_date.isoformat(),
            'date_to': to_date.isoformat()
        })
        
        if not result:
            logger.warning(f"No fixtures returned")
            return
        
        # Handle different response formats
        if isinstance(result[0], str):
            fixtures_data = json.loads(result[0])
        else:
            fixtures_data = result[0]
        
        fixtures = fixtures_data.get('fixtures', [])
        
        logger.info(f"Found {len(fixtures)} upcoming matches")
        
        for fixture in fixtures:
            # Create or update match record
            match = db.query(Match).filter(
                Match.match_id == fixture['fixture_id']
            ).first()
            
            if not match:
                match = Match(match_id=fixture['fixture_id'])
            
            # Fill basic match info
            match.kickoff = datetime.fromisoformat(fixture['date'].replace('Z', '+00:00'))
            match.league_id = league_id
            match.season = '2025'
            match.home_team_id = fixture['home_team']['id']
            match.away_team_id = fixture['away_team']['id']
            match.venue_name = fixture.get('venue', {}).get('name')
            match.status = fixture.get('status', 'scheduled')
            
            db.add(match)
        
        db.commit()
        logger.info(f"Successfully stored {len(fixtures)} matches")
        
    except Exception as e:
        logger.exception(f"Error fetching upcoming matches: {e}")
        db.rollback()
        raise self.retry(exc=e, countdown=60)
    finally:
        db.close()


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def fetch_match_details(self, match_id: int):
    """Fetch detailed information for a specific match"""
    db = SessionLocal()
    try:
        match = db.query(Match).filter(Match.match_id == match_id).first()
        if not match:
            logger.error(f"Match {match_id} not found")
            return
        
        logger.info(f"Fetching details for match: {match.match_id}")
        
        apifootball = MCPClient('apifootball')
        
        # Fetch team statistics
        try:
            home_stats = apifootball.call_tool('get_team_statistics', {
                'team_id': match.home_team_id,
                'league_id': match.league_id,
                'season': match.season
            })
            
            away_stats = apifootball.call_tool('get_team_statistics', {
                'team_id': match.away_team_id,
                'league_id': match.league_id,
                'season': match.season
            })
        except Exception as e:
            logger.warning(f"Could not fetch team statistics: {e}")
            home_stats = away_stats = None
        
        # Fetch H2H records
        try:
            h2h_result = apifootball.call_tool('get_head_to_head', {
                'team1_id': match.home_team_id,
                'team2_id': match.away_team_id,
                'limit': 5
            })
        except Exception as e:
            logger.warning(f"Could not fetch H2H: {e}")
            h2h_result = None
        
        # Compile all data
        match_details = {
            'home_statistics': json.loads(home_stats[0]) if home_stats else {},
            'away_statistics': json.loads(away_stats[0]) if away_stats else {},
            'h2h': json.loads(h2h_result[0]) if h2h_result else [],
            'collected_at': datetime.utcnow().isoformat()
        }
        
        # Store in match_data table
        match_data = MatchData(
            match_id=match.match_id,
            data_type='pre_match',
            data=match_details
        )
        db.add(match_data)
        db.commit()
        
        logger.info(f"Successfully stored details for match {match_id}")
        
    except Exception as e:
        logger.exception(f"Error fetching match details for {match_id}: {e}")
        db.rollback()
        raise self.retry(exc=e, countdown=60)
    finally:
        db.close()