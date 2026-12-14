import { useState, useEffect, useCallback, useRef } from 'react'
import { api } from '../services/api'
import Button from '../components/Button'
import ErrorCard from '../components/ErrorCard'

const BATCH_LIMIT = 50

const ANNOTATORS = [
  { value: 'sohaib', label: 'Sohaib' },
  { value: 'zebulun', label: 'Zebulun' },
  { value: 'umair', label: 'Umair' },
  { value: 'adjudicated', label: 'Adjudicated' },
]

const LANGUAGE_OPTIONS = [
  {
    value: 'en',
    label: 'en — English',
    hint: 'English text; Urdu appears only as names or one-off terms.',
  },
  {
    value: 'ur',
    label: 'ur — Urdu script',
    hint: 'Mainly Urdu script; Latin letters only for brands, hashtags, or URLs.',
  },
  {
    value: 'roman_ur',
    label: 'roman_ur — Roman Urdu',
    hint: 'Urdu in Latin letters, with or without English code-mixing.',
  },
  {
    value: 'mixed',
    label: 'mixed — Mixed',
    hint: 'Substantial Urdu-script text and substantial English/Roman Urdu text.',
  },
]

const CONTENT_TYPE_OPTIONS = [
  {
    value: 'promotional',
    label: 'promotional',
    hint: 'Promotes a product, service, discount, or offer with a call to buy/order/visit.',
  },
  {
    value: 'informational',
    label: 'informational',
    hint: 'Facts, tips, product updates, or explanations with no direct sales push.',
  },
  {
    value: 'event',
    label: 'event',
    hint: 'Announces or reminds about a dated event, webinar, launch, or live session.',
  },
  {
    value: 'engagement_question',
    label: 'engagement_question',
    hint: 'Mainly asks the audience a question or invites replies, polls, or opinions.',
  },
  {
    value: 'festive',
    label: 'festive',
    hint: 'Festival, national day, or seasonal greetings with no sales offer.',
  },
  {
    value: 'hiring_corporate',
    label: 'hiring_corporate',
    hint: 'Job openings, company milestones, awards, partnerships, or org news.',
  },
  {
    value: 'other',
    label: 'other',
    hint: 'Fits none of the above (write a short reason in notes).',
  },
]

const SENTIMENT_OPTIONS = [
  {
    value: 'positive',
    label: 'positive',
    hint: 'Enthusiastic, celebratory, grateful, or promising a good outcome.',
  },
  {
    value: 'neutral',
    label: 'neutral',
    hint: 'Factual or plain, with no clear emotion.',
  },
  {
    value: 'negative',
    label: 'negative',
    hint: 'Apology, complaint, warning, bad news, or criticism.',
  },
]

const URDU_SCRIPT_RE = /[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]/

function containsUrduScript(text) {
  return typeof text === 'string' && URDU_SCRIPT_RE.test(text)
}

function normalizePostsResponse(data) {
  if (Array.isArray(data)) return data
  if (Array.isArray(data?.posts)) return data.posts
  if (Array.isArray(data?.items)) return data.items
  return []
}

function computeRemainingCount(stats, annotator, queueLength) {
  if (!stats) return queueLength
  const remainingMap = stats.remaining_by_annotator || stats.remaining
  if (remainingMap && typeof remainingMap[annotator] === 'number') {
    return Math.max(0, remainingMap[annotator])
  }
  const cleanTotal =
    stats.clean_posts ?? stats.clean_count ?? stats.total_clean ?? stats.clean
  const byAnnotator =
    stats.by_annotator ?? stats.annotated_by_annotator ?? stats.annotations_by_annotator
  if (
    typeof cleanTotal === 'number' &&
    byAnnotator &&
    typeof byAnnotator[annotator] === 'number'
  ) {
    return Math.max(0, cleanTotal - byAnnotator[annotator])
  }
  return queueLength
}

function platformBadgeStyle(platform) {
  const key = (platform || '').toLowerCase()
  if (key === 'instagram') return 'bg-rose-50 text-rose-800 border-rose-200'
  if (key === 'x' || key === 'twitter') return 'bg-surface-muted text-ink border-border-strong'
  if (key === 'facebook') return 'bg-blue-50 text-blue-800 border-blue-200'
  if (key === 'linkedin') return 'bg-accent-tint text-accent border-accent-border'
  return 'bg-surface-muted text-ink-secondary border-border-strong'
}

export default function AnnotatePage() {
  const [annotator, setAnnotator] = useState('sohaib')
  const [posts, setPosts] = useState([])
  const [stats, setStats] = useState(null)
  const [sessionCounts, setSessionCounts] = useState({})

  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [loadError, setLoadError] = useState(null)
  const [saveError, setSaveError] = useState(null)
  const [notice, setNotice] = useState(null)
  const [guideOpen, setGuideOpen] = useState(false)

  const [languageLabel, setLanguageLabel] = useState('')
  const [contentType, setContentType] = useState('')
  const [sentiment, setSentiment] = useState('')
  const [notes, setNotes] = useState('')
  const loadSeqRef = useRef(0)

  const resetForm = useCallback(() => {
    setLanguageLabel('')
    setContentType('')
    setSentiment('')
    setNotes('')
    setSaveError(null)
  }, [])

  const loadQueue = useCallback(async (targetAnnotator) => {
    const seq = ++loadSeqRef.current
    setLoading(true)
    setLoadError(null)
    setSaveError(null)
    try {
      const [postsRes, statsRes] = await Promise.all([
        api.listDatasetPosts(targetAnnotator, BATCH_LIMIT),
        api.datasetStats().catch(() => null),
      ])
      if (seq !== loadSeqRef.current) return
      setPosts(normalizePostsResponse(postsRes))
      setStats(statsRes)
    } catch (err) {
      if (seq !== loadSeqRef.current) return
      setLoadError({
        status: err?.status ?? 0,
        code: err?.code ?? 'error',
        message: err?.message || 'Failed to load posts for annotation.',
      })
    } finally {
      if (seq === loadSeqRef.current) {
        setLoading(false)
      }
    }
  }, [])

  useEffect(() => {
    resetForm()
    setNotice(null)
    loadQueue(annotator)
  }, [annotator, loadQueue, resetForm])

  const advanceToNextPost = useCallback(
    async (skippedPostId, { countAsLabelled = false } = {}) => {
      if (countAsLabelled) {
        setSessionCounts((prev) => ({
          ...prev,
          [annotator]: (prev[annotator] || 0) + 1,
        }))
      }
      resetForm()

      const remainingInQueue = posts.filter((p) => p.id !== skippedPostId)
      setPosts(remainingInQueue)

      if (remainingInQueue.length === 0) {
        await loadQueue(annotator)
      } else {
        api
          .datasetStats()
          .then((freshStats) => setStats(freshStats))
          .catch(() => {})
      }
    },
    [annotator, loadQueue, posts, resetForm]
  )

  const currentPost = posts[0] || null
  const sessionLabelled = sessionCounts[annotator] || 0
  const remainingCount = computeRemainingCount(stats, annotator, posts.length)
  const canSave = Boolean(currentPost && languageLabel && contentType && sentiment && !saving)

  const handleSave = async (e) => {
    e.preventDefault()
    if (!canSave) return

    setSaving(true)
    setSaveError(null)
    setNotice(null)

    const payload = {
      annotator,
      language_label: languageLabel,
      content_type: contentType,
      sentiment,
      notes: notes.trim() || null,
    }

    try {
      await api.annotatePost(currentPost.id, payload)
      await advanceToNextPost(currentPost.id, { countAsLabelled: true })
    } catch (err) {
      if (err?.status === 409 || err?.code === 'already_annotated') {
        setNotice('That post was already annotated — skipped to the next post.')
        await advanceToNextPost(currentPost.id, { countAsLabelled: false })
      } else if (err?.status === 404) {
        setSaveError({
          status: 404,
          code: 'not_found',
          message: 'This post could not be found (404). It may have been removed or excluded.',
        })
      } else {
        setSaveError({
          status: err?.status ?? 0,
          code: err?.code ?? 'error',
          message: err?.message || 'Could not save annotation. Please try again.',
        })
      }
    } finally {
      setSaving(false)
    }
  }

  const handleSkipMissing = async () => {
    if (!currentPost) return
    setNotice('Skipped unavailable post.')
    await advanceToNextPost(currentPost.id, { countAsLabelled: false })
  }

  const postText = currentPost?.text || ''
  const isUrdu = containsUrduScript(postText)
  const postUrl =
    currentPost?.url ||
    currentPost?.post_url ||
    currentPost?.permalink ||
    currentPost?.link ||
    null
  const accountName =
    currentPost?.account_name ||
    currentPost?.account ||
    currentPost?.author_name ||
    'Unknown account'

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header & annotator picker */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-[-0.025em] text-ink">
            Dataset annotation
          </h1>
          <p className="text-sm text-ink-secondary mt-1">
            {sessionLabelled} labelled this session, {remainingCount} clean posts remaining for you
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <label htmlFor="annotator-select" className="text-xs font-medium text-ink-secondary">
            Annotator
          </label>
          <select
            id="annotator-select"
            value={annotator}
            onChange={(e) => setAnnotator(e.target.value)}
            disabled={saving}
            className="px-3.5 py-2 rounded-[var(--radius-control)] bg-surface border border-border-strong text-ink text-sm focus:outline-none focus:ring-2 focus:ring-accent/25 focus:border-accent transition-colors disabled:opacity-50"
          >
            {ANNOTATORS.map((a) => (
              <option key={a.value} value={a.value}>
                {a.label}
              </option>
            ))}
          </select>

          <Button
            type="button"
            variant="secondary"
            size="sm"
            onClick={() => setGuideOpen((v) => !v)}
          >
            {guideOpen ? 'Hide label guide' : 'Label guide'}
          </Button>
        </div>
      </div>

      {/* Collapsible label guide panel */}
      {guideOpen && (
        <section className="rounded-[var(--radius-card)] border border-border bg-surface/95 shadow-[var(--shadow-card)] p-5 space-y-4 text-sm text-ink-secondary">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold text-ink">Label guide (v1.0)</h2>
            <span className="text-xs text-ink-muted">docs/LABEL_GUIDE.md</span>
          </div>
          <p className="text-xs text-ink-secondary">
            Label one post at a time using only the post text, platform, and media flag. Ignore
            emojis, hashtags, URLs, and @mentions when deciding the language.
          </p>
          <div className="grid gap-4 md:grid-cols-3 text-xs">
            <div>
              <h3 className="font-semibold text-accent mb-1.5">language_label</h3>
              <ul className="space-y-1 text-ink-secondary">
                {LANGUAGE_OPTIONS.map((o) => (
                  <li key={o.value}>
                    <span className="text-ink font-mono font-medium">{o.value}</span>: {o.hint}
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h3 className="font-semibold text-accent mb-1.5">content_type</h3>
              <p className="text-ink-muted mb-1.5">
                Priority: hiring_corporate &gt; event &gt; festive &gt; promotional &gt;
                engagement_question &gt; informational &gt; other
              </p>
              <ul className="space-y-1 text-ink-secondary">
                {CONTENT_TYPE_OPTIONS.map((o) => (
                  <li key={o.value}>
                    <span className="text-ink font-mono font-medium">{o.value}</span>: {o.hint}
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h3 className="font-semibold text-accent mb-1.5">sentiment</h3>
              <ul className="space-y-1 text-ink-secondary">
                {SENTIMENT_OPTIONS.map((o) => (
                  <li key={o.value}>
                    <span className="text-ink font-mono font-medium">{o.value}</span>: {o.hint}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </section>
      )}

      {/* Non-blocking skip notice */}
      {notice && (
        <div
          role="status"
          className="rounded-[var(--radius-control)] border border-warning-border bg-warning-bg px-4 py-2.5 text-sm text-warning flex items-center justify-between"
        >
          <span>{notice}</span>
          <button
            type="button"
            onClick={() => setNotice(null)}
            className="text-xs font-medium text-warning hover:underline ml-4 cursor-pointer"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Loading state */}
      {loading && (
        <div className="flex flex-col items-center justify-center py-24 rounded-[var(--radius-card)] border border-border bg-surface/95 shadow-[var(--shadow-card)]">
          <div className="w-8 h-8 border-2 border-accent border-t-transparent rounded-full animate-spin mb-3" />
          <p className="text-sm text-ink-secondary">Loading next post...</p>
        </div>
      )}

      {/* Load error state */}
      {!loading && loadError && (
        <ErrorCard
          message={
            loadError.status === 404
              ? 'Dataset endpoint not found (404). The requested dataset resource could not be found. Check that the backend dataset routes are available.'
              : loadError.message
          }
          onRetry={() => loadQueue(annotator)}
        />
      )}

      {/* Empty state */}
      {!loading && !loadError && !currentPost && (
        <div className="text-center py-20 rounded-[var(--radius-card)] border border-dashed border-border-strong bg-surface/95 shadow-[var(--shadow-card)] px-6">
          <h2 className="text-lg font-semibold text-ink">
            No posts left to label for this annotator
          </h2>
          <p className="text-sm text-ink-secondary mt-1">
            Switch annotator above or refresh to check for newly added posts.
          </p>
          <Button
            type="button"
            variant="secondary"
            size="md"
            onClick={() => loadQueue(annotator)}
            className="mt-5"
          >
            Refresh
          </Button>
        </div>
      )}

      {/* Active single-post annotation view */}
      {!loading && !loadError && currentPost && (
        <form onSubmit={handleSave} className="space-y-6">
          {/* Post card (strictly no likes, comments, shares, or follower counts) */}
          <article className="rounded-[var(--radius-card)] border border-border bg-surface/95 shadow-[var(--shadow-card)] p-5 sm:p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2.5 flex-wrap">
                <span
                  className={`px-2.5 py-0.5 rounded-full text-xs font-semibold uppercase tracking-wide border ${platformBadgeStyle(
                    currentPost.platform
                  )}`}
                >
                  {currentPost.platform || 'unknown'}
                </span>
                <span className="text-sm font-medium text-ink">{accountName}</span>
                {typeof currentPost.has_media === 'boolean' && (
                  <span className="px-2 py-0.5 rounded-full text-xs bg-surface-muted text-ink-secondary border border-border">
                    {currentPost.has_media ? 'Has media' : 'Text only'}
                  </span>
                )}
              </div>

              {postUrl ? (
                <a
                  href={postUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-xs font-medium text-accent hover:text-accent-hover underline underline-offset-2"
                >
                  Original post ↗
                </a>
              ) : (
                <span className="text-xs text-ink-muted">No original link</span>
              )}
            </div>

            <div className="rounded-[var(--radius-control)] bg-surface-muted border border-border p-4">
              <p
                dir={isUrdu ? 'rtl' : undefined}
                lang={isUrdu ? 'ur' : undefined}
                style={isUrdu ? { fontFamily: "'Noto Nastaliq Urdu', serif" } : undefined}
                className={`whitespace-pre-wrap break-words text-ink ${
                  isUrdu ? 'text-lg leading-[2.2] text-right' : 'text-base leading-relaxed'
                }`}
              >
                {postText || '(Empty post text)'}
              </p>
            </div>
          </article>

          {/* Save error card */}
          {saveError && (
            <div
              role="alert"
              className="rounded-[var(--radius-card)] border border-danger-border bg-danger-bg p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3"
            >
              <div>
                <p className="text-sm font-semibold text-danger">
                  {saveError.status === 404 ? 'Post not found (404)' : 'Failed to save annotation'}
                </p>
                <p className="text-xs text-danger/90 mt-0.5">{saveError.message}</p>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                {saveError.status === 404 ? (
                  <Button
                    type="button"
                    variant="danger"
                    size="sm"
                    onClick={handleSkipMissing}
                  >
                    Skip to next post
                  </Button>
                ) : (
                  <Button
                    type="submit"
                    variant="danger"
                    size="sm"
                    disabled={!canSave}
                  >
                    Retry
                  </Button>
                )}
              </div>
            </div>
          )}

          {/* Label groups */}
          <div className="rounded-[var(--radius-card)] border border-border bg-surface/95 shadow-[var(--shadow-card)] p-5 sm:p-6 space-y-6">
            <RadioGroup
              name="language_label"
              title="1. Language (language_label)"
              options={LANGUAGE_OPTIONS}
              value={languageLabel}
              onChange={setLanguageLabel}
              columns="sm:grid-cols-2"
            />

            <RadioGroup
              name="content_type"
              title="2. Content type (content_type)"
              options={CONTENT_TYPE_OPTIONS}
              value={contentType}
              onChange={setContentType}
              columns="sm:grid-cols-2"
            />

            <RadioGroup
              name="sentiment"
              title="3. Sentiment (sentiment)"
              options={SENTIMENT_OPTIONS}
              value={sentiment}
              onChange={setSentiment}
              columns="sm:grid-cols-3"
            />

            <div>
              <label htmlFor="annotation-notes" className="block text-sm font-medium text-ink mb-2">
                Notes (optional)
              </label>
              <textarea
                id="annotation-notes"
                rows={2}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Doubts, 'exclude', reason for 'other', sarcasm..."
                className="w-full rounded-[var(--radius-control)] border border-border-strong bg-surface px-3.5 py-2.5 text-sm text-ink placeholder:text-ink-muted focus:outline-none focus:ring-2 focus:ring-accent/25 focus:border-accent transition-colors"
              />
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 pt-3 border-t border-border">
              <span className="text-xs text-ink-secondary">
                {languageLabel && contentType && sentiment
                  ? 'Ready to save'
                  : 'Select all three labels to continue'}
              </span>
              <Button
                type="submit"
                variant="primary"
                size="md"
                disabled={!canSave}
                loading={saving}
              >
                {saving ? 'Saving...' : 'Save & next'}
              </Button>
            </div>
          </div>
        </form>
      )}
    </div>
  )
}

function RadioGroup({ name, title, options, value, onChange, columns }) {
  return (
    <fieldset>
      <legend className="text-sm font-medium text-ink mb-2.5">{title}</legend>
      <div className={`grid grid-cols-1 ${columns} gap-2.5`}>
        {options.map((opt) => {
          const selected = value === opt.value
          return (
            <label
              key={opt.value}
              className={`flex items-start gap-2.5 rounded-[var(--radius-control)] border p-3 cursor-pointer transition-colors ${
                selected
                  ? 'border-accent-border bg-accent-tint text-ink'
                  : 'border-border-strong bg-surface text-ink hover:border-ink-muted hover:bg-surface-muted/60'
              }`}
            >
              <input
                type="radio"
                name={name}
                value={opt.value}
                checked={selected}
                onChange={() => onChange(opt.value)}
                className="mt-0.5 accent-accent shrink-0"
              />
              <span className="min-w-0">
                <span className="block text-sm font-medium">{opt.label}</span>
                <span className="block text-xs text-ink-secondary mt-0.5">{opt.hint}</span>
              </span>
            </label>
          )
        })}
      </div>
    </fieldset>
  )
}
