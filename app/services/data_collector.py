"""Complete data collection service - fetches daily matches"""

import json
from datetime import datetime
from app.services.mcp_client import MCPClient
from app.database import SessionLocal
from app.models import Team, Match
import logging

logger = logging.getLogger(__name__)

class DataCollector:
    """Handles all data collection operations"""
    
    def __init__(self):
        self.client = MCPClient('apifootball')
    
    def collect_todays_fixtures(self, league_id=39):
        """Collect ONLY today's fixtures"""
        today = datetime.now().date().isoformat()
        
        logger.info(f"Collecting fixtures for {today}")
        
        result = self.client.call_tool('get_daily_fixtures', {
            'league_id': league_id,
            'date': today
        })
        
        if not result:
            logger.error("No fixtures returned")
            return None
            
        data = json.loads(result[0])
        fixtures = data.get('fixtures', [])
        logger.info(f"Found {len(fixtures)} fixtures for {today}")
        return fixtures
    
    def update_teams(self, fixtures):
        """Update team information from fixtures"""
        db = SessionLocal()
        updated = 0
        created = 0
        
        for fixture in fixtures:
            for team_type in ['home_team', 'away_team']:
                team_id = fixture[team_type]['id']
                team_name = fixture[team_type]['name']
                
                team = db.query(Team).filter(Team.team_id == team_id).first()
                if team:
                    if team.name != team_name:
                        team.name = team_name
                        updated += 1
                else:
                    team = Team(team_id=team_id, name=team_name)
                    db.add(team)
                    created += 1
        
        db.commit()
        logger.info(f"Teams: {created} created, {updated} updated")
        db.close()
        return created, updated
    
    def update_matches(self, fixtures):
        """Update match information"""
        db = SessionLocal()
        created = 0
        updated = 0
        
        for fixture in fixtures:
            match_id = fixture.get('fixture_id')
            existing = db.query(Match).filter(Match.match_id == match_id).first()
            
            match_data = {
                'kickoff': datetime.fromisoformat(fixture['date'].replace('Z', '+00:00')),
                'league_id': 39,
                'season': str(datetime.now().year),
                'home_team_id': fixture['home_team']['id'],
                'away_team_id': fixture['away_team']['id'],
                'status': fixture.get('status', 'scheduled')
            }
            
            if existing:
                for key, value in match_data.items():
                    setattr(existing, key, value)
                updated += 1
            else:
                match = Match(match_id=match_id, **match_data)
                db.add(match)
                created += 1
        
        db.commit()
        logger.info(f"Matches: {created} created, {updated} updated")
        db.close()
        return created, updated
    
    def run_midnight_collection(self, league_id=39):
        """Run collection for TODAY's matches"""
        logger.info("Running collection for today's matches...")
        
        fixtures = self.collect_todays_fixtures(league_id)
        if not fixtures:
            logger.warning("No fixtures found for today")
            return True  # Not an error, just no matches
        
        teams_created, teams_updated = self.update_teams(fixtures)
        matches_created, matches_updated = self.update_matches(fixtures)
        
        logger.info(f"Collection complete: {matches_created} new matches for today")
        return True

# Singleton instance
collector = DataCollector()