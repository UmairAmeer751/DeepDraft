import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { api } from '../services/api'
import Button from '../components/Button'
import PostCard from '../components/PostCard'
import ErrorCard from '../components/ErrorCard'
import Toast from '../components/Toast'
import Reveal from '../components/Reveal'
import { LANGUAGE_MODES } from '../constants/platforms'

export default function CampaignPage() {
  const { id } = useParams()
  const [campaign, setCampaign] = useState(null)
  const [loading, setLoading] = useState(true)
  const [fetchError, setFetchError] = useState(null)

  const [generating, setGenerating] = useState(false)
  const [genError, setGenError] = useState(null)
  const [toast, setToast] = useState(null)

  useEffect(() => {
    setLoading(true)
    api.getCampaign(id)
      .then((c) => setCampaign(c))
      .catch((e) => setFetchError(e.message))
      .finally(() => setLoading(false))
  }, [id])

  async function handleGenerate(languageMode) {
    setGenerating(true)
    setGenError(null)
    try {
      await api.generate(id, languageMode || campaign.language_mode)
      const reloaded = await api.getCampaign(id)
      setCampaign(reloaded)
    } catch (err) {
      setGenError(err)
    } finally {
      setGenerating(false)
    }
  }

  async function handleExport(format) {
    const runId = campaign?.latest_run?.id
    if (!runId) return
    if (import.meta.env.VITE_USE_MOCK === 'true') {
      try {
        const content = await api.exportMock(id, format, runId)
        const mime = format === 'json' ? 'application/json' : 'text/plain'
        const ext = format
        const blob = new Blob([content], { type: mime })
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `deepdraft_campaign_${id}.${ext}`
        a.click()
        URL.revokeObjectURL(url)
      } catch (err) {
        setToast({ type: 'error', message: err.message })
      }
    } else {
      window.open(api.exportUrl(id, format, runId), '_blank')
    }
  }

  function handlePostUpdate(updatedPost) {
    setCampaign((c) => {
      const run = c?.latest_run
      if (!run || !run.posts) return c
      return {
        ...c,
        latest_run: {
          ...run,
          posts: run.posts.map((p) => (p.id === updatedPost.id ? { ...p, ...updatedPost } : p)),
        },
      }
    })
  }

  async function handleSimulatePublish(postId) {
    try {
      const result = await api.simulatePublish(postId)
      handlePostUpdate({ id: postId, publish_status: 'simulated' })
      setToast({ type: 'info', message: result.message ?? 'Simulated — not posted to any platform.' })
    } catch (err) {
      setToast({ type: 'error', message: err.message })
    }
  }

  if (loading) return <PageSkeleton />

  if (fetchError) {
    return (
      <div className="max-w-3xl mx-auto py-8">
        <ErrorCard message={fetchError} onRetry={() => window.location.reload()} />
      </div>
    )
  }

  if (!campaign) return null

  const languageLabel =
    LANGUAGE_MODES.find((m) => m.value === campaign.language_mode)?.label ?? campaign.language_mode

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {toast && <Toast {...toast} onClose={() => setToast(null)} />}

      {/* Page header */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="min-w-0">
          <h1 className="text-2xl sm:text-3xl font-bold tracking-[-0.025em] text-ink">
            {campaign.topic}
          </h1>
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-ink-secondary mt-1.5">
            <span className="inline-flex items-center gap-1.5 font-medium text-ink">
              <BuildingIcon className="w-3.5 h-3.5 text-ink-muted" />
              {campaign.brand_name ?? `Brand #${campaign.brand_id}`}
            </span>
            <span aria-hidden="true" className="text-border-strong">·</span>
            <span className="inline-flex items-center gap-1.5">
              <GlobeIcon className="w-3.5 h-3.5 text-ink-muted" />
              {languageLabel}
            </span>
          </div>
        </div>

        {/* Export buttons */}
        {campaign.latest_run?.posts?.length > 0 && (
          <div className="flex gap-2 flex-wrap shrink-0">
            {['txt', 'md', 'json'].map((fmt) => (
              <Button
                key={fmt}
                variant="secondary"
                size="sm"
                onClick={() => handleExport(fmt)}
                className="font-mono"
              >
                <DownloadIcon className="w-3.5 h-3.5" />
                {fmt.toUpperCase()}
              </Button>
            ))}
          </div>
        )}
      </div>

      {/* Brief summary card */}
      <div className="p-5 rounded-[var(--radius-card)] bg-surface/95 border border-border shadow-[var(--shadow-card)]">
        <div className="grid sm:grid-cols-3 gap-4 text-xs">
          <div>
            <span className="font-semibold uppercase tracking-wider text-ink-muted block mb-1">
              Objective
            </span>
            <span className="text-sm font-medium text-ink capitalize">
              {campaign.objective?.replace(/_/g, ' ')}
            </span>
          </div>
          {campaign.audience && (
            <div>
              <span className="font-semibold uppercase tracking-wider text-ink-muted block mb-1">
                Target audience
              </span>
              <span className="text-sm font-medium text-ink">{campaign.audience}</span>
            </div>
          )}
          <div>
            <span className="font-semibold uppercase tracking-wider text-ink-muted block mb-1">
              Call to action
            </span>
            <span className="text-sm font-medium text-ink">{campaign.cta}</span>
          </div>
        </div>
      </div>

      {/* Generate / Regenerate panel */}
      <div className="p-4 sm:p-5 rounded-[var(--radius-card)] bg-surface/95 border border-border shadow-[var(--shadow-card)]">
        <div className="flex flex-wrap items-center gap-3">
          <Button
            variant="primary"
            size="md"
            loading={generating}
            disabled={generating}
            onClick={() => handleGenerate(null)}
          >
            {generating ? (
              <span>Generating drafts…</span>
            ) : (
              <>
                <SparkIcon className="w-4 h-4" />
                <span>{campaign.latest_run ? 'Regenerate' : 'Generate'}</span>
              </>
            )}
          </Button>

          {/* Regenerate in another language */}
          {!generating && (
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-xs font-medium text-ink-secondary">Regenerate in:</span>
              {LANGUAGE_MODES.map((m) => (
                <Button
                  key={m.value}
                  variant="secondary"
                  size="sm"
                  onClick={() => handleGenerate(m.value)}
                >
                  {m.label}
                </Button>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Generation error */}
      {genError && (
        <ErrorCard message={genError.message} onRetry={() => handleGenerate(null)} />
      )}

      {/* Failed run error */}
      {campaign.latest_run?.status === 'failed' && (
        <ErrorCard
          message={campaign.latest_run.error?.message || 'Generation failed'}
          onRetry={() => handleGenerate(null)}
        />
      )}

      {/* Partial warning */}
      {campaign.latest_run?.status === 'partial' && (
        <div className="p-3.5 rounded-[var(--radius-control)] bg-warning-bg border border-warning-border flex items-center gap-2.5">
          <span className="w-2 h-2 rounded-full bg-warning shrink-0" aria-hidden="true" />
          <p className="text-sm font-medium text-warning">
            Some drafts failed a format check — review before using.
          </p>
        </div>
      )}

      {/* Run switcher (if multiple runs) */}
      {campaign.runs?.length > 1 && (
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-xs font-medium text-ink-secondary">View run:</span>
          {campaign.runs.map((run, i) => {
            const isActive = run.id === campaign.latest_run?.id
            return (
              <Button
                key={run.id}
                variant={isActive ? 'primary' : 'secondary'}
                size="sm"
                onClick={() => {
                  if (!isActive) {
                    api.getCampaign(id, run.id).then(setCampaign).catch((e) => setFetchError(e.message))
                  }
                }}
              >
                {new Date(run.created_at).toLocaleString('en-PK', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}
                {' · '}
                {LANGUAGE_MODES.find((m) => m.value === run.language_mode)?.label ?? run.language_mode}
                {i === 0 && (
                  <span
                    className={`ml-1 w-2 h-2 rounded-full inline-block ${isActive ? 'bg-white' : 'bg-success'}`}
                    aria-hidden="true"
                  />
                )}
              </Button>
            )
          })}
        </div>
      )}

      {/* Posts */}
      {campaign.latest_run?.posts?.length > 0 ? (
        <Reveal className="grid grid-cols-1 xl:grid-cols-3 gap-5 items-start">
          {campaign.latest_run.posts.map((post) => (
            <div key={post.id} className="min-w-0">
              <PostCard
                post={post}
                onUpdate={handlePostUpdate}
                onSimulatePublish={handleSimulatePublish}
              />
            </div>
          ))}
        </Reveal>
      ) : campaign.latest_run === null && !generating ? (
        <div className="text-center py-16 px-6 rounded-[var(--radius-card)] bg-surface/95 border border-dashed border-border-strong shadow-[var(--shadow-card)]">
          <div className="w-12 h-12 rounded-2xl bg-accent-tint border border-accent-border flex items-center justify-center mx-auto mb-3 text-accent">
            <SparkIcon className="w-6 h-6" />
          </div>
          <p className="text-ink-secondary text-sm font-medium">
            Click Generate to create platform-specific posts
          </p>
        </div>
      ) : null}
    </div>
  )
}

function PageSkeleton() {
  return (
    <div className="max-w-6xl mx-auto space-y-4 animate-pulse">
      <div className="h-24 bg-surface/80 rounded-[var(--radius-card)] border border-border" />
      <div className="h-16 bg-surface/80 rounded-[var(--radius-card)] border border-border" />
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        {[1, 2, 3].map((i) => (
          <div key={i} className="h-64 bg-surface/80 rounded-[var(--radius-card)] border border-border" />
        ))}
      </div>
    </div>
  )
}

function BuildingIcon({ className }) {
  return (
    <svg className={className} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75} aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 21h19.5m-18-18v18m10.5-18v18m6-13.5V21M6.75 6.75h.75m-.75 3h.75m-.75 3h.75m3-6h.75m-.75 3h.75m-.75 3h.75M6.75 21v-3.375c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125V21M3 3h12m-.75 4.5H21m-3.75 3.75h.008v.008h-.008v-.008Zm0 3h.008v.008h-.008v-.008Zm0 3h.008v.008h-.008v-.008Z" />
    </svg>
  )
}

function GlobeIcon({ className }) {
  return (
    <svg className={className} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75} aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 21a9.004 9.004 0 0 0 8.716-6.747M12 21a9.004 9.004 0 0 1-8.716-6.747M12 21c2.485 0 4.5-4.03 4.5-9S14.485 3 12 3m0 18c-2.485 0-4.5-4.03-4.5-9S9.515 3 12 3m0 0a8.997 8.997 0 0 1 7.843 4.582M12 3a8.997 8.997 0 0 0-7.843 4.582m15.686 0A11.953 11.953 0 0 1 12 10.5c-2.998 0-5.74-1.1-7.843-2.918m15.686 0A8.959 8.959 0 0 1 21 12c0 .778-.099 1.533-.284 2.253m0 0A17.919 17.919 0 0 1 12 16.5c-3.162 0-6.133-.815-8.716-2.247m0 0A9.015 9.015 0 0 1 3 12c0-1.605.42-3.113 1.157-4.418" />
    </svg>
  )
}

function DownloadIcon({ className }) {
  return (
    <svg className={className} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2} aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 0 0 5.25 21h13.5A2.25 2.25 0 0 0 21 18.75V16.5M16.5 12 12 16.5m0 0L7.5 12m4.5 4.5V3" />
    </svg>
  )
}

function SparkIcon({ className }) {
  return (
    <svg className={className} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75} aria-hidden="true">
      <path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904 9 18.75l-.813-2.846a4.5 4.5 0 0 0-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 0 0 3.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 0 0 3.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 0 0-3.09 3.09ZM18.259 8.715 18 9.75l-.259-1.035a3.375 3.375 0 0 0-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 0 0 2.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 0 0 2.456 2.456L21.75 6l-1.035.259a3.375 3.375 0 0 0-2.456 2.456Z" />
    </svg>
  )
}
