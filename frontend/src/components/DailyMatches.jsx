import { useState, useCallback } from 'react'
import { useRealTimeData } from '../hooks/useRealTimeData'
import { apiClient } from '../utils/apiClient'

export default function DailyMatches() {
  const [activeTab, setActiveTab] = useState('upcoming') // upcoming, live, finished
  
  // Real-time fetching for upcoming matches
  const { data: upcomingMatches = [] } = useRealTimeData(
    useCallback(() => apiClient.getUpcomingMatches(50), []),
    2000, // Update every 2 seconds
    activeTab === 'upcoming'
  )

  // Real-time fetching for live matches
  const { data: liveMatches = [] } = useRealTimeData(
    useCallback(() => apiClient.getLiveMatches(), []),
    1000, // Update every 1 second
    activeTab === 'live'
  )

  // Real-time fetching for finished matches
  const { data: finishedMatches = [] } = useRealTimeData(
    useCallback(() => apiClient.getFinishedMatches(50), []),
    2000, // Update every 2 seconds
    activeTab === 'finished'
  )

  const renderMatchCard = (match) => {
    const home = match.home_team || match.homeTeam || 'Unknown'
    const away = match.away_team || match.awayTeam || 'Unknown'
    const timestamp = match.timestamp || match.date || new Date().toISOString()
    const status = match.status || 'pending'
    const predictions = match.predictions?.ensemble || match.predictions || {}
    const score = match.score || {}
    const homeScore = score.home || '-'
    const awayScore = score.away || '-'

    return (
      <div key={match.match_id || match.id} className="card mb-3">
        <div className="flex justify-between items-start mb-3">
          <div className="grow">
            <p className="text-xs text-gray-400 mb-1">{match.league_name || 'League'}</p>
            <p className="text-sm text-gray-300">{new Date(timestamp).toLocaleString()}</p>
          </div>
          <span className={`inline-block px-3 py-1 rounded-full text-xs font-semibold ${
            status === 'live' ? 'bg-danger-500 text-white animate-pulse' :
            status === 'finished' ? 'bg-success-500 text-white' :
            'bg-warning-500 text-white'
          }`}>
            {status.toUpperCase()}
          </span>
        </div>

        <div className="flex items-center justify-between mb-3">
          <div className="flex-1 text-center">
            <p className="font-bold">{home}</p>
            <p className="text-2xl font-bold text-primary-500">{homeScore}</p>
          </div>
          <div className="px-4 text-center">
            <p className="text-gray-400">vs</p>
          </div>
          <div className="flex-1 text-center">
            <p className="font-bold">{away}</p>
            <p className="text-2xl font-bold text-success-500">{awayScore}</p>
          </div>
        </div>

        {predictions.prediction && (
          <div className="bg-gray-900 p-3 rounded mb-3">
            <div className="flex justify-between items-center text-sm">
              <span className="text-gray-400">AI Prediction:</span>
              <span className="font-semibold text-primary-400">{predictions.prediction.replace('_', ' ')}</span>
              <span className="text-success-400">{Math.round((predictions.confidence || 0) / 100)}%</span>
            </div>
          </div>
        )}

        {/* Show actual result if match is finished */}
        {status === 'finished' && match.result && (
          <div className={`p-3 rounded text-sm text-center ${
            match.result === 'correct' ? 'bg-success-500 bg-opacity-20 text-success-300' :
            'bg-danger-500 bg-opacity-20 text-danger-300'
          }`}>
            <span className="font-semibold">
              {match.result === 'correct' ? '✅ Prediction Correct!' : '❌ Prediction Incorrect'}
            </span>
          </div>
        )}
      </div>
    )
  }

  return (
    <section className="py-16 bg-gray-900">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <h2 className="text-3xl font-bold mb-8">Daily Matches</h2>

        {/* Tabs */}
        <div className="flex gap-2 mb-8 border-b border-gray-700">
          {[
            { id: 'upcoming', label: '📅 Upcoming', count: upcomingMatches.length },
            { id: 'live', label: '🔴 Live', count: liveMatches.length },
            { id: 'finished', label: '✅ Finished', count: finishedMatches.length }
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-4 py-2 rounded-t-lg font-semibold transition-colors ${
                activeTab === tab.id
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
              }`}
            >
              {tab.label} <span className="text-xs ml-1">({tab.count})</span>
            </button>
          ))}
        </div>

        {/* Content */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {activeTab === 'upcoming' && upcomingMatches.length > 0 && upcomingMatches.map(renderMatchCard)}
          {activeTab === 'live' && liveMatches.length > 0 && liveMatches.map(renderMatchCard)}
          {activeTab === 'finished' && finishedMatches.length > 0 && finishedMatches.map(renderMatchCard)}

          {/* Empty state */}
          {(
            (activeTab === 'upcoming' && upcomingMatches.length === 0) ||
            (activeTab === 'live' && liveMatches.length === 0) ||
            (activeTab === 'finished' && finishedMatches.length === 0)
          ) && (
            <div className="col-span-full text-center py-12 text-gray-400">
              <p className="text-lg">No {activeTab} matches</p>
              <p className="text-sm">Data will appear here automatically</p>
            </div>
          )}
        </div>
      </div>
    </section>
  )
}
