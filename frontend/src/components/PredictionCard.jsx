export default function PredictionCard({ match }) {
  if (!match) return null;

  // Handle different data formats from API
  const homeTeam = match.home_team || match.homeTeam || 'Unknown';
  const awayTeam = match.away_team || match.awayTeam || 'Unknown';
  const status = match.status || 'Pending';
  const league = match.league_name || match.league || 'League';
  const timestamp = match.timestamp || match.date || new Date().toISOString();
  
  // Get prediction data from API response
  const predictions = match.predictions?.ensemble || match.predictions || {};
  const probabilities = predictions.probabilities || { home: 0, draw: 0, away: 0 };
  const prediction = predictions.prediction || 'UNKNOWN';
  const confidence = (predictions.confidence || 0) / 100;
  
  // Get recommended bet
  const recommendedBet = match.recommended_bet || {};
  const action = recommendedBet.action || 'AVOID';
  
  // Format odds or use probabilities as fallback
  const homeOdds = match.homeOdds || (probabilities.home > 0 ? (100 / (probabilities.home * 100)).toFixed(2) : 'N/A');
  const drawOdds = match.drawOdds || (probabilities.draw > 0 ? (100 / (probabilities.draw * 100)).toFixed(2) : 'N/A');
  const awayOdds = match.awayOdds || (probabilities.away > 0 ? (100 / (probabilities.away * 100)).toFixed(2) : 'N/A');
  
  const getPredictionColor = (pred) => {
    switch(pred) {
      case 'HOME_WIN': return 'text-primary-500';
      case 'DRAW': return 'text-warning-500';
      case 'AWAY_WIN': return 'text-success-500';
      default: return 'text-gray-400';
    }
  };

  const getActionColor = (act) => {
    return act === 'BET' ? 'badge-success' : 'badge-danger';
  };

  return (
    <div className="card">
      <div className="flex justify-between items-start mb-4">
        <div>
          <h3 className="text-lg font-semibold mb-2">{league}</h3>
          <p className="text-gray-400 text-sm">
            {new Date(timestamp).toLocaleDateString()} {new Date(timestamp).toLocaleTimeString()}
          </p>
        </div>
        <span className="badge-info">{status}</span>
      </div>

      <div className="flex items-center justify-between my-6">
        <div className="text-center flex-1">
          <p className="font-bold text-xl mb-1">{homeTeam}</p>
          <p className="text-2xl font-bold text-primary-500">{homeOdds}</p>
        </div>

        <div className="flex-1 text-center px-4">
          <p className="text-gray-400 text-sm mb-2">vs</p>
          <p className="text-2xl font-bold text-warning-500">{drawOdds}</p>
          <p className="text-gray-400 text-xs mt-1">Draw</p>
        </div>

        <div className="text-center flex-1">
          <p className="font-bold text-xl mb-1">{awayTeam}</p>
          <p className="text-2xl font-bold text-success-500">{awayOdds}</p>
        </div>
      </div>

      <div className="bg-gray-900 p-4 rounded-lg mb-4">
        <p className="text-sm text-gray-400 mb-2">AI Prediction</p>
        <div className="flex justify-between items-center">
          <span className={`text-lg font-semibold ${getPredictionColor(prediction)}`}>
            {prediction.replace('_', ' ')}
          </span>
          <span className={`${getActionColor(action)}`}>
            {Math.round(confidence * 100)}% Confidence
          </span>
        </div>
        <div className="mt-3 text-xs text-gray-400">
          <p>Home: {Math.round(probabilities.home * 100)}% | Draw: {Math.round(probabilities.draw * 100)}% | Away: {Math.round(probabilities.away * 100)}%</p>
        </div>
      </div>

      <button className="btn-primary w-full">
        {action === 'BET' ? '🎯 Place Bet' : '⏸️ Hold'}
      </button>
    </div>
  );
}


