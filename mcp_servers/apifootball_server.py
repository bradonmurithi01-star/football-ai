from fastapi import FastAPI, HTTPException
import uvicorn
import os
import httpx
import json
from typing import Optional
from datetime import datetime, timedelta
import logging
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="API-Football MCP Server", version="2.0.0")

# API-Football settings
API_KEY = os.getenv("RAPIDAPI_KEY")
BASE_URL = "https://v3.football.api-sports.io"

if not API_KEY:
    logger.warning("API_KEY not set - using mock data")
    USE_MOCK = True
else:
    USE_MOCK = False
    HEADERS = {
        "x-apisports-key": API_KEY
    }
    logger.info(f"API Key loaded successfully")

# Test endpoint to verify API is working
@app.get("/test-api")
async def test_api():
    """Test if API key is working"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{BASE_URL}/status", headers=HEADERS)
            return {"status": response.status_code, "data": response.json()}
    except Exception as e:
        return {"error": str(e)}

# Get live matches - THIS IS CRITICAL
@app.post("/get_live_matches")
async def get_live_matches():
    """Get currently live matches"""
    
    if USE_MOCK:
        return {"matches": []}
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            url = f"{BASE_URL}/fixtures"
            params = {'live': 'all'}
            response = await client.get(url, headers=HEADERS, params=params)
            response.raise_for_status()
            data = response.json()
            
            live_matches = []
            for match in data.get('response', []):
                live_matches.append({
                    'fixture_id': match['fixture']['id'],
                    'home_team': match['teams']['home']['name'],
                    'away_team': match['teams']['away']['name'],
                    'home_score': match['goals']['home'] or 0,
                    'away_score': match['goals']['away'] or 0,
                    'minute': match['fixture']['status'].get('elapsed', 0),
                    'status': match['fixture']['status']['long']
                })
            
            logger.info(f"Found {len(live_matches)} live matches")
            return {"matches": live_matches}
            
    except Exception as e:
        logger.error(f"Error fetching live matches: {e}")
        return {"matches": []}

# Get match statistics for live matches
@app.post("/get_statistics")
async def get_statistics(fixture_id: int):
    """Get detailed match statistics"""
    
    if USE_MOCK:
        return {"current_minute": 0, "goals_home": 0, "goals_away": 0}
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get fixture details first
            fixture_response = await client.get(
                f"{BASE_URL}/fixtures",
                headers=HEADERS,
                params={'id': fixture_id}
            )
            fixture_data = fixture_response.json()
            
            result = {
                'current_minute': 0,
                'goals_home': 0,
                'goals_away': 0,
                'possession_home': 50,
                'possession_away': 50,
                'shots_on_target_home': 0,
                'shots_on_target_away': 0,
                'corners_home': 0,
                'corners_away': 0,
                'yellow_cards_home': 0,
                'yellow_cards_away': 0,
                'red_cards_home': 0,
                'red_cards_away': 0
            }
            
            # Get score and minute from fixture
            if fixture_data.get('response'):
                fixture = fixture_data['response'][0]
                result['current_minute'] = fixture['fixture']['status'].get('elapsed', 0)
                result['goals_home'] = fixture['goals']['home'] or 0
                result['goals_away'] = fixture['goals']['away'] or 0
            
            # Get statistics
            stats_response = await client.get(
                f"{BASE_URL}/fixtures/statistics",
                headers=HEADERS,
                params={'fixture': fixture_id}
            )
            stats_data = stats_response.json()
            
            for team_stats in stats_data.get('response', []):
                team_name = team_stats.get('team', {}).get('name', '')
                for stat in team_stats.get('statistics', []):
                    stat_type = stat.get('type')
                    stat_value = stat.get('value')
                    
                    if 'home' in team_name.lower() or team_name == 'Home':
                        if stat_type == 'Ball Possession' and stat_value:
                            result['possession_home'] = float(stat_value.replace('%', ''))
                        elif stat_type == 'Shots on Target' and stat_value:
                            result['shots_on_target_home'] = int(stat_value)
                        elif stat_type == 'Corner Kicks' and stat_value:
                            result['corners_home'] = int(stat_value)
                        elif stat_type == 'Yellow Cards' and stat_value:
                            result['yellow_cards_home'] = int(stat_value)
                        elif stat_type == 'Red Cards' and stat_value:
                            result['red_cards_home'] = int(stat_value)
                    else:
                        if stat_type == 'Ball Possession' and stat_value:
                            result['possession_away'] = float(stat_value.replace('%', ''))
                        elif stat_type == 'Shots on Target' and stat_value:
                            result['shots_on_target_away'] = int(stat_value)
                        elif stat_type == 'Corner Kicks' and stat_value:
                            result['corners_away'] = int(stat_value)
                        elif stat_type == 'Yellow Cards' and stat_value:
                            result['yellow_cards_away'] = int(stat_value)
                        elif stat_type == 'Red Cards' and stat_value:
                            result['red_cards_away'] = int(stat_value)
            
            logger.debug(f"Statistics fetched for fixture {fixture_id}")
            return result
            
    except Exception as e:
        logger.error(f"Error fetching statistics: {e}")
        return {"error": str(e)}

# Get match events (goals, cards, substitutions)
@app.post("/get_events")
async def get_events(fixture_id: int):
    """Get match events"""
    
    if USE_MOCK:
        return {"events": []}
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            url = f"{BASE_URL}/fixtures/events"
            params = {'fixture': fixture_id}
            response = await client.get(url, headers=HEADERS, params=params)
            response.raise_for_status()
            data = response.json()
            
            events = []
            for event in data.get('response', []):
                events.append({
                    'type': event.get('type'),
                    'minute': event.get('time', {}).get('elapsed'),
                    'extra_minute': event.get('time', {}).get('extra'),
                    'team_id': event.get('team', {}).get('id'),
                    'player': event.get('player', {}).get('name'),
                    'assist': event.get('assist', {}).get('name'),
                    'detail': event.get('detail')
                })
            
            logger.debug(f"Found {len(events)} events for fixture {fixture_id}")
            return {"events": events}
            
    except Exception as e:
        logger.error(f"Error fetching events: {e}")
        return {"events": []}

# Get daily fixtures (for midnight collection)
@app.post("/get_daily_fixtures")
async def get_daily_fixtures(
    league_id: int = 39,
    date: Optional[str] = None
):
    """Get fixtures for a specific day"""
    
    if not date:
        date = datetime.now().date().isoformat()
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            url = f"{BASE_URL}/fixtures"
            params = {
                'league': league_id,
                'season': str(datetime.now().year),
                'date': date
            }
            response = await client.get(url, headers=HEADERS, params=params)
            response.raise_for_status()
            data = response.json()
            
            fixtures = []
            for fixture in data.get('response', []):
                fixtures.append({
                    "fixture_id": fixture['fixture']['id'],
                    "date": fixture['fixture']['date'],
                    "home_team": {
                        "id": fixture['teams']['home']['id'],
                        "name": fixture['teams']['home']['name']
                    },
                    "away_team": {
                        "id": fixture['teams']['away']['id'],
                        "name": fixture['teams']['away']['name']
                    },
                    "status": fixture['fixture']['status']['short']
                })
            
            return {"fixtures": fixtures, "count": len(fixtures), "date": date}
            
    except Exception as e:
        logger.error(f"Error fetching daily fixtures: {e}")
        return {"fixtures": [], "count": 0, "date": date}

# Midnight collection endpoint
@app.post("/midnight_collection")
async def midnight_collection(league_id: int = 39):
    """Called at midnight to fetch today's matches"""
    today = datetime.now().date().isoformat()
    return await get_daily_fixtures(league_id=league_id, date=today)

# Get fixtures with date range - ENHANCED VERSION
@app.post("/get_fixtures")
async def get_fixtures(
    league_id: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None
):
    """Get fixtures with date range – includes league, goals, and elapsed minute"""
    
    params = {}
    if league_id:
        params['league'] = league_id
    if date_from:
        params['from'] = date_from
    if date_to:
        params['to'] = date_to
    
    if not date_from and not date_to:
        params['date'] = datetime.now().date().isoformat()
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{BASE_URL}/fixtures", headers=HEADERS, params=params)
            response.raise_for_status()
            data = response.json()
            
            fixtures = []
            for fixture in data.get('response', []):
                fixtures.append({
                    "fixture_id": fixture['fixture']['id'],
                    "date": fixture['fixture']['date'],
                    "status": fixture['fixture']['status']['short'],
                    "elapsed": fixture['fixture']['status'].get('elapsed', 0),
                    "home_team": {
                        "id": fixture['teams']['home']['id'],
                        "name": fixture['teams']['home']['name']
                    },
                    "away_team": {
                        "id": fixture['teams']['away']['id'],
                        "name": fixture['teams']['away']['name']
                    },
                    "goals": {
                        "home": fixture['goals']['home'],
                        "away": fixture['goals']['away']
                    },
                    "league": {
                        "id": fixture['league']['id'],
                        "name": fixture['league']['name'],
                        "season": fixture['league']['season']
                    }
                })
            
            return {"fixtures": fixtures, "count": len(fixtures)}
            
    except Exception as e:
        logger.error(f"Error fetching fixtures: {e}")
        return {"fixtures": [], "count": 0}

# Get team statistics
@app.post("/get_team_statistics")
async def get_team_statistics(
    team_id: int,
    league_id: int,
    season: str
):
    """Get team statistics"""
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            url = f"{BASE_URL}/teams/statistics"
            params = {
                'team': team_id,
                'league': league_id,
                'season': season
            }
            response = await client.get(url, headers=HEADERS, params=params)
            response.raise_for_status()
            data = response.json()
            stats = data.get('response', {})
            
            return {
                "team_id": team_id,
                "form": stats.get('form', ''),
                "position": stats.get('league', {}).get('standings', [{}])[0].get('rank')
            }
            
    except Exception as e:
        logger.error(f"Error fetching team statistics: {e}")
        return {"team_id": team_id, "error": str(e)}

# Get head-to-head
@app.post("/get_head_to_head")
async def get_head_to_head(
    team1_id: int,
    team2_id: int,
    limit: int = 5
):
    """Get head-to-head records"""
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            url = f"{BASE_URL}/fixtures/headtohead"
            params = {
                'h2h': f"{team1_id}-{team2_id}",
                'last': limit
            }
            response = await client.get(url, headers=HEADERS, params=params)
            response.raise_for_status()
            data = response.json()
            fixtures = data.get('response', [])
            
            home_wins = 0
            draws = 0
            away_wins = 0
            
            for fixture in fixtures:
                home_goals = fixture['goals']['home'] or 0
                away_goals = fixture['goals']['away'] or 0
                
                if home_goals > away_goals:
                    home_wins += 1
                elif away_goals > home_goals:
                    away_wins += 1
                else:
                    draws += 1
            
            return {
                "total_matches": len(fixtures),
                "home_wins": home_wins,
                "away_wins": away_wins,
                "draws": draws
            }
            
    except Exception as e:
        logger.error(f"Error fetching H2H: {e}")
        return {"error": str(e)}

# Get standings
@app.post("/get_standings")
async def get_standings(
    league_id: int,
    season: str
):
    """Get league standings"""
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            url = f"{BASE_URL}/standings"
            params = {
                'league': league_id,
                'season': season
            }
            response = await client.get(url, headers=HEADERS, params=params)
            response.raise_for_status()
            data = response.json()
            
            standings = []
            for league_data in data.get('response', []):
                for standing in league_data.get('league', {}).get('standings', []):
                    for team in standing:
                        standings.append({
                            'position': team.get('rank'),
                            'team_id': team.get('team', {}).get('id'),
                            'team_name': team.get('team', {}).get('name'),
                            'points': team.get('points'),
                            'form': team.get('form')
                        })
            
            return {"standings": standings}
            
    except Exception as e:
        logger.error(f"Error fetching standings: {e}")
        return {"standings": []}

@app.get("/")
async def root():
    return {
        "service": "API-Football MCP Server",
        "version": "2.0.0",
        "status": "running",
        "api_key_loaded": not USE_MOCK,
        "endpoints": [
            "POST /get_live_matches - Get live matches",
            "POST /get_statistics - Get match statistics",
            "POST /get_events - Get match events",
            "POST /get_daily_fixtures - Get daily fixtures",
            "POST /get_fixtures - Get fixtures with date range (enhanced)",
            "POST /get_team_statistics - Team stats",
            "POST /get_head_to_head - H2H records",
            "POST /get_standings - League table"
        ]
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "api_key_loaded": not USE_MOCK}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")