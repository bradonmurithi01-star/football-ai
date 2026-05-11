// API client for communicating with the Football AI backend
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

export const apiClient = {
  // Get all predictions
  getPredictions: async (limit = 20) => {
    const response = await fetch(`${API_BASE_URL}/matches/predictions?limit=${limit}`)
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    return response.json()
  },

  // Get prediction for a specific match
  getPrediction: async (matchId) => {
    const response = await fetch(`${API_BASE_URL}/matches/predictions/${matchId}`)
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    return response.json()
  },

  // Get upcoming matches
  getUpcomingMatches: async (limit = 50) => {
    const response = await fetch(`${API_BASE_URL}/matches/upcoming?limit=${limit}`)
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    return response.json()
  },

  // Get live matches
  getLiveMatches: async () => {
    const response = await fetch(`${API_BASE_URL}/matches/live`)
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    return response.json()
  },

  // Get finished matches
  getFinishedMatches: async (limit = 50) => {
    const response = await fetch(`${API_BASE_URL}/matches/finished?limit=${limit}`)
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    return response.json()
  },

  // Get prediction accuracy
  getPredictionAccuracy: async () => {
    const response = await fetch(`${API_BASE_URL}/matches/predictions/accuracy`)
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    return response.json()
  },

  // Send prediction via SMS
  sendPredictionSMS: async (phoneNumber, matchId) => {
    const response = await fetch(`${API_BASE_URL}/predictions/send-sms`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        phone_number: phoneNumber,
        match_id: matchId,
      }),
    })
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    return response.json()
  },
}
