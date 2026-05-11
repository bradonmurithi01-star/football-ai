import { useEffect, useState, useRef } from 'react'

/**
 * Custom hook for real-time data polling
 * Fetches data at specified intervals
 */
export const useRealTimeData = (fetchFn, interval = 1000, enabled = true) => {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const intervalRef = useRef(null)

  useEffect(() => {
    if (!enabled) return

    // Fetch immediately
    const executeQuery = async () => {
      setLoading(true)
      try {
        const result = await fetchFn()
        setData(result)
        setError(null)
      } catch (err) {
        console.error('Real-time fetch error:', err)
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }

    executeQuery()

    // Set up interval for polling
    intervalRef.current = setInterval(executeQuery, interval)

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current)
      }
    }
  }, [fetchFn, interval, enabled])

  return { data, loading, error }
}
