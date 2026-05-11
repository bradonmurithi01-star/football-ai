export default function PredictionTable({ predictions = [] }) {
  const getStatusBadge = (status) => {
    switch(status?.toLowerCase()) {
      case 'finished': return 'badge-success';
      case 'pending':
      case 'scheduled': return 'badge-warning';
      case 'live': return 'badge-danger';
      default: return 'badge-info';
    }
  };

  return (
    <div className="card overflow-hidden">
      <h2 className="text-white mb-4">Recent Predictions</h2>
      
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-700">
              <th className="px-4 py-3 text-left text-sm font-semibold text-gray-300">Match</th>
              <th className="px-4 py-3 text-left text-sm font-semibold text-gray-300">Prediction</th>
              <th className="px-4 py-3 text-left text-sm font-semibold text-gray-300">Confidence</th>
              <th className="px-4 py-3 text-left text-sm font-semibold text-gray-300">Status</th>
              <th className="px-4 py-3 text-left text-sm font-semibold text-gray-300">Action</th>
            </tr>
          </thead>
          <tbody>
            {predictions.length === 0 ? (
              <tr>
                <td colSpan="5" className="px-4 py-8 text-center text-gray-400">
                  No predictions available
                </td>
              </tr>
            ) : (
              predictions.map((pred) => {
                // Handle different data formats
                const home = pred.home_team || pred.homeTeam || 'Unknown';
                const away = pred.away_team || pred.awayTeam || 'Unknown';
                const predictions_data = pred.predictions?.ensemble || pred.predictions || {};
                const confidence = (predictions_data.confidence || 0) / 100;
                const prediction = predictions_data.prediction || 'UNKNOWN';
                const timestamp = pred.timestamp || pred.date || new Date().toISOString();
                const status = pred.status || 'pending';
                const matchId = pred.match_id || pred.id;

                return (
                  <tr key={matchId} className="border-b border-gray-700 hover:bg-gray-700 hover:bg-opacity-50 transition-colors">
                    <td className="px-4 py-3">
                      <div>
                        <p className="font-semibold">{home} vs {away}</p>
                        <p className="text-xs text-gray-400">
                          {new Date(timestamp).toLocaleDateString()} {new Date(timestamp).toLocaleTimeString()}
                        </p>
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      <span className="font-semibold">{prediction.replace('_', ' ')}</span>
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex items-center space-x-2">
                        <div className="w-16 bg-gray-700 rounded-full h-2">
                          <div
                            className="bg-primary-500 h-2 rounded-full"
                            style={{ width: `${Math.min(confidence * 100, 100)}%` }}
                          ></div>
                        </div>
                        <span className="text-sm">{Math.round(confidence * 100)}%</span>
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      <span className={`badge ${getStatusBadge(status)}`}>
                        {status.charAt(0).toUpperCase() + status.slice(1)}
                      </span>
                    </td>
                    <td className="px-4 py-3">
                      <button className="btn-outline text-xs px-2 py-1">View</button>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
