import { useCallback, useMemo } from 'react'
import Header from './components/Header'
import Footer from './components/Footer'
import StatCard from './components/StatCard'
import PredictionCard from './components/PredictionCard'
import PredictionTable from './components/PredictionTable'
import DailyMatches from './components/DailyMatches'
import { apiClient } from './utils/apiClient'
import { useRealTimeData } from './hooks/useRealTimeData'

function App() {
  // Fetch accuracy stats every 5 seconds
  const { data: accuracyData } = useRealTimeData(
    useCallback(() => apiClient.getPredictionAccuracy(), []),
    5000 // Update every 5 seconds
  )

  // Fetch predictions every second
  const { data: predictions = [] } = useRealTimeData(
    useCallback(() => apiClient.getTopPredictions(), []),
    1000 // Update every second
  )

  // Compute stats from real-time data (avoids setState in effect warning)
  const stats = useMemo(() => ({
    accuracy: accuracyData?.overall_accuracy || 0,
    totalPredictions: accuracyData?.total_predictions || 0,
    winRate: accuracyData?.win_rate || 0,
    todayMatches: predictions.length || 0
  }), [accuracyData, predictions.length])

  return (
    <div className="min-h-screen bg-gray-900 flex flex-col">
      <Header />
      
      <main className="grow">
        {/* Hero Section */}
        <section className="bg-linear-to-r from-primary-900 via-gray-900 to-secondary-900 py-20">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center">
              <h1 className="text-5xl font-bold mb-4 bg-linear-to-r from-primary-400 to-secondary-400 bg-clip-text text-transparent">
                AI-Powered Football Predictions
              </h1>
              <p className="text-xl text-gray-300 mb-8 max-w-2xl mx-auto">
                Leverage advanced machine learning models to get highly accurate predictions for football matches. Win more, lose less.
              </p>
              <div className="flex justify-center gap-4">
                <button className="btn-primary">Get Started</button>
                <button className="btn-outline">Learn More</button>
              </div>
            </div>
          </div>
        </section>

        {/* Stats Section */}
        <section className="py-16 bg-gray-900">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold text-center mb-12">Our Track Record</h2>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <StatCard
                icon={<svg className="w-6 h-6 text-primary-500" fill="currentColor" viewBox="0 0 20 20"><path d="M2 11a1 1 0 011-1h2a1 1 0 011 1v5a1 1 0 01-1 1H3a1 1 0 01-1-1v-5zM8 7a1 1 0 011-1h2a1 1 0 011 1v9a1 1 0 01-1 1H9a1 1 0 01-1-1V7zM14 4a1 1 0 011-1h2a1 1 0 011 1v12a1 1 0 01-1 1h-2a1 1 0 01-1-1V4z"/></svg>}
                label="Accuracy Rate"
                value={`${stats.accuracy}%`}
                trend="+2.3%"
                trendUp={true}
              />
              <StatCard
                icon={<svg className="w-6 h-6 text-success-500" fill="currentColor" viewBox="0 0 20 20"><path d="M10 18a8 8 0 100-16 8 8 0 000 16z"/></svg>}
                label="Total Predictions"
                value={stats.totalPredictions}
                trend="+12"
                trendUp={true}
              />
              <StatCard
                icon={<svg className="w-6 h-6 text-warning-500" fill="currentColor" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/></svg>}
                label="Win Rate"
                value={`${stats.winRate}%`}
                trend="+1.5%"
                trendUp={true}
              />
              <StatCard
                icon={<svg className="w-6 h-6 text-danger-500" fill="currentColor" viewBox="0 0 20 20"><path d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v2h16V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a2 2 0 012-2h8a2 2 0 012 2v8a2 2 0 01-2 2H8a2 2 0 01-2-2V7z"/></svg>}
                label="Today's Matches"
                value={stats.todayMatches}
                trend="+3"
                trendUp={true}
              />
            </div>
          </div>
        </section>

        {/* Predictions Section */}
        <section className="py-16 bg-gray-800">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <h2 className="text-3xl font-bold mb-12">🎯 Top Predictions</h2>
            {predictions.length > 0 && (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
                {predictions.slice(0, 3).map((pred) => (
                  <PredictionCard key={pred.match_id || pred.id} match={pred} />
                ))}
              </div>
            )}
            {predictions.length === 0 && (
              <div className="text-center text-gray-400 py-8">
                <p>⏳ Loading predictions...</p>
                <p className="text-sm">Data updates every second</p>
              </div>
            )}
          </div>
        </section>

        {/* Daily Matches with Real-time Updates */}
        <DailyMatches />

        {/* Table Section */}
        <section className="py-16 bg-gray-900">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <PredictionTable predictions={predictions} />
          </div>
        </section>

        {/* CTA Section */}
        <section className="bg-linear-to-r from-primary-600 to-secondary-600 py-16">
          <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
            <h2 className="text-3xl font-bold mb-4">Ready to Win Big?</h2>
            <p className="text-lg text-gray-100 mb-8">
              Join thousands of successful bettors and start using AI-powered predictions today.
            </p>
            <button className="bg-white text-primary-600 font-bold py-3 px-8 rounded-lg hover:bg-gray-100 transition-colors">
              Start Your Free Trial
            </button>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  )
}

export default App
