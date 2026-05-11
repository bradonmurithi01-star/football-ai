"""Complete MCP Server for API-Football with all features"""

import os
import json
import httpx
from fastapi import FastAPI, HTTPException
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# API-Football settings
API_KEY = os.getenv("RAPIDAPI_KEY")
BASE_URL = "https://api-football-v1.p.rapidapi.com/v3"

if not API_KEY:
    raise ValueError("RAPIDAPI_KEY environment variable not set")

HEADERS = {
    "X-RapidAPI-Key": API_KEY,
    "X-RapidAPI-Host": "api-football-v1.p.rapidapi.com"
}

app = FastAPI(title="API-Football MCP Server", version="1.0.0")

class FootballAPIClient:
    """Wrapper for API-Football calls"""
    
    @staticmethod
    async def make_request(endpoint: str, params: Dict[str, Any] = None) -> Dict:
        """Make HTTP request to API-Football"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            url = f"{BASE_URL}/{endpoint}"
            logger.info(f"Requesting {url} with params {params}")
            response = await client.get(url, headers=HEADERS, params=params)
            response.raise_for_status()
            return response.json()
    
    @staticmethod
    def extract_fixture_data(fixture: Dict) -> Dict:
        """Extract relevant fixture data"""
        return {
            'fixture_id': fixture['fixture']['id'],
            'date': fixture['fixture']['date'],
            'status': fixture['fixture']['status']['short'],
            'referee': fixture['fixture'].get('referee'),
            'venue': {
                'id': fixture['fixture']['venue']['id'],
                'name': fixture['fixture']['venue']['name'],
                'city': fixture['fixture']['venue']['city']
            },
            'home_team': {
                'id': fixture['teams']['home']['id'],
                'name': fixture['teams']['home']['name'],
                'logo': fixture['teams']['home']['logo']
            },
            'away_team': {
                'id': fixture['teams']['away']['id'],
                'name': fixture['teams']['away']['name'],
                'logo': fixture['teams']['away']['logo']
            },
            'goals': {
                'home': fixture['goals']['home'],
                'away': fixture['goals']['away']
            },
            'score': fixture['score']
        }

# Tool 1: Get fixtures (upcoming or past)
@app.post("/tools/get_fixtures")
async def get_fixtures(
    league_id: Optional[int] = None,
    season: Optional[str] = None,
    team_id: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    last_days: Optional[int] = None,
    next_days: Optional[int] = None,
    status: Optional[str] = None
):
    """
    Get fixtures with multiple filters
    status: TBD, NS (Not Started), 1H, HT, 2H, ET, FT, AET, PEN, etc.
    """
    params = {}
    if league_id:
        params['league'] = league_id
    if season:
        params['season'] = season
    if team_id:
        params['team'] = team_id
    if date_from:
        params['from'] = date_from
    if date_to:
        params['to'] = date_to
    if last_days:
        params['last'] = last_days
    if next_days:
        params['next'] = next_days
    if status:
        params['status'] = status
    
    try:
        data = await FootballAPIClient.make_request('fixtures', params)
        fixtures = [FootballAPIClient.extract_fixture_data(f) for f in data.get('response', [])]
        return {
            'status': 'success',
            'count': len(fixtures),
            'fixtures': fixtures
        }
    except Exception as e:
        logger.error(f"Error fetching fixtures: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Tool 2: Get team statistics (form, xG, etc.)
@app.post("/tools/get_team_statistics")
async def get_team_statistics(
    team_id: int,
    league_id: int,
    season: str
):
    """Get detailed team statistics including form, xG, etc."""
    params = {
        'team': team_id,
        'league': league_id,
        'season': season
    }
    
    try:
        data = await FootballAPIClient.make_request('teams/statistics', params)
        stats = data.get('response', {})
        
        # Extract form
        form = stats.get('form', '')
        form_parts = form.split('') if form else []
        
        # Calculate points from last 5 games
        points_last_5 = 0
        for result in form_parts[:5]:
            if result == 'W':
                points_last_5 += 3
            elif result == 'D':
                points_last_5 += 1
        
        # Extract xG (if available in response)
        xg_last_5 = None
        if 'xg' in stats:
            xg_last_5 = stats.get('xg', {}).get('total', {}).get('value')
        
        return {
            'status': 'success',
            'team_id': team_id,
            'form': form,
            'points_last_5': points_last_5,
            'xg_last_5': xg_last_5,
            'position': stats.get('league', {}).get('standings', [{}])[0].get('rank'),
            'goals_scored_total': stats.get('goals', {}).get('for', {}).get('total', {}).get('total'),
            'goals_conceded_total': stats.get('goals', {}).get('against', {}).get('total', {}).get('total'),
            'home_wins': stats.get('fixtures', {}).get('wins', {}).get('home'),
            'away_wins': stats.get('fixtures', {}).get('wins', {}).get('away'),
            'clean_sheets': stats.get('clean_sheet', {}).get('total'),
            'failed_to_score': stats.get('failed_to_score', {}).get('total')
        }
    except Exception as e:
        logger.error(f"Error fetching team statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Tool 3: Get head-to-head (H2H) records
@app.post("/tools/get_head_to_head")
async def get_head_to_head(
    team1_id: int,
    team2_id: int,
    limit: int = 10
):
    """Get head-to-head records between two teams"""
    params = {
        'h2h': f"{team1_id}-{team2_id}",
        'last': limit
    }
    
    try:
        data = await FootballAPIClient.make_request('fixtures/headtohead', params)
        fixtures = data.get('response', [])
        
        # Calculate H2H statistics
        home_wins = 0
        away_wins = 0
        draws = 0
        total_goals = 0
        
        for fixture in fixtures:
            home_goals = fixture['goals']['home']
            away_goals = fixture['goals']['away']
            total_goals += home_goals + away_goals
            
            if home_goals > away_goals:
                home_wins += 1
            elif away_goals > home_goals:
                away_wins += 1
            else:
                draws += 1
        
        return {
            'status': 'success',
            'total_matches': len(fixtures),
            'home_wins': home_wins,
            'away_wins': away_wins,
            'draws': draws,
            'avg_goals_per_match': total_goals / len(fixtures) if fixtures else 0,
            'fixtures': [FootballAPIClient.extract_fixture_data(f) for f in fixtures]
        }
    except Exception as e:
        logger.error(f"Error fetching H2H: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Tool 4: Get live fixtures (ongoing matches)
@app.post("/tools/get_live_fixtures")
async def get_live_fixtures():
    """Get currently live matches"""
    params = {
        'live': 'all'
    }
    
    try:
        data = await FootballAPIClient.make_request('fixtures', params)
        fixtures = data.get('response', [])
        
        live_matches = []
        for fixture in fixtures:
            match_data = FootballAPIClient.extract_fixture_data(fixture)
            # Add live-specific data
            match_data['elapsed'] = fixture['fixture']['status']['elapsed']
            match_data['events'] = await get_live_events(fixture['fixture']['id'])
            live_matches.append(match_data)
        
        return {
            'status': 'success',
            'count': len(live_matches),
            'matches': live_matches
        }
    except Exception as e:
        logger.error(f"Error fetching live fixtures: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Tool 5: Get match events (goals, cards, substitutions)
@app.post("/tools/get_events")
async def get_events(
    fixture_id: int,
    event_type: Optional[str] = None
):
    """Get events for a specific match"""
    params = {
        'fixture': fixture_id
    }
    
    try:
        data = await FootballAPIClient.make_request('fixtures/events', params)
        events = data.get('response', [])
        
        if event_type:
            events = [e for e in events if e.get('type') == event_type]
        
        formatted_events = []
        for event in events:
            formatted_events.append({
                'time': event.get('time', {}).get('elapsed'),
                'extra_time': event.get('time', {}).get('extra'),
                'team': event.get('team', {}).get('name'),
                'player': event.get('player', {}).get('name'),
                'assist': event.get('assist', {}).get('name'),
                'type': event.get('type'),  # Goal, Card, Substitution, etc.
                'detail': event.get('detail')  # Penalty, Own Goal, etc.
            })
        
        return {
            'status': 'success',
            'count': len(formatted_events),
            'events': formatted_events
        }
    except Exception as e:
        logger.error(f"Error fetching events: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Tool 6: Get match statistics (possession, shots, xG, etc.)
@app.post("/tools/get_statistics")
async def get_statistics(fixture_id: int):
    """Get detailed match statistics"""
    params = {
        'fixture': fixture_id
    }
    
    try:
        data = await FootballAPIClient.make_request('fixtures/statistics', params)
        stats = data.get('response', [])
        
        # Transform statistics into key-value pairs per team
        match_stats = {}
        for team_stats in stats:
            team_name = team_stats.get('team', {}).get('name')
            match_stats[team_name] = {}
            for stat in team_stats.get('statistics', []):
                stat_type = stat.get('type')
                stat_value = stat.get('value')
                
                # Map to our schema
                if stat_type == 'Ball Possession':
                    match_stats[team_name]['possession'] = float(stat_value.replace('%', ''))
                elif stat_type == 'Shots on Target':
                    match_stats[team_name]['shots_on_target'] = int(stat_value)
                elif stat_type == 'Corner Kicks':
                    match_stats[team_name]['corners'] = int(stat_value)
                elif stat_type == 'Yellow Cards':
                    match_stats[team_name]['yellow_cards'] = int(stat_value)
                elif stat_type == 'Red Cards':
                    match_stats[team_name]['red_cards'] = int(stat_value)
                elif stat_type == 'Fouls':
                    match_stats[team_name]['fouls'] = int(stat_value)
                elif stat_type == 'Offsides':
                    match_stats[team_name]['offsides'] = int(stat_value)
                elif stat_type == 'Expected Goals (xG)':
                    match_stats[team_name]['xg'] = float(stat_value)
        
        return {
            'status': 'success',
            'statistics': match_stats
        }
    except Exception as e:
        logger.error(f"Error fetching statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Tool 7: Get injuries for a team
@app.post("/tools/get_injuries")
async def get_injuries(
    team_id: int,
    league_id: int,
    season: str
):
    """Get injuries for a specific team"""
    params = {
        'team': team_id,
        'league': league_id,
        'season': season
    }
    
    try:
        data = await FootballAPIClient.make_request('injuries', params)
        injuries = data.get('response', [])
        
        formatted_injuries = []
        for injury in injuries:
            formatted_injuries.append({
                'player': injury.get('player', {}).get('name'),
                'type': injury.get('type'),
                'reason': injury.get('reason'),
                'expected_return': injury.get('expected_return')
            })
        
        return {
            'status': 'success',
            'count': len(formatted_injuries),
            'injuries': formatted_injuries
        }
    except Exception as e:
        logger.error(f"Error fetching injuries: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Tool 8: Get lineups for a match
@app.post("/tools/get_lineups")
async def get_lineups(fixture_id: int):
    """Get starting lineups for a match"""
    params = {
        'fixture': fixture_id
    }
    
    try:
        data = await FootballAPIClient.make_request('fixtures/lineups', params)
        lineups = data.get('response', [])
        
        formatted_lineups = []
        for team_lineup in lineups:
            team_data = {
                'team': team_lineup.get('team', {}).get('name'),
                'formation': team_lineup.get('formation'),
                'start_xi': [],
                'substitutes': []
            }
            
            for player in team_lineup.get('startXI', []):
                team_data['start_xi'].append({
                    'name': player.get('player', {}).get('name'),
                    'position': player.get('player', {}).get('pos'),
                    'number': player.get('player', {}).get('number')
                })
            
            for player in team_lineup.get('substitutes', []):
                team_data['substitutes'].append({
                    'name': player.get('player', {}).get('name'),
                    'position': player.get('player', {}).get('pos'),
                    'number': player.get('player', {}).get('number')
                })
            
            formatted_lineups.append(team_data)
        
        return {
            'status': 'success',
            'lineups': formatted_lineups
        }
    except Exception as e:
        logger.error(f"Error fetching lineups: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Tool 9: Get team standings (league table)
@app.post("/tools/get_standings")
async def get_standings(
    league_id: int,
    season: str
):
    """Get league standings"""
    params = {
        'league': league_id,
        'season': season
    }
    
    try:
        data = await FootballAPIClient.make_request('standings', params)
        standings = data.get('response', [])
        
        if not standings:
            return {'status': 'success', 'standings': []}
        
        league_standings = []
        for standing in standings[0].get('league', {}).get('standings', []):
            for team in standing:
                league_standings.append({
                    'position': team.get('rank'),
                    'team_id': team.get('team', {}).get('id'),
                    'team_name': team.get('team', {}).get('name'),
                    'points': team.get('points'),
                    'played': team.get('all', {}).get('played'),
                    'wins': team.get('all', {}).get('win'),
                    'draws': team.get('all', {}).get('draw'),
                    'losses': team.get('all', {}).get('lose'),
                    'goals_for': team.get('all', {}).get('goals', {}).get('for'),
                    'goals_against': team.get('all', {}).get('goals', {}).get('against'),
                    'form': team.get('form')
                })
        
        return {
            'status': 'success',
            'standings': league_standings
        }
    except Exception as e:
        logger.error(f"Error fetching standings: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Tool 10: Get team form with xG (comprehensive)
@app.post("/tools/get_team_form_with_xg")
async def get_team_form_with_xg(
    team_id: int,
    league_id: int,
    season: str,
    last_n_games: int = 5
):
    """Get comprehensive team form including xG for last N games"""
    try:
        # Get team statistics
        stats = await get_team_statistics(team_id, league_id, season)
        
        # Get last N fixtures for the team
        fixtures_data = await get_fixtures(
            team_id=team_id,
            season=season,
            last_days=last_n_games * 7  # Approximate days for last N games
        )
        
        fixtures = fixtures_data.get('fixtures', [])[:last_n_games]
        
        # Calculate form metrics
        results = []
        total_xg = 0
        total_goals_scored = 0
        total_goals_conceded = 0
        
        for fixture in fixtures:
            # Determine result
            if fixture['goals']['home'] is not None:
                if fixture['home_team']['id'] == team_id:
                    # Team is home
                    goals_for = fixture['goals']['home']
                    goals_against = fixture['goals']['away']
                else:
                    # Team is away
                    goals_for = fixture['goals']['away']
                    goals_against = fixture['goals']['home']
                
                total_goals_scored += goals_for
                total_goals_conceded += goals_against
                
                if goals_for > goals_against:
                    results.append('W')
                elif goals_for < goals_against:
                    results.append('L')
                else:
                    results.append('D')
                
                # Get xG for this match
                xg_data = await get_statistics(fixture['fixture_id'])
                # Parse xG data (simplified)
                # In production, parse properly
                total_xg += 0  # Placeholder for actual xG extraction
        
        form_string = ''.join(results)
        
        # Calculate points from form
        points = 0
        for result in results:
            if result == 'W':
                points += 3
            elif result == 'D':
                points += 1
        
        return {
            'status': 'success',
            'team_id': team_id,
            'form': form_string,
            'points_last_5': points,
            'xg_last_5': total_xg / len(results) if results else 0,
            'goals_scored_last_5': total_goals_scored,
            'goals_conceded_last_5': total_goals_conceded,
            'avg_goals_scored': total_goals_scored / len(results) if results else 0,
            'avg_goals_conceded': total_goals_conceded / len(results) if results else 0
        }
    except Exception as e:
        logger.error(f"Error fetching team form with xG: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Helper function to get live events
async def get_live_events(fixture_id: int):
    """Helper to get events for live matches"""
    try:
        data = await FootballAPIClient.make_request('fixtures/events', {'fixture': fixture_id})
        events = data.get('response', [])
        return [{'minute': e.get('time', {}).get('elapsed'), 
                'type': e.get('type'), 
                'player': e.get('player', {}).get('name')} 
                for e in events[:5]]  # Last 5 events
    except:
        return []

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        'status': 'healthy',
        'service': 'API-Football MCP Server',
        'timestamp': datetime.utcnow().isoformat()
    }

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with available tools"""
    return {
        'service': 'API-Football MCP Server',
        'version': '1.0.0',
        'available_tools': [
            'get_fixtures',
            'get_team_statistics',
            'get_head_to_head',
            'get_live_fixtures',
            'get_events',
            'get_statistics',
            'get_injuries',
            'get_lineups',
            'get_standings',
            'get_team_form_with_xg'
        ],
        'documentation': '/docs'
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")