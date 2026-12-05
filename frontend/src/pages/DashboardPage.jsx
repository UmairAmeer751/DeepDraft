import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../services/api'
import Reveal from '../components/Reveal'

export default function DashboardPage() {
  const [health, setHealth] = useState(null)
  const [healthError, setHealthError] = useState(false)
  const [brands, setBrands] = useState([])
  const [campaigns, setCampaigns] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.health()
      .then((data) => setHealth(data))
      .catch(() => setHealthError(true))

    Promise.all([api.listBrands(), api.listCampaigns()])
      .then(([b, c]) => { setBrands(b); setCampaigns(c) })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl sm:text-3xl font-bold tracking-[-0.025em] text-ink">Dashboard</h1>
        <p className="text-ink-secondary mt-1 text-sm">
          DeepDraft — brand-consistent content generation studio
        </p>
      </div>

      {/* Backend status */}
      <div className="flex items-center gap-3 px-4 py-3 rounded-[var(--radius-card)] bg-surface/95 border border-border shadow-[var(--shadow-card)]">
        {health ? (
          <>
            <span
              className={
                import.meta.env.VITE_USE_MOCK === 'true'
                  ? 'w-2.5 h-2.5 rounded-full bg-warning shrink-0'
                  : 'w-2.5 h-2.5 rounded-full bg-success animate-pulse shrink-0'
              }
              aria-hidden="true"
            />
            <span className="text-sm text-ink-secondary">
              Backend{' '}
              {import.meta.env.VITE_USE_MOCK === 'true' ? (
                <span className="text-warning font-semibold">
                  mock mode (sample data, no real backend)
                </span>
              ) : (
                <span className="text-success font-semibold">online</span>
              )}
              {health.db && import.meta.env.VITE_USE_MOCK !== 'true' && (
                <span className="text-ink-muted ml-2">· DB: {health.db}</span>
              )}
            </span>
          </>
        ) : healthError ? (
          <>
            <span className="w-2.5 h-2.5 rounded-full bg-danger shrink-0" aria-hidden="true" />
            <span className="text-sm text-ink-secondary">
              Backend <span className="text-danger font-semibold">offline</span>
              {import.meta.env.VITE_USE_MOCK === 'true' && (
                <span className="text-ink-muted ml-2">— running in mock mode</span>
              )}
            </span>
          </>
        ) : (
          <>
            <span className="w-2.5 h-2.5 rounded-full bg-warning animate-pulse shrink-0" aria-hidden="true" />
            <span className="text-sm text-ink-secondary">Checking backend…</span>
          </>
        )}
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard
          label="Brands"
          value={loading ? '—' : brands.length}
          sub="registered"
          accent="accent"
          to="/brands"
        />
        <StatCard
          label="Campaigns"
          value={loading ? '—' : campaigns.length}
          sub="created"
          accent="indigo"
          to="/campaigns"
        />
        <StatCard
          label="Runs completed"
          value={loading ? '—' : campaigns.filter((c) => c.latest_run_status !== null).length}
          sub="across campaigns"
          accent="success"
          to="/campaigns"
        />
      </div>

      {/* Quick actions */}
      <Reveal>
        <h2 className="text-xs font-semibold text-ink-muted uppercase tracking-wider mb-3">
          Quick actions
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <QuickCard
            to="/brands/new"
            title="Create a brand"
            desc="Set up a brand's voice, tone, and guidelines"
            icon={<BuildingIcon className="w-5 h-5 text-accent" />}
          />
          <QuickCard
            to="/campaigns/new"
            title="Start a campaign"
            desc="Generate cross-platform content from a brief"
            icon={<PlusCircleIcon className="w-5 h-5 text-accent" />}
          />
        </div>
      </Reveal>

      {/* Recent campaigns */}
      {campaigns.length > 0 && (
        <Reveal>
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-xs font-semibold text-ink-muted uppercase tracking-wider">
              Recent campaigns
            </h2>
            <Link to="/campaigns" className="text-xs font-medium text-accent hover:text-accent-hover transition-colors">
              View all →
            </Link>
          </div>
          <div className="space-y-2.5">
            {campaigns.slice(0, 5).map((c) => (
              <Link
                key={c.id}
                to={`/campaigns/${c.id}`}
                className="flex items-center justify-between gap-4 p-3.5 rounded-[var(--radius-control)] bg-surface/95 border border-border hover:border-border-strong shadow-2xs hover:shadow-[var(--shadow-card)] transition-all"
              >
                <div className="min-w-0">
                  <span className="text-sm font-semibold text-ink">{c.topic}</span>
                  <span className="text-xs text-ink-muted ml-2">· {c.brand_name}</span>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  {c.latest_run_status ? (
                    <RunStatusBadge status={c.latest_run_status} />
                  ) : (
                    <span className="text-xs text-ink-muted">No run yet</span>
                  )}
                </div>
              </Link>
            ))}
          </div>
        </Reveal>
      )}

      {/* FYP note */}
      <div className="p-4 rounded-[var(--radius-card)] bg-warning-bg border border-warning-border flex items-start gap-3">
        <span className="w-2 h-2 rounded-full bg-warning shrink-0 mt-1.5" aria-hidden="true" />
        <p className="text-xs text-warning leading-relaxed">
          <span className="font-semibold">FYP-1 Demo Mode</span> — All scores are
          experimental and have not been validated against human judgement. The simulate-publish feature uses a
          MockPublisher and never posts to real social media platforms.
        </p>
      </div>
    </div>
  )
}

function StatCard({ label, value, sub, accent, to }) {
  const accentText = {
    accent: 'text-accent',
    indigo: 'text-accent-indigo',
    success: 'text-success',
  }
  return (
    <Link
      to={to}
      className="p-5 rounded-[var(--radius-card)] bg-surface/95 border border-border shadow-[var(--shadow-card)] hover:shadow-[var(--shadow-card-hover)] hover:border-border-strong transition-all"
    >
      <div className={`text-3xl font-bold tabular-nums ${accentText[accent]}`}>{value}</div>
      <div className="text-sm font-semibold text-ink mt-1">{label}</div>
      <div className="text-xs text-ink-secondary">{sub}</div>
    </Link>
  )
}

function QuickCard({ to, title, desc, icon }) {
  return (
    <Link
      to={to}
      className="p-5 rounded-[var(--radius-card)] bg-surface/95 border border-border shadow-[var(--shadow-card)] hover:shadow-[var(--shadow-card-hover)] hover:border-accent-border transition-all group flex items-start gap-3.5"
    >
      <div className="w-10 h-10 rounded-xl bg-accent-tint border border-accent-border flex items-center justify-center shrink-0">
        {icon}
      </div>
      <div>
        <div className="text-sm font-semibold text-ink group-hover:text-accent transition-colors">{title}</div>
        <div className="text-xs text-ink-secondary mt-1">{desc}</div>
      </div>
    </Link>
  )
}

function RunStatusBadge({ status }) {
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

function BuildingIcon({ className }) {
  return (
    <svg className={className} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75} aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 21h19.5m-18-18v18m10.5-18v18m6-13.5V21M6.75 6.75h.75m-.75 3h.75m-.75 3h.75m3-6h.75m-.75 3h.75m-.75 3h.75M6.75 21v-3.375c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125V21M3 3h12m-.75 4.5H21m-3.75 3.75h.008v.008h-.008v-.008Zm0 3h.008v.008h-.008v-.008Zm0 3h.008v.008h-.008v-.008Z" />
    </svg>
  )
}

function PlusCircleIcon({ className }) {
  return (
    <svg className={className} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75} aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v6m3-3H9m12 0a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z" />
    </svg>
  )
}
