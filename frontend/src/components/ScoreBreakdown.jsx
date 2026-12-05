/**
 * ScoreBreakdown — U6
 * Shows the brand consistency score with an ALWAYS-VISIBLE experimental label.
 * Never hide or soften the experimental label.
 */
export default function ScoreBreakdown({ score }) {
  const { total, dimensions = [] } = score

  return (
    <div className="p-5 bg-surface-muted/60" data-testid="score-breakdown">
      {/* Header */}
      <div className="flex flex-wrap items-center gap-3 mb-3">
        <div className="tabular-nums">
          <span className="text-2xl font-bold text-ink">{total}</span>
          <span className="text-ink-muted text-sm"> / 100</span>
        </div>
        {/* Experimental badge — ALWAYS shown, never hidden */}
        <span
          className="inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded-full bg-warning-bg text-warning border border-warning-border"
          data-testid="experimental-label"
        >
          <span className="w-1.5 h-1.5 rounded-full bg-warning shrink-0" aria-hidden="true" />
          Experimental — not validated
        </span>
      </div>

      {/* Info text */}
      <p className="text-xs text-ink-secondary mb-4 leading-relaxed max-w-lg">
        Preliminary rubric score. It checks DeepDraft&apos;s rules and similarity to your example posts.
        It has <strong className="text-ink font-semibold">not yet been validated against human judgement</strong>.
      </p>

      {/* Dimension bars */}
      <div className="space-y-3">
        {dimensions.map((dim) => {
          const pct = dim.max > 0 ? (dim.score / dim.max) * 100 : 0
          const barColor =
            pct >= 80 ? 'bg-emerald-600' : pct >= 50 ? 'bg-amber-600' : 'bg-danger'
          return (
            <div key={dim.name}>
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs text-ink font-medium capitalize">
                  {dim.name.replace(/_/g, ' ')}
                </span>
                <span className="text-xs text-ink-muted font-mono tabular-nums">
                  {dim.score}/{dim.max}
                </span>
              </div>
              <div className="h-1.5 bg-border rounded-full overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all ${barColor}`}
                  style={{ width: `${pct}%` }}
                />
              </div>
              {dim.explanation && (
                <p className="text-xs text-ink-secondary mt-1">{dim.explanation}</p>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
