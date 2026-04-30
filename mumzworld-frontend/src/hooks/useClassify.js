import { useState } from 'react'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000').replace(
  /\/$/,
  '',
)
const API_URL = `${API_BASE_URL}/classify`
const REQUEST_TIMEOUT_MS = 12000

const mockClassification = {
  category: 'delivery_issue',
  subcategory: 'delayed',
  urgency: 'critical',
  sentiment: 'pleading',
  confidence: 0.82,
  reasoning:
    'The customer reports a delayed order needed before a birthday tomorrow. The deadline makes this critical and the request is emotional but polite.',
  response_en:
    'We are very sorry your order has not arrived before your baby birthday. We are checking the shipment with our logistics team now and will prioritize an update within 2 hours. Your reference number is MW-MOCK-1001.',
  response_ar:
    'Mock Arabic response for testing. Reference number: MW-MOCK-1001.',
  route_primary: 'logistics',
  route_escalate: true,
}

export function useClassify() {
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function classify(emailText) {
    const trimmedEmail = emailText.trim()

    if (!trimmedEmail) {
      setError('Please enter a customer email first.')
      setResult(null)
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    const controller = new AbortController()
    const timeoutId = window.setTimeout(() => {
      controller.abort()
    }, REQUEST_TIMEOUT_MS)

    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        signal: controller.signal,
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email_text: trimmedEmail }),
      })

      const data = await response.json()

      if (!response.ok) {
        const detail = typeof data.detail === 'string' ? data.detail : 'API validation failed.'
        throw new Error(detail)
      }

      setResult(data)
    } catch (err) {
      const message =
        err.name === 'AbortError'
          ? 'API request timed out after 12 seconds.'
          : err.message || 'API request failed.'

      setError(`${message} Showing mock data for testing.`)
      setResult(mockClassification)
    } finally {
      window.clearTimeout(timeoutId)
      setLoading(false)
    }
  }

  function reset() {
    setResult(null)
    setError('')
    setLoading(false)
  }

  return { result, loading, error, classify, reset }
}
