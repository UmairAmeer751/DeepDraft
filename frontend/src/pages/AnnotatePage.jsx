import { useState, useEffect, useCallback, useRef } from 'react'
import { api } from '../services/api'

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
  if (key === 'instagram') return 'bg-pink-500/15 text-pink-300 border-pink-500/30'
  if (key === 'x' || key === 'twitter') return 'bg-sky-500/15 text-sky-300 border-sky-500/30'
  if (key === 'facebook') return 'bg-blue-500/15 text-blue-300 border-blue-500/30'
  if (key === 'linkedin') return 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30'
  return 'bg-gray-800 text-gray-300 border-gray-700'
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
          <h1 className="text-2xl font-bold text-white">Dataset annotation</h1>
          <p className="text-sm text-gray-400 mt-1">
            {sessionLabelled} labelled this session, {remainingCount} clean posts remaining for you
          </p>
        </div>

        <div className="flex items-center gap-3">
          <label htmlFor="annotator-select" className="text-xs font-medium text-gray-400">
            Annotator
          </label>
          <select
            id="annotator-select"
            value={annotator}
            onChange={(e) => setAnnotator(e.target.value)}
            disabled={saving}
            className="bg-gray-900 border border-gray-700 text-gray-100 text-sm rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-violet-500"
          >
            {ANNOTATORS.map((a) => (
              <option key={a.value} value={a.value}>
                {a.label}
              </option>
            ))}
          </select>

          <button
            type="button"
            onClick={() => setGuideOpen((v) => !v)}
            className="px-3 py-2 text-xs font-medium rounded-lg border border-gray-700 bg-gray-900 text-gray-300 hover:bg-gray-800 hover:text-white transition-colors"
          >
            {guideOpen ? 'Hide label guide' : 'Label guide'}
          </button>
        </div>
      </div>

      {/* Collapsible label guide panel */}
      {guideOpen && (
        <section className="rounded-xl border border-gray-800 bg-gray-900/90 p-5 space-y-4 text-sm text-gray-300">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold text-white">Label guide (v1.0)</h2>
            <span className="text-xs text-gray-500">docs/LABEL_GUIDE.md</span>
          </div>
          <p className="text-xs text-gray-400">
            Label one post at a time using only the post text, platform, and media flag. Ignore
            emojis, hashtags, URLs, and @mentions when deciding the language.
          </p>
          <div className="grid gap-4 md:grid-cols-3 text-xs">
            <div>
              <h3 className="font-semibold text-violet-300 mb-1.5">language_label</h3>
              <ul className="space-y-1 text-gray-400">
                {LANGUAGE_OPTIONS.map((o) => (
                  <li key={o.value}>
                    <span className="text-gray-200 font-mono">{o.value}</span>: {o.hint}
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h3 className="font-semibold text-violet-300 mb-1.5">content_type</h3>
              <p className="text-gray-500 mb-1.5">
                Priority: hiring_corporate &gt; event &gt; festive &gt; promotional &gt;
                engagement_question &gt; informational &gt; other
              </p>
              <ul className="space-y-1 text-gray-400">
                {CONTENT_TYPE_OPTIONS.map((o) => (
                  <li key={o.value}>
                    <span className="text-gray-200 font-mono">{o.value}</span>: {o.hint}
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h3 className="font-semibold text-violet-300 mb-1.5">sentiment</h3>
              <ul className="space-y-1 text-gray-400">
                {SENTIMENT_OPTIONS.map((o) => (
                  <li key={o.value}>
                    <span className="text-gray-200 font-mono">{o.value}</span>: {o.hint}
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
          className="rounded-lg border border-amber-500/30 bg-amber-500/10 px-4 py-2.5 text-sm text-amber-200 flex items-center justify-between"
        >
          <span>{notice}</span>
          <button
            type="button"
            onClick={() => setNotice(null)}
            className="text-xs text-amber-300 hover:text-white ml-4"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Loading state */}
      {loading && (
        <div className="flex flex-col items-center justify-center py-24 rounded-xl border border-gray-800 bg-gray-900">
          <div className="w-8 h-8 border-2 border-violet-500 border-t-transparent rounded-full animate-spin mb-3" />
          <p className="text-sm text-gray-400">Loading next post...</p>
        </div>
      )}

      {/* Load error state */}
      {!loading && loadError && (
        <div className="rounded-xl border border-red-500/30 bg-red-950/30 p-6 space-y-3">
          <h2 className="text-base font-semibold text-red-200">
            {loadError.status === 404
              ? 'Dataset endpoint not found (404)'
              : 'Could not load posts'}
          </h2>
          <p className="text-sm text-red-300/90">
            {loadError.status === 404
              ? 'The requested dataset resource could not be found. Check that the backend dataset routes are available.'
              : loadError.message}
          </p>
          <button
            type="button"
            onClick={() => loadQueue(annotator)}
            className="px-4 py-2 rounded-lg bg-red-600 hover:bg-red-500 text-white text-sm font-medium transition-colors"
          >
            Retry
          </button>
        </div>
      )}

      {/* Empty state */}
      {!loading && !loadError && !currentPost && (
        <div className="text-center py-20 rounded-xl border border-dashed border-gray-800 bg-gray-900/40 px-6">
          <h2 className="text-lg font-medium text-gray-200">
            No posts left to label for this annotator
          </h2>
          <p className="text-sm text-gray-500 mt-1">
            Switch annotator above or refresh to check for newly added posts.
          </p>
          <button
            type="button"
            onClick={() => loadQueue(annotator)}
            className="mt-5 px-4 py-2 rounded-lg border border-gray-700 bg-gray-900 hover:bg-gray-800 text-sm text-gray-200 transition-colors"
          >
            Refresh
          </button>
        </div>
      )}

      {/* Active single-post annotation view */}
      {!loading && !loadError && currentPost && (
        <form onSubmit={handleSave} className="space-y-6">
          {/* Post card (strictly no likes, comments, shares, or follower counts) */}
          <article className="rounded-xl border border-gray-800 bg-gray-900 p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2.5 flex-wrap">
                <span
                  className={`px-2.5 py-0.5 rounded-full text-xs font-semibold uppercase tracking-wide border ${platformBadgeStyle(
                    currentPost.platform
                  )}`}
                >
                  {currentPost.platform || 'unknown'}
                </span>
                <span className="text-sm font-medium text-gray-200">{accountName}</span>
                {typeof currentPost.has_media === 'boolean' && (
                  <span className="px-2 py-0.5 rounded text-xs bg-gray-800 text-gray-400 border border-gray-700">
                    {currentPost.has_media ? 'Has media' : 'Text only'}
                  </span>
                )}
              </div>

              {postUrl ? (
                <a
                  href={postUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-xs font-medium text-violet-400 hover:text-violet-300 underline underline-offset-2"
                >
                  Original post ↗
                </a>
              ) : (
                <span className="text-xs text-gray-500">No original link</span>
              )}
            </div>

            <div className="rounded-lg bg-gray-950/70 border border-gray-800 p-4">
              <p
                dir={isUrdu ? 'rtl' : undefined}
                lang={isUrdu ? 'ur' : undefined}
                style={isUrdu ? { fontFamily: "'Noto Nastaliq Urdu', serif" } : undefined}
                className={`whitespace-pre-wrap break-words text-gray-100 ${
                  isUrdu ? 'text-lg leading-[2.2] text-right' : 'text-base leading-relaxed'
                }`}
              >
                {postText || '(Empty post text)'}
              </p>
            </div>
          </article>

          {/* Save error card */}
          {saveError && (
            <div className="rounded-xl border border-red-500/30 bg-red-950/30 p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <div>
                <p className="text-sm font-medium text-red-200">
                  {saveError.status === 404 ? 'Post not found (404)' : 'Failed to save annotation'}
                </p>
                <p className="text-xs text-red-300/90 mt-0.5">{saveError.message}</p>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                {saveError.status === 404 ? (
                  <button
                    type="button"
                    onClick={handleSkipMissing}
                    className="px-3 py-1.5 rounded-lg bg-red-600 hover:bg-red-500 text-white text-xs font-medium"
                  >
                    Skip to next post
                  </button>
                ) : (
                  <button
                    type="submit"
                    disabled={!canSave}
                    className="px-3 py-1.5 rounded-lg bg-red-600 hover:bg-red-500 text-white text-xs font-medium disabled:opacity-50"
                  >
                    Retry
                  </button>
                )}
              </div>
            </div>
          )}

          {/* Label groups */}
          <div className="rounded-xl border border-gray-800 bg-gray-900 p-6 space-y-6">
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
              <label htmlFor="annotation-notes" className="block text-sm font-medium text-gray-200 mb-2">
                Notes (optional)
              </label>
              <textarea
                id="annotation-notes"
                rows={2}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Doubts, 'exclude', reason for 'other', sarcasm..."
                className="w-full rounded-lg border border-gray-700 bg-gray-950 px-3 py-2 text-sm text-gray-100 placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-violet-500"
              />
            </div>

            <div className="flex items-center justify-between pt-2 border-t border-gray-800">
              <span className="text-xs text-gray-500">
                {languageLabel && contentType && sentiment
                  ? 'Ready to save'
                  : 'Select all three labels to continue'}
              </span>
              <button
                type="submit"
                disabled={!canSave}
                className="px-5 py-2.5 rounded-lg bg-violet-600 hover:bg-violet-500 disabled:bg-gray-800 disabled:text-gray-500 disabled:cursor-not-allowed text-white text-sm font-medium transition-colors"
              >
                {saving ? 'Saving...' : 'Save & next'}
              </button>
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
      <legend className="text-sm font-medium text-gray-200 mb-2.5">{title}</legend>
      <div className={`grid grid-cols-1 ${columns} gap-2.5`}>
        {options.map((opt) => {
          const selected = value === opt.value
          return (
            <label
              key={opt.value}
              className={`flex items-start gap-2.5 rounded-lg border p-3 cursor-pointer transition-colors ${
                selected
                  ? 'border-violet-500 bg-violet-600/15 text-white'
                  : 'border-gray-800 bg-gray-950/60 text-gray-300 hover:border-gray-700'
              }`}
            >
              <input
                type="radio"
                name={name}
                value={opt.value}
                checked={selected}
                onChange={() => onChange(opt.value)}
                className="mt-0.5 accent-violet-500 shrink-0"
              />
              <span className="min-w-0">
                <span className="block text-sm font-medium">{opt.label}</span>
                <span className="block text-xs text-gray-400 mt-0.5">{opt.hint}</span>
              </span>
            </label>
          )
        })}
      </div>
    </fieldset>
  )
}
