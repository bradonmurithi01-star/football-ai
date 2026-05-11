# app/tasks/midnight_collection.py
"""Midnight data collection task - Test version"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from datetime import datetime, timedelta
from app.services.mcp_client import MCPClient
from app.database import SessionLocal
from app.models import Match, MatchData
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_midnight_collection(league_id: int = 39):
    """
    Test the midnight pre-match collection
    """
    logger.info(f"Testing midnight pre-match collection for league {league_id}")
    
    try:
        # Initialize MCP client
        client = MCPClient('apifootball')
        
        # Get dates for next 7 days
        today = datetime.now().date()
        next_week = today + timedelta(days=7)
        
        logger.info(f"Collecting data from {today} to {next_week}")
        
        # Call the collect_prematch_data endpoint
        result = client.call_tool('collect_prematch_data', {
            'league_id': league_id,
            'date_from': today.isoformat(),
            'date_to': next_week.isoformat()
        })
        
        # Parse the result
        if result:
            data = json.loads(result[0])
            
            # Log what we got
            fixtures_count = len(data.get('fixtures', []))
            logger.info(f"✅ Collected {fixtures_count} fixtures")
            logger.info(f"✅ Teams data: {len(data.get('team_form', {}))} teams")
            logger.info(f"✅ H2H records: {len(data.get('h2h_records', []))}")
            logger.info(f"✅ Odds data: {len(data.get('odds', {}))} fixtures")
            logger.info(f"✅ Predictions: {len(data.get('predictions', {}))} fixtures")
            logger.info(f"✅ Injuries: {len(data.get('injuries', {}))} teams")
            
            # Store in database
            db = SessionLocal()
            
            # Store fixtures as matches
            stored_count = 0
            for fixture in data.get('fixtures', []):
                fixture_id = fixture['fixture']['id']
                
                # Check if match exists
                match = db.query(Match).filter(Match.match_id == fixture_id).first()
                
                if not match:
                    match = Match(match_id=fixture_id)
                    stored_count += 1
                
                # Update match info
                match.kickoff = datetime.fromisoformat(fixture['fixture']['date'].replace('Z', '+00:00'))
                match.league_id = league_id
                match.season = str(datetime.now().year)
                match.home_team_id = fixture['teams']['home']['id']
                match.away_team_id = fixture['teams']['away']['id']
                match.status = fixture['fixture']['status']['short']
                
                # Store venue info
                if 'venue' in fixture['fixture']:
                    match.venue_name = fixture['fixture']['venue'].get('name')
                
                db.add(match)
            
            db.commit()
            logger.info(f"✅ Stored {stored_count} new matches in database")
            
            # Store the complete collected data
            prematch_data = MatchData(
                match_id=0,  # Global pre-match data
                data_type='prematch_collection',
                data=data
            )
            db.add(prematch_data)
            db.commit()
            logger.info("✅ Stored complete pre-match data JSON")
            
            # Show sample of upcoming matches
            if data.get('fixtures'):
                logger.info("\n📅 UPCOMING MATCHES (next 7 days):")
                for fixture in data['fixtures'][:5]:  # Show first 5
                    home = fixture['teams']['home']['name']
                    away = fixture['teams']['away']['name']
                    date = fixture['fixture']['date']
                    logger.info(f"  - {home} vs {away} on {date[:10]}")
            
            db.close()
            return data
            
        else:
            logger.error("❌ No data returned from MCP server")
            return None
            
    except Exception as e:
        logger.error(f"❌ Midnight collection failed: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    # Run the test
    print("=" * 60)
    print("TESTING MIDNIGHT DATA COLLECTION")
    print("=" * 60)
    
    result = test_midnight_collection(league_id=39)
    
    if result:
        print("\n" + "=" * 60)
        print("✅ TEST PASSED! Data collection is working.")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("❌ TEST FAILED! Check errors above.")
        print("=" * 60)