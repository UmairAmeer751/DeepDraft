import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api } from '../services/api'
import Button from '../components/Button'
import ErrorCard from '../components/ErrorCard'
import Reveal from '../components/Reveal'
import { LANGUAGE_MODES } from '../constants/platforms'

export default function HistoryPage() {
  const [campaigns, setCampaigns] = useState([])
  const [brands, setBrands] = useState([])
  const [loading, setLoading] = useState(true)
  const [filterBrand, setFilterBrand] = useState('')
  const [error, setError] = useState(null)
  const navigate = useNavigate()

  function loadHistory() {
    setLoading(true)
    setError(null)
    Promise.all([api.listCampaigns(), api.listBrands()])
      .then(([c, b]) => { setCampaigns(c); setBrands(b) })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    loadHistory()
  }, [])

  const filtered = filterBrand
    ? campaigns.filter((c) => String(c.brand_id) === String(filterBrand))
    : campaigns

  if (loading) return <PageSkeleton />

  if (error) {
    return (
      <div className="max-w-3xl mx-auto py-12">
        <ErrorCard message={error} onRetry={loadHistory} />
      </div>
    )
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between flex-wrap gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-[-0.025em] text-ink">
            Campaign history
          </h1>
          <p className="text-ink-secondary text-sm mt-1">All campaigns and generation runs</p>
        </div>
        <Button to="/campaigns/new" variant="primary" size="md">
          + New campaign
        </Button>
      </div>

      {/* Filter */}
      {brands.length > 1 && (
        <div>
          <label htmlFor="brand-filter" className="sr-only">Filter by brand</label>
          <select
            id="brand-filter"
            value={filterBrand}
            onChange={(e) => setFilterBrand(e.target.value)}
            className="px-3.5 py-2 rounded-[var(--radius-control)] bg-surface border border-border-strong text-ink text-sm focus:outline-none focus:ring-2 focus:ring-accent/25 focus:border-accent transition-colors"
          >
            <option value="">All brands</option>
            {brands.map((b) => (
              <option key={b.id} value={b.id}>{b.name}</option>
            ))}
          </select>
        </div>
      )}

      {filtered.length === 0 ? (
        <div className="text-center py-20 px-6 rounded-[var(--radius-card)] bg-surface/95 border border-dashed border-border-strong shadow-[var(--shadow-card)]">
          <div className="w-12 h-12 rounded-2xl bg-accent-tint border border-accent-border flex items-center justify-center mx-auto mb-4 text-accent">
            <ClipboardIcon className="w-6 h-6" />
          </div>
          <h3 className="text-ink font-semibold mb-1.5">No campaigns yet — create one.</h3>
          <p className="text-ink-secondary text-sm mb-6">
            Start a campaign brief to generate cross-platform drafts
          </p>
          <Button to="/campaigns/new" variant="primary" size="md">
            Create first campaign
          </Button>
        </div>
      ) : (
        <Reveal className="rounded-[var(--radius-card)] bg-surface/95 border border-border shadow-[var(--shadow-card)] overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-surface-muted/80 border-b border-border">
                  <th className="text-left px-4 py-3 text-xs font-semibold text-ink-muted uppercase tracking-wider">Topic</th>
                  <th className="text-left px-4 py-3 text-xs font-semibold text-ink-muted uppercase tracking-wider">Brand</th>
                  <th className="text-left px-4 py-3 text-xs font-semibold text-ink-muted uppercase tracking-wider">Language</th>
                  <th className="text-left px-4 py-3 text-xs font-semibold text-ink-muted uppercase tracking-wider">Created</th>
                  <th className="text-left px-4 py-3 text-xs font-semibold text-ink-muted uppercase tracking-wider">Status</th>
                  <th className="px-4 py-3"><span className="sr-only">Open</span></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {filtered.map((c) => (
                  <tr
                    key={c.id}
                    onClick={() => navigate(`/campaigns/${c.id}`)}
                    className="hover:bg-surface-muted/60 transition-colors cursor-pointer"
                  >
                    <td className="px-4 py-3.5 font-semibold text-ink max-w-xs truncate">
                      {c.topic}
                    </td>
                    <td className="px-4 py-3.5 text-ink-secondary whitespace-nowrap">
                      {c.brand_name ?? `Brand #${c.brand_id}`}
                    </td>
                    <td className="px-4 py-3.5 text-ink-secondary whitespace-nowrap">
                      {LANGUAGE_MODES.find((m) => m.value === c.language_mode)?.label ?? c.language_mode}
                    </td>
                    <td className="px-4 py-3.5 text-ink-muted whitespace-nowrap">
                      {new Date(c.created_at).toLocaleDateString('en-PK', {
                        day: 'numeric', month: 'short', year: 'numeric',
                      })}
                    </td>
                    <td className="px-4 py-3.5 whitespace-nowrap">
                      {c.latest_run_status ? (
                        <RunBadge status={c.latest_run_status} />
                      ) : (
                        <span className="text-xs text-ink-muted">No run yet</span>
                      )}
                    </td>
                    <td className="px-4 py-3.5 text-right whitespace-nowrap" onClick={(e) => e.stopPropagation()}>
                      <Link
                        to={`/campaigns/${c.id}`}
                        className="text-xs text-accent hover:text-accent-hover font-semibold rounded px-1.5 py-0.5 focus-visible:outline-2 focus-visible:outline-accent"
                      >
                        Open →
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Reveal>
      )}
    </div>
  )
}

function RunBadge({ status }) {
  const map = {
    success: 'bg-success-bg text-success border-success-border',
    partial: 'bg-warning-bg text-warning border-warning-border',
    failed: 'bg-danger-bg text-danger border-danger-border',
  }
  return (
    <span className={`text-xs px-2.5 py-0.5 rounded-full border font-medium ${map[status] ?? 'bg-surface-muted text-ink-secondary border-border-strong'}`}>
      {status}
    </span>
  )
}

function PageSkeleton() {
  return (
    <div className="max-w-5xl mx-auto space-y-4 animate-pulse">
      <div className="h-8 w-48 bg-border rounded-lg" />
      <div className="h-96 bg-surface/80 rounded-[var(--radius-card)] border border-border" />
    </div>
  )
}

function ClipboardIcon({ className }) {
  return (
    <svg className={className} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75} aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h3.75M9 15h3.75M9 18h3.75m3 .75H18a2.25 2.25 0 0 0 2.25-2.25V6.108c0-1.135-.845-2.098-1.976-2.192a48.424 48.424 0 0 0-1.123-.08m-5.801 0c-.065.21-.1.433-.1.664 0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75 2.25 2.25 0 0 0-.1-.664m-5.8 0A2.251 2.251 0 0 1 13.5 2.25H15c1.012 0 1.867.668 2.15 1.586m-5.8 0c-.376.023-.75.05-1.124.08C9.095 4.01 8.25 4.973 8.25 6.108V8.25m0 0H4.875c-.621 0-1.125.504-1.125 1.125v11.25c0 .621.504 1.125 1.125 1.125h9.75c.621 0 1.125-.504 1.125-1.125V9.375c0-.621-.504-1.125-1.125-1.125H8.25ZM6.75 12h.008v.008H6.75V12Zm0 3h.008v.008H6.75V15Zm0 3h.008v.008H6.75V18Z" />
    </svg>
  )
}
