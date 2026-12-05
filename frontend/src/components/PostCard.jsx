import { useState } from 'react'
import { api } from '../services/api'
import Button from './Button'
import ScoreBreakdown from './ScoreBreakdown'
import { PLATFORM_LIMITS, PLATFORM_LABELS, PLATFORM_BADGE } from '../constants/platforms'

export default function PostCard({ post, onUpdate, onSimulatePublish }) {
  const [editing, setEditing] = useState(false)
  const [editText, setEditText] = useState(post.text)
  const [editHashtags, setEditHashtags] = useState(post.hashtags?.join(' ') ?? '')
  const [saving, setSaving] = useState(false)
  const [saveError, setSaveError] = useState(null)
  const [publishing, setPublishing] = useState(false)
  const [scoreOpen, setScoreOpen] = useState(false)

  const isUrdu = post.language_mode === 'ur'
  const limit = PLATFORM_LIMITS[post.platform] ?? 2200
  const tags = editHashtags.split(/\s+/).filter(Boolean)
  const tagStr = tags.join(' ')
  const charCount = editText.length + (tagStr.length > 0 ? tagStr.length + 1 : 0)
  const overLimit = charCount > limit

  function handleEdit() {
    setEditText(post.text)
    setEditHashtags(post.hashtags?.join(' ') ?? '')
    setSaveError(null)
    setEditing(true)
  }

  function handleCancel() {
    setEditing(false)
    setSaveError(null)
  }

  async function handleSave() {
    setSaving(true)
    setSaveError(null)
    try {
      const updated = await api.updatePost(post.id, {
        text: editText,
        hashtags: editHashtags.split(/\s+/).filter((t) => t.startsWith('#')),
      })
      onUpdate(updated)
      setEditing(false)
    } catch (err) {
      setSaveError(err.message)
    } finally {
      setSaving(false)
    }
  }

  async function handlePublish() {
    setPublishing(true)
    try {
      await onSimulatePublish(post.id)
    } finally {
      setPublishing(false)
    }
  }

  return (
    <div
      className="rounded-[var(--radius-card)] bg-surface border border-border shadow-[var(--shadow-card)] overflow-hidden"
      data-testid="post-card"
    >
      {/* Platform header */}
      <div className="flex flex-wrap items-center justify-between gap-2 px-5 py-3 bg-surface-muted/70 border-b border-border">
        <div className="flex flex-wrap items-center gap-2">
          <span className={`text-xs font-semibold px-2.5 py-0.5 rounded-full ${PLATFORM_BADGE[post.platform] ?? 'bg-ink text-white'}`}>
            {PLATFORM_LABELS[post.platform] ?? post.platform.toUpperCase()}
          </span>
          {post.edited && (
            <span className="text-xs font-medium px-2.5 py-0.5 bg-accent-tint text-accent border border-accent-border rounded-full">
              Edited
            </span>
          )}
          {post.publish_status === 'simulated' && (
            <span
              className="text-xs font-medium px-2.5 py-0.5 bg-surface text-ink-secondary border border-border-strong rounded-full"
              data-testid="simulated-badge"
            >
              SIMULATED — not posted to {PLATFORM_LABELS[post.platform]}
            </span>
          )}
        </div>

        {/* Format checks */}
        <div className="flex flex-wrap items-center gap-1.5">
          {post.format_checks?.map((fc) => (
            <span
              key={fc.rule}
              title={fc.detail}
              className={`text-xs px-2 py-0.5 rounded-full border font-mono ${
                fc.passed
                  ? 'bg-success-bg text-success border-success-border'
                  : 'bg-danger-bg text-danger border-danger-border'
              }`}
            >
              {fc.detail}
            </span>
          ))}
        </div>
      </div>

      {/* Content */}
      <div className="p-5 bg-surface">
        {editing ? (
          <>
            <textarea
              value={editText}
              onChange={(e) => setEditText(e.target.value)}
              rows={6}
              dir={isUrdu ? 'rtl' : 'ltr'}
              lang={isUrdu ? 'ur' : undefined}
              className={`w-full px-3.5 py-2.5 rounded-[var(--radius-control)] bg-surface border ${
                overLimit ? 'border-danger focus:ring-danger/25' : 'border-border-strong focus:ring-accent/25 focus:border-accent'
              } text-ink placeholder:text-ink-muted text-sm focus:outline-none focus:ring-2 resize-none transition-colors ${
                isUrdu ? 'urdu-text' : ''
              }`}
              data-testid="post-textarea"
            />

            {/* Character counter */}
            <div className="flex items-center justify-between gap-3 mt-2 mb-3">
              <input
                type="text"
                value={editHashtags}
                onChange={(e) => setEditHashtags(e.target.value)}
                placeholder="#Hashtag1 #Hashtag2"
                aria-label="Hashtags"
                className="flex-1 px-3 py-1.5 rounded-[var(--radius-control)] bg-surface border border-border-strong text-ink text-xs focus:outline-none focus:ring-2 focus:ring-accent/25 focus:border-accent"
              />
              <span
                className={`text-xs font-mono font-semibold tabular-nums ${overLimit ? 'text-danger' : 'text-ink-muted'}`}
                data-testid="char-counter"
                data-over-limit={overLimit ? 'true' : 'false'}
              >
                {charCount}/{limit}
              </span>
            </div>

            {saveError && <p className="text-xs text-danger mb-2 font-medium">{saveError}</p>}

            <div className="flex gap-2">
              <Button
                variant="primary"
                size="sm"
                onClick={handleSave}
                loading={saving}
                disabled={overLimit}
              >
                {saving ? 'Saving…' : 'Save'}
              </Button>
              <Button
                variant="ghost"
                size="sm"
                onClick={handleCancel}
                className="bg-surface-muted hover:bg-border text-ink-secondary"
              >
                Cancel
              </Button>
            </div>
          </>
        ) : (
          <>
            {/* Post text */}
            <p
              className={`text-ink text-sm leading-relaxed whitespace-pre-wrap mb-3 ${isUrdu ? 'urdu-text text-right text-base' : ''}`}
              dir={isUrdu ? 'rtl' : 'ltr'}
              lang={isUrdu ? 'ur' : undefined}
            >
              {post.text}
            </p>

            {/* Hashtags */}
            {post.hashtags?.length > 0 && (
              <div className="flex flex-wrap gap-1.5 mb-4" dir={isUrdu ? 'rtl' : 'ltr'}>
                {post.hashtags.map((tag) => (
                  <span
                    key={tag}
                    className="text-xs font-medium text-accent bg-accent-tint px-2.5 py-0.5 rounded-full border border-accent-border"
                  >
                    {tag}
                  </span>
                ))}
              </div>
            )}

            {/* Score summary + actions */}
            <div className="flex items-center justify-between flex-wrap gap-3 pt-3.5 border-t border-border">
              {post.score && (
                <button
                  type="button"
                  onClick={() => setScoreOpen((v) => !v)}
                  className="flex items-center gap-2 group rounded-lg px-1.5 py-1 -ml-1.5 hover:bg-surface-muted transition-colors"
                  data-testid="score-toggle"
                  aria-expanded={scoreOpen}
                >
                  <ScoreMeter total={post.score.total} />
                  <span className="text-xs text-ink-muted group-hover:text-ink transition-colors">
                    {scoreOpen ? 'Hide breakdown ↑' : 'View breakdown ↓'}
                  </span>
                </button>
              )}

              <div className="flex gap-2">
                {post.publish_status !== 'simulated' && (
                  <Button
                    variant="secondary"
                    size="sm"
                    onClick={handlePublish}
                    loading={publishing}
                    className="text-ink-secondary"
                  >
                    {publishing ? 'Simulating…' : 'Simulate publish'}
                  </Button>
                )}
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={handleEdit}
                >
                  Edit
                </Button>
              </div>
            </div>
          </>
        )}
      </div>

      {/* Score breakdown (expandable) */}
      {scoreOpen && post.score && !editing && (
        <div className="border-t border-border">
          <ScoreBreakdown score={post.score} />
        </div>
      )}
    </div>
  )
}

function ScoreMeter({ total }) {
  const color = total >= 80 ? 'text-success' : total >= 60 ? 'text-warning' : 'text-danger'
  return (
    <span className={`text-sm font-bold tabular-nums ${color}`} data-testid="score-total">
      {total}/100
    </span>
  )
}
