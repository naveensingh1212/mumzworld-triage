export default function EmailInput({
  emailText,
  loading,
  onChange,
  onSubmit,
  onClear,
}) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-4">
        <p className="text-sm font-semibold uppercase text-[#E91E63]">
          Incoming email
        </p>
        <h2 className="text-xl font-bold text-slate-900">Customer message</h2>
      </div>

      <textarea
        className="min-h-[360px] w-full resize-y rounded-lg border border-slate-300 bg-white p-4 text-slate-900 outline-none transition focus:border-[#E91E63] focus:ring-4 focus:ring-pink-100"
        disabled={loading}
        onChange={(event) => onChange(event.target.value)}
        placeholder="Paste customer email here..."
        value={emailText}
      />

      <div className="mt-4 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        <button
          className="rounded-lg border border-[#E91E63] px-5 py-2.5 font-semibold text-[#E91E63] transition hover:bg-pink-50 disabled:cursor-not-allowed disabled:opacity-60"
          disabled={loading}
          onClick={onClear}
          type="button"
        >
          Clear
        </button>

        <button
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-[#E91E63] px-5 py-2.5 font-semibold text-white transition hover:bg-[#c2185b] disabled:cursor-not-allowed disabled:opacity-70"
          disabled={loading}
          onClick={onSubmit}
          type="button"
        >
          {loading ? (
            <span className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
          ) : null}
          <span>{loading ? 'Classifying...' : 'Classify Email'}</span>
        </button>
      </div>
    </section>
  )
}
