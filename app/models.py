"""Complete database models for Football AI Prediction System"""

from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, ForeignKey, JSON, Text, UniqueConstraint, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

Base = declarative_base()

# 1. Reference tables (static)
class Team(Base):
    __tablename__ = "teams"
    team_id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    elo_rating = Column(Float, default=1500.0)
    country = Column(String)
    founded = Column(Integer)
    stadium = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class Player(Base):
    __tablename__ = "players"
    player_id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    team_id = Column(Integer, ForeignKey("teams.team_id"))
    position = Column(String)
    market_value = Column(Float)
    is_key_player = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Venue(Base):
    __tablename__ = "venues"
    venue_id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    city = Column(String)
    pitch_type = Column(String)
    capacity = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

class Referee(Base):
    __tablename__ = "referees"
    referee_id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    avg_cards_per_game = Column(Float, default=0.0)
    avg_fouls_per_game = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

# 2. Main match table (pre + post data)
class Match(Base):
    __tablename__ = "matches"
    match_id = Column(Integer, primary_key=True)
    kickoff = Column(DateTime(timezone=True), nullable=False)
    league_id = Column(Integer, nullable=False)
    season = Column(String, nullable=False)
    round = Column(Integer)
    home_team_id = Column(Integer, ForeignKey("teams.team_id"))
    away_team_id = Column(Integer, ForeignKey("teams.team_id"))
    venue_id = Column(Integer, ForeignKey("venues.venue_id"))
    referee_id = Column(Integer, ForeignKey("referees.referee_id"))
    is_neutral = Column(Boolean, default=False)
    
    # Pre-match MCPs
    home_position = Column(Integer)
    away_position = Column(Integer)
    home_points_last_5 = Column(Integer)
    away_points_last_5 = Column(Integer)
    home_xg_last_5 = Column(Float)
    away_xg_last_5 = Column(Float)
    home_elo = Column(Float)
    away_elo = Column(Float)
    
    # H2H statistics
    h2h_home_wins_last_5 = Column(Integer, default=0)
    h2h_draws_last_5 = Column(Integer, default=0)
    h2h_avg_goals = Column(Float, default=0.0)
    
    # Betting odds
    odds_home_win = Column(Float)
    odds_draw = Column(Float)
    odds_away_win = Column(Float)
    odds_over_2_5 = Column(Float)
    odds_btts_yes = Column(Float)
    
    # Contextual factors
    days_rest_home = Column(Integer)
    days_rest_away = Column(Integer)
    derby_flag = Column(Boolean, default=False)
    
    # Lineups & Injuries
    home_xi_player_ids = Column(JSONB)
    away_xi_player_ids = Column(JSONB)
    missing_key_players_flag = Column(Boolean, default=False)
    
    # Derived features
    form_diff = Column(Float)
    xg_diff = Column(Float)
    rest_diff = Column(Integer)
    elo_diff = Column(Float)
    
    # Post-match ground truth
    final_score_home = Column(Integer)
    final_score_away = Column(Integer)
    final_xg_home = Column(Float)
    final_xg_away = Column(Float)
    btts = Column(Boolean)
    over_2_5 = Column(Boolean)
    clean_sheet_home = Column(Boolean)
    clean_sheet_away = Column(Boolean)
    final_result = Column(String)
    
    status = Column(String, default='scheduled')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # FIX: Added relationship to PredictionHistory
    prediction_history = relationship("PredictionHistory", back_populates="match")

# 3. Match Data table (for storing API responses)
class MatchData(Base):
    __tablename__ = "match_data"
    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.match_id"))
    data_type = Column(String)  # pre_match, live_snapshot, post_match
    data = Column(JSON)
    collected_at = Column(DateTime, default=datetime.utcnow)

# 4. Live snapshots (real-time)
class LiveSnapshot(Base):
    __tablename__ = "live_snapshots"
    snapshot_id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.match_id", ondelete="CASCADE"))
    snapshot_time = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    current_minute = Column(Integer, nullable=False)
    stoppage_time = Column(Integer, default=0)
    current_score_home = Column(Integer, default=0)
    current_score_away = Column(Integer, default=0)
    xg_home_so_far = Column(Float, default=0.0)
    xg_away_so_far = Column(Float, default=0.0)
    possession_home = Column(Float, default=50.0)
    possession_away = Column(Float, default=50.0)
    shots_on_target_home = Column(Integer, default=0)
    shots_on_target_away = Column(Integer, default=0)
    corners_home = Column(Integer, default=0)
    corners_away = Column(Integer, default=0)
    yellow_cards_home = Column(Integer, default=0)
    yellow_cards_away = Column(Integer, default=0)
    red_cards_home = Column(Integer, default=0)
    red_cards_away = Column(Integer, default=0)
    big_chances_home = Column(Integer, default=0)
    big_chances_away = Column(Integer, default=0)
    subs_made_home = Column(Integer, default=0)
    subs_made_away = Column(Integer, default=0)
    raw_data = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)

# 5. Event log
class MatchEvent(Base):
    __tablename__ = "match_events"
    event_id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.match_id"))
    snapshot_id = Column(Integer, ForeignKey("live_snapshots.snapshot_id"), nullable=True)
    event_type = Column(String, nullable=False)
    minute = Column(Integer, nullable=False)
    extra_minute = Column(Integer)
    team_id = Column(Integer, ForeignKey("teams.team_id"))
    player_id = Column(Integer, ForeignKey("players.player_id"), nullable=True)
    player_name = Column(String)
    detail = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)

# 6. Model predictions
class ModelPrediction(Base):
    __tablename__ = "model_predictions"
    pred_id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.match_id"))
    snapshot_id = Column(Integer, ForeignKey("live_snapshots.snapshot_id"), nullable=True)
    model_version = Column(String, nullable=False)
    prediction_timestamp = Column(DateTime(timezone=True), default=datetime.utcnow)
    pred_home_win_prob = Column(Float)
    pred_draw_prob = Column(Float)
    pred_away_win_prob = Column(Float)
    pred_home_goals = Column(Float)
    pred_away_goals = Column(Float)
    confidence_score = Column(Float)
    input_features = Column(JSONB)
    model_type = Column(String)
    brier_score = Column(Float)
    log_loss = Column(Float)
    actual_outcome = Column(String)
    was_correct = Column(Boolean)
    created_at = Column(DateTime, default=datetime.utcnow)

# 7. Historical form cache
class TeamFormCache(Base):
    __tablename__ = "team_form_cache"
    cache_id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey("teams.team_id"))
    as_of_date = Column(Date, nullable=False)
    position = Column(Integer)
    points_last_5 = Column(Integer)
    xg_last_5 = Column(Float)
    goals_scored_last_5 = Column(Integer)
    goals_conceded_last_5 = Column(Integer)
    home_away_flag = Column(String)
    form_string = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint('team_id', 'as_of_date', 'home_away_flag', name='unique_form_cache'),
    )

# 8. Failed tasks for dead letter queue
class FailedTask(Base):
    __tablename__ = "failed_tasks"
    id = Column(Integer, primary_key=True)
    task_id = Column(String, index=True)
    task_name = Column(String)
    exception = Column(String)
    args = Column(String)
    kwargs = Column(String)
    traceback = Column(String, nullable=True)
    failed_at = Column(DateTime, default=datetime.utcnow)

# 9. Prediction History
class PredictionHistory(Base):
    __tablename__ = 'prediction_history'
    
    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey('matches.match_id'), nullable=False)
    model_name = Column(String(50), nullable=False)
    predicted_outcome = Column(String(20), nullable=False)
    confidence = Column(Float, nullable=False)
    probabilities_home = Column(Float)
    probabilities_draw = Column(Float)
    probabilities_away = Column(Float)
    was_correct = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    match = relationship("Match", back_populates="prediction_history")
    
    def __repr__(self):
        return f"<PredictionHistory(match_id={self.match_id}, model={self.model_name}, outcome={self.predicted_outcome})>"