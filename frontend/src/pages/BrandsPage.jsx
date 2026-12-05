import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../services/api'
import Button from '../components/Button'
import ErrorCard from '../components/ErrorCard'
import Reveal from '../components/Reveal'

export default function BrandsPage() {
  const [brands, setBrands] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const navigate = useNavigate()

  function loadBrands() {
    setLoading(true)
    setError(null)
    api.listBrands()
      .then(setBrands)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    loadBrands()
  }, [])

  if (loading) return <PageSkeleton />

  if (error) {
    return (
      <div className="max-w-2xl mx-auto py-12">
        <ErrorCard message={error} onRetry={loadBrands} />
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-[-0.025em] text-ink">Brands</h1>
          <p className="text-ink-secondary text-sm mt-1">Manage brand voices, prohibited phrases, and guidelines</p>
        </div>
        <Button to="/brands/new" variant="primary" size="md">
          + New brand
        </Button>
      </div>

      {brands.length === 0 ? (
        <EmptyBrands />
      ) : (
        <Reveal className="grid gap-4">
          {brands.map((brand) => (
            <BrandCard key={brand.id} brand={brand} onEdit={() => navigate(`/brands/${brand.id}/edit`)} />
          ))}
        </Reveal>
      )}
    </div>
  )
}

function BrandCard({ brand, onEdit }) {
  return (
    <div className="p-5 rounded-[var(--radius-card)] bg-surface/95 border border-border shadow-[var(--shadow-card)] hover:shadow-[var(--shadow-card-hover)] hover:border-border-strong transition-all">
      <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <div className="flex flex-wrap items-center gap-3 mb-1.5">
            <div className="w-9 h-9 rounded-xl bg-linear-to-br from-accent to-accent-indigo flex items-center justify-center text-white font-bold text-sm shrink-0 shadow-xs">
              {brand.name.charAt(0).toUpperCase()}
            </div>
            <h3 className="font-semibold text-ink text-base truncate">{brand.name}</h3>
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-surface-muted text-ink-secondary border border-border-strong whitespace-nowrap shrink-0">
              {brand.industry}
            </span>
          </div>

          <p className="text-xs text-ink-secondary sm:ml-12 mb-3">{brand.audience}</p>

          {brand.tone?.length > 0 && (
            <div className="flex flex-wrap gap-1.5 sm:ml-12">
              {brand.tone.map((t) => (
                <span key={t} className="text-xs font-medium px-2.5 py-0.5 bg-accent-tint text-accent border border-accent-border rounded-full">
                  {t}
                </span>
              ))}
            </div>
          )}
        </div>

        <div className="flex gap-2 shrink-0 sm:pt-0.5">
          <Button to={`/campaigns/new?brand=${brand.id}`} variant="primary" size="sm">
            New campaign
          </Button>
          <Button onClick={onEdit} variant="secondary" size="sm">
            Edit
          </Button>
        </div>
      </div>
    </div>
  )
}

function EmptyBrands() {
  return (
    <div className="text-center py-20 px-6 rounded-[var(--radius-card)] bg-surface/95 border border-dashed border-border-strong shadow-[var(--shadow-card)]">
      <div className="w-12 h-12 rounded-2xl bg-accent-tint border border-accent-border flex items-center justify-center mx-auto mb-4 text-accent">
        <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75} aria-hidden="true">
          <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 21h19.5m-18-18v18m10.5-18v18m6-13.5V21M6.75 6.75h.75m-.75 3h.75m-.75 3h.75m3-6h.75m-.75 3h.75m-.75 3h.75M6.75 21v-3.375c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125V21M3 3h12m-.75 4.5H21m-3.75 3.75h.008v.008h-.008v-.008Zm0 3h.008v.008h-.008v-.008Zm0 3h.008v.008h-.008v-.008Z" />
        </svg>
      </div>
      <h3 className="text-ink font-semibold mb-1.5">No brands yet</h3>
      <p className="text-ink-secondary text-sm mb-6">Create your first brand to start generating content</p>
      <Button to="/brands/new" variant="primary" size="md">
        Create your first brand
      </Button>
    </div>
  )
}

function PageSkeleton() {
  return (
    <div className="max-w-4xl mx-auto space-y-4 animate-pulse">
      <div className="h-8 bg-border rounded-lg w-36" />
      {[1, 2, 3].map((i) => (
        <div key={i} className="h-24 bg-surface/80 rounded-[var(--radius-card)] border border-border" />
      ))}
    </div>
  )
}
