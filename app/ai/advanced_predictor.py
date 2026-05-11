"""Advanced Football Match Predictor with Expert Rules"""

import logging
from datetime import datetime
from typing import Dict, Any, Tuple, Optional
from app.database import SessionLocal
from app.models import Match, Team, LiveSnapshot, MatchEvent
from sqlalchemy import func, and_

logger = logging.getLogger(__name__)

class AdvancedPredictor:
    """Football match predictor using expert rules and analytics"""
    
    def __init__(self):
        self.min_matches_for_form = 5
        self.rotation_threshold = 20  # 20% rotation triggers warning
        self.confidence_threshold = 0.65
    
    def get_team_stats(self, team_id: int, league_id: int, db) -> Dict:
        """Get comprehensive team statistics"""
        
        # Get team info
        team = db.query(Team).filter(Team.team_id == team_id).first()
        
        # Get recent matches (last 5 home/away)
        if 'home' in str(team_id):
            recent_matches = db.query(Match).filter(
                Match.home_team_id == team_id,
                Match.status == 'finished'
            ).order_by(Match.kickoff.desc()).limit(5).all()
        else:
            recent_matches = db.query(Match).filter(
                Match.away_team_id == team_id,
                Match.status == 'finished'
            ).order_by(Match.kickoff.desc()).limit(5).all()
        
        # Calculate form
        form = []
        goals_scored = 0
        goals_conceded = 0
        
        for match in recent_matches:
            if match.home_team_id == team_id:
                goals = match.final_score_home or 0
                conceded = match.final_score_away or 0
                if goals > conceded:
                    form.append('W')
                elif goals < conceded:
                    form.append('L')
                else:
                    form.append('D')
            else:
                goals = match.final_score_away or 0
                conceded = match.final_score_home or 0
                if goals > conceded:
                    form.append('W')
                elif goals < conceded:
                    form.append('L')
                else:
                    form.append('D')
            
            goals_scored += goals
            goals_conceded += conceded
        
        form_string = ''.join(form[:5])
        form_points = sum([3 if r == 'W' else 1 if r == 'D' else 0 for r in form[:5]])
        
        return {
            'team_id': team_id,
            'name': team.name if team else f"Team_{team_id}",
            'form': form_string,
            'form_points': form_points,
            'avg_goals_scored': goals_scored / 5 if recent_matches else 1.5,
            'avg_goals_conceded': goals_conceded / 5 if recent_matches else 1.5,
            'recent_matches': len(recent_matches)
        }
    
    def get_h2h_stats(self, home_id: int, away_id: int, db) -> Dict:
        """Get head-to-head statistics"""
        
        h2h_matches = db.query(Match).filter(
            and_(
                ((Match.home_team_id == home_id) & (Match.away_team_id == away_id)) |
                ((Match.home_team_id == away_id) & (Match.away_team_id == home_id))
            ),
            Match.status == 'finished'
        ).order_by(Match.kickoff.desc()).limit(5).all()
        
        home_wins = 0
        away_wins = 0
        draws = 0
        total_goals = 0
        
        for match in h2h_matches:
            if match.home_team_id == home_id:
                if match.final_score_home > match.final_score_away:
                    home_wins += 1
                elif match.final_score_home < match.final_score_away:
                    away_wins += 1
                else:
                    draws += 1
                total_goals += (match.final_score_home or 0) + (match.final_score_away or 0)
            else:
                if match.final_score_away > match.final_score_home:
                    home_wins += 1
                elif match.final_score_away < match.final_score_home:
                    away_wins += 1
                else:
                    draws += 1
                total_goals += (match.final_score_home or 0) + (match.final_score_away or 0)
        
        return {
            'total_matches': len(h2h_matches),
            'home_wins': home_wins,
            'away_wins': away_wins,
            'draws': draws,
            'avg_goals': total_goals / len(h2h_matches) if h2h_matches else 2.5
        }
    
    def analyze_team_strength(self, home_stats: Dict, away_stats: Dict) -> Tuple[str, float]:
        """Compare team strength using standings + form"""
        
        # Calculate strength score (lower is better)
        home_score = (20 - home_stats.get('position', 10)) + (15 - home_stats.get('form_points', 7.5))
        away_score = (20 - away_stats.get('position', 10)) + (15 - away_stats.get('form_points', 7.5))
        
        if home_score > away_score + 5:
            return 'HOME_STRONG', (home_score - away_score) / 20
        elif away_score > home_score + 5:
            return 'AWAY_STRONG', (away_score - home_score) / 20
        else:
            return 'BALANCED', abs(home_score - away_score) / 20
    
    def analyze_scoring_patterns(self, home_stats: Dict, away_stats: Dict) -> Dict:
        """Evaluate attacking vs defensive balance"""
        
        home_attacks = home_stats['avg_goals_scored'] > 1.5
        home_concedes = home_stats['avg_goals_conceded'] > 1.2
        away_attacks = away_stats['avg_goals_scored'] > 1.5
        away_concedes = away_stats['avg_goals_conceded'] > 1.2
        
        btts_likely = (home_attacks and away_concedes) or (away_attacks and home_concedes)
        over_15_likely = (home_attacks or away_attacks) or (home_concedes or away_concedes)
        
        return {
            'btts_likely': btts_likely,
            'over_15_likely': over_15_likely,
            'home_attacks': home_attacks,
            'away_attacks': away_attacks,
            'home_leaky': home_concedes,
            'away_leaky': away_concedes
        }
    
    def check_missing_players(self, match_id: int, db) -> Dict:
        """Check for missing key players"""
        
        # For now, return default values
        # In production, you would fetch from injuries table
        return {
            'home_missing': 0,
            'away_missing': 0,
            'home_rotation': 0,
            'away_rotation': 0
        }
    
    def make_prediction(self, match: Match, db) -> Dict:
        """Make prediction using expert rules"""
        
        # Get all necessary data
        home_stats = self.get_team_stats(match.home_team_id, match.league_id, db)
        away_stats = self.get_team_stats(match.away_team_id, match.league_id, db)
        h2h_stats = self.get_h2h_stats(match.home_team_id, match.away_team_id, db)
        missing = self.check_missing_players(match.match_id, db)
        scoring = self.analyze_scoring_patterns(home_stats, away_stats)
        strength, strength_diff = self.analyze_team_strength(home_stats, away_stats)
        
        # Decision logic
        prediction = {}
        confidence = 0.5
        reasons = []
        
        # Check rotation
        high_rotation = missing['home_rotation'] > self.rotation_threshold or missing['away_rotation'] > self.rotation_threshold
        
        # Check for 1X2 prediction
        if strength in ['HOME_STRONG', 'AWAY_STRONG'] and not high_rotation and strength_diff > 0.3:
            if strength == 'HOME_STRONG':
                prediction['1X2'] = '1'
                confidence = 0.6 + strength_diff * 0.3
                reasons.append(f"Strong home team dominance (strength diff: {strength_diff:.2f})")
            else:
                prediction['1X2'] = '2'
                confidence = 0.6 + strength_diff * 0.3
                reasons.append(f"Strong away team dominance (strength diff: {strength_diff:.2f})")
        else:
            prediction['1X2'] = 'X'
            confidence = 0.4
            reasons.append("Balanced matchup or high rotation - recommending draw")
        
        # Goals predictions
        if scoring['over_15_likely']:
            prediction['over_1_5'] = 'YES'
            reasons.append(f"High scoring potential: Home({home_stats['avg_goals_scored']:.1f}) vs Away({away_stats['avg_goals_scored']:.1f})")
        else:
            prediction['over_1_5'] = 'NO'
        
        if scoring['btts_likely']:
            prediction['btts'] = 'YES'
            reasons.append("Both teams likely to score based on attacking/defensive patterns")
        else:
            prediction['btts'] = 'NO'
        
        # Adjust confidence based on missing players
        if missing['home_missing'] > 0:
            confidence *= 0.8
            reasons.append(f"Home missing {missing['home_missing']} key players")
        if missing['away_missing'] > 0:
            confidence *= 0.8
            reasons.append(f"Away missing {missing['away_missing']} key players")
        
        # Adjust confidence based on form
        if home_stats['form_points'] > 12:
            confidence *= 1.1
            reasons.append(f"Home team in excellent form ({home_stats['form']})")
        if away_stats['form_points'] > 12:
            confidence *= 1.1
            reasons.append(f"Away team in excellent form ({away_stats['form']})")
        
        # Cap confidence
        confidence = min(confidence, 0.95)
        
        return {
            'prediction': prediction,
            'confidence': round(confidence, 2),
            'reasons': reasons,
            'analysis': {
                'home_form': home_stats['form'],
                'home_form_points': home_stats['form_points'],
                'away_form': away_stats['form'],
                'away_form_points': away_stats['form_points'],
                'home_avg_goals': round(home_stats['avg_goals_scored'], 2),
                'away_avg_goals': round(away_stats['avg_goals_scored'], 2),
                'h2h_home_wins': h2h_stats['home_wins'],
                'h2h_away_wins': h2h_stats['away_wins'],
                'h2h_draws': h2h_stats['draws'],
                'h2h_avg_goals': round(h2h_stats['avg_goals'], 2),
                'strength_assessment': strength,
                'scoring_pattern': scoring
            }
        }

# Singleton
predictor = AdvancedPredictor()