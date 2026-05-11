#!/usr/bin/env python
"""Fetch today's matches - Run this manually or it runs automatically at midnight"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import json
from datetime import datetime
from app.services.mcp_client import MCPClient
from app.database import SessionLocal
from app.models import Team, Match
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def fetch_todays_matches():
    """Fetch and store today's matches"""
    
    logger.info("=" * 60)
    logger.info("FETCHING TODAY'S MATCHES")
    logger.info(f"Date: {datetime.now().date().isoformat()}")
    logger.info("=" * 60)
    
    try:
        client = MCPClient('apifootball')
        
        # Get today's fixtures
        result = client.call_tool('get_daily_fixtures', {
            'league_id': 39,
            'date': datetime.now().date().isoformat()
        })
        
        if not result:
            logger.error("No fixtures returned")
            return False
        
        data = json.loads(result[0])
        fixtures = data.get('fixtures', [])
        logger.info(f"Found {len(fixtures)} fixtures for today")
        
        if not fixtures:
            logger.info("No matches scheduled for today")
            return True
        
        db = SessionLocal()
        
        # Update teams
        teams_created = 0
        teams_updated = 0
        for fixture in fixtures:
            for team_type in ['home_team', 'away_team']:
                team_id = fixture[team_type]['id']
                team_name = fixture[team_type]['name']
                
                team = db.query(Team).filter(Team.team_id == team_id).first()
                if team:
                    if team.name != team_name:
                        team.name = team_name
                        teams_updated += 1
                else:
                    team = Team(team_id=team_id, name=team_name)
                    db.add(team)
                    teams_created += 1
        
        db.commit()
        logger.info(f"Teams: {teams_created} created, {teams_updated} updated")
        
        # Update matches
        matches_created = 0
        matches_updated = 0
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
                matches_updated += 1
            else:
                match = Match(match_id=match_id, **match_data)
                db.add(match)
                matches_created += 1
        
        db.commit()
        logger.info(f"Matches: {matches_created} created, {matches_updated} updated")
        
        # Show summary
        logger.info("\n" + "=" * 60)
        logger.info("TODAY'S MATCHES:")
        for fixture in fixtures:
            home = fixture['home_team']['name']
            away = fixture['away_team']['name']
            time = fixture['date'][11:16]
            logger.info(f"  {home} vs {away} at {time}")
        logger.info("=" * 60)
        
        db.close()
        return True
        
    except Exception as e:
        logger.error(f"Error fetching matches: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = fetch_todays_matches()
    if success:
        print("\n✅ Data fetched successfully!")
    else:
        print("\n❌ Data fetch failed!")