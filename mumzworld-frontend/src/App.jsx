import { useState } from 'react'
import EmailInput from './components/EmailInput.jsx'
import ResultCard from './components/ResultCard.jsx'
import { useClassify } from './hooks/useClassify.js'

export default function App() {
  const [emailText, setEmailText] = useState('')
  const { classify, error, loading, reset, result } = useClassify()

  function handleInputChange(value) {
    setEmailText(value)
  }

  function handleClear() {
    setEmailText('')
    reset()
  }

  function handleSubmit() {
    classify(emailText)
  }

  return (
    <main className="min-h-screen bg-slate-50 text-slate-900">
      <header className="bg-[#1A237E] px-6 py-5 text-white shadow-lg">
        <div className="mx-auto flex max-w-7xl items-center justify-between">
          <h1 className="text-2xl font-bold tracking-tight sm:text-3xl">
            Mumzworld CS Triage
          </h1>
          <div className="h-3 w-16 rounded-full bg-[#E91E63]" />
        </div>
      </header>

      <section className="mx-auto grid max-w-7xl grid-cols-1 gap-6 px-6 py-6 lg:grid-cols-2">
        <EmailInput
          emailText={emailText}
          error={error}
          isLoading={loading}
          loading={loading}
          onChange={handleInputChange}
          onClear={handleClear}
          onSubmit={handleSubmit}
        />

        <ResultCard error={error} loading={loading} result={result} />
      </section>
    </main>
  )
}
