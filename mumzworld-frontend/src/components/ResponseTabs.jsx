import { useState } from 'react'

export default function ResponseTabs({ responseEn, responseAr }) {
  const [activeTab, setActiveTab] = useState('en')
  const [copied, setCopied] = useState(false)

  const activeResponse = activeTab === 'ar' ? responseAr : responseEn

  async function handleCopy() {
    if (!activeResponse) return

    try {
      await navigator.clipboard.writeText(activeResponse)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 1800)
    } catch {
      setCopied(false)
    }
  }

  return (
    <div className="rounded-lg border border-slate-200 bg-white">
      <div className="flex flex-col gap-3 border-b border-slate-200 p-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex rounded-lg bg-slate-100 p-1">
          <button
            className={`rounded-md px-4 py-2 text-sm font-bold transition ${
              activeTab === 'en'
                ? 'bg-white text-[#1A237E] shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
            }`}
            onClick={() => {
              setActiveTab('en')
              setCopied(false)
            }}
            type="button"
          >
            English
          </button>
          <button
            className={`rounded-md px-4 py-2 text-sm font-bold transition ${
              activeTab === 'ar'
                ? 'bg-white text-[#1A237E] shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
            }`}
            onClick={() => {
              setActiveTab('ar')
              setCopied(false)
            }}
            type="button"
          >
            العربية
          </button>
        </div>

        <button
          className="rounded-lg bg-[#E91E63] px-4 py-2 text-sm font-bold text-white transition hover:bg-[#c2185b] disabled:cursor-not-allowed disabled:opacity-60"
          disabled={!activeResponse}
          onClick={handleCopy}
          type="button"
        >
          Copy
        </button>
      </div>

      <div className="p-4">
        {copied ? (
          <p className="mb-3 rounded-lg bg-green-50 px-3 py-2 text-sm font-semibold text-green-700">
            Copied to clipboard
          </p>
        ) : null}

        <p
          className={`min-h-[130px] whitespace-pre-wrap leading-7 text-slate-700 ${
            activeTab === 'ar' ? 'text-right' : ''
          }`}
          dir={activeTab === 'ar' ? 'rtl' : 'ltr'}
        >
          {activeResponse || 'No response generated.'}
        </p>
      </div>
    </div>
  )
}
