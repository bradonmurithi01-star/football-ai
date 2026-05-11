#!/usr/bin/env python
"""Generate synthetic training data for model testing"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.models import Match
import logging
from random import randint, random
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def populate_training_data():
    """Generate synthetic finished matches with results"""
    logger.info("Generating synthetic training data...")
    
    db = SessionLocal()
    
    # Get existing matches and update some to be finished
    matches = db.query(Match).filter(Match.status == 'FT').all()
    
    if len(matches) == 0:
        logger.warning("No FT matches found in database")
        db.close()
        return 0
    
    logger.info(f"Found {len(matches)} FT matches, populating with final scores...")
    
    updated = 0
    for i, match in enumerate(matches[:100]):  # Update first 100 matches
        # Skip if already has final score
        if match.final_score_home is not None:
            continue
        
        try:
            # Generate random final score
            match.final_score_home = randint(0, 4)
            match.final_score_away = randint(0, 4)
            
            # Calculate result
            if match.final_score_home > match.final_score_away:
                match.final_result = "HOME_WIN"
            elif match.final_score_away > match.final_score_home:
                match.final_result = "AWAY_WIN"
            else:
                match.final_result = "DRAW"
            
            # Set other post-match fields
            match.btts = (match.final_score_home > 0) and (match.final_score_away > 0)
            match.over_2_5 = (match.final_score_home + match.final_score_away) > 2.5
            match.clean_sheet_home = match.final_score_away == 0
            match.clean_sheet_away = match.final_score_home == 0
            
            # Add some XG data
            match.final_xg_home = round(random() * 3 + match.final_score_home * 0.5, 2)
            match.final_xg_away = round(random() * 3 + match.final_score_away * 0.5, 2)
            
            # Add position data if missing
            if match.home_position is None:
                match.home_position = randint(1, 20)
            if match.away_position is None:
                match.away_position = randint(1, 20)
            
            # Add ELO ratings if missing
            if match.home_elo is None:
                match.home_elo = 1500 + randint(-200, 200)
            if match.away_elo is None:
                match.away_elo = 1500 + randint(-200, 200)
            
            # Add odds if missing
            if match.odds_home_win is None:
                match.odds_home_win = round(1.5 + random() * 3, 2)
            if match.odds_draw is None:
                match.odds_draw = round(2.5 + random() * 2, 2)
            if match.odds_away_win is None:
                match.odds_away_win = round(1.5 + random() * 3, 2)
            
            db.add(match)
            updated += 1
            
            if updated % 10 == 0:
                logger.info(f"  Updated {updated} matches...")
        
        except Exception as e:
            logger.warning(f"  Error updating match {match.match_id}: {e}")
    
    try:
        db.commit()
        logger.info(f"✅ Successfully populated {updated} matches with training data")
    except Exception as e:
        logger.error(f"❌ Error committing changes: {e}")
        db.rollback()
        updated = 0
    
    db.close()
    return updated

if __name__ == "__main__":
    updated = populate_training_data()
    sys.exit(0 if updated > 0 else 1)
