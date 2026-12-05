import Button from './Button'

/**
 * ExamplePostsEditor — repeater: platform dropdown + textarea, add/remove
 * Aim for 3–10 posts as per guide.
 */
const PLATFORMS = ['instagram', 'linkedin', 'x']

export default function ExamplePostsEditor({ posts = [], onChange }) {
  function addPost() {
    onChange([...posts, { platform: 'instagram', text: '' }])
  }

  function removePost(i) {
    onChange(posts.filter((_, idx) => idx !== i))
  }

  function updatePost(i, field, value) {
    onChange(posts.map((p, idx) => (idx === i ? { ...p, [field]: value } : p)))
  }

  return (
    <div className="space-y-3">
      {posts.map((post, i) => (
        <div key={i} className="rounded-[var(--radius-control)] bg-surface-muted/70 border border-border p-3.5 space-y-2.5">
          <div className="flex items-center gap-2">
            <select
              value={post.platform}
              onChange={(e) => updatePost(i, 'platform', e.target.value)}
              aria-label={`Example post ${i + 1} platform`}
              className="px-2.5 py-1.5 rounded-lg bg-surface border border-border-strong text-ink text-xs font-medium focus:outline-none focus:ring-2 focus:ring-accent/25 focus:border-accent"
            >
              {PLATFORMS.map((p) => (
                <option key={p} value={p}>
                  {p.charAt(0).toUpperCase() + p.slice(1)}
                </option>
              ))}
            </select>
            <span className="flex-1 text-xs text-ink-muted font-medium">Post #{i + 1}</span>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => removePost(i)}
              className="text-danger hover:text-danger hover:bg-danger-bg px-2 py-1"
            >
              Remove
            </Button>
          </div>
          <textarea
            value={post.text}
            onChange={(e) => updatePost(i, 'text', e.target.value)}
            placeholder="Paste or type a real post from this brand…"
            rows={2}
            className="w-full px-3 py-2 rounded-lg bg-surface border border-border-strong text-ink placeholder:text-ink-muted text-sm focus:outline-none focus:ring-2 focus:ring-accent/25 focus:border-accent resize-none transition-colors"
          />
        </div>
      ))}

      <Button
        variant="secondary"
        size="md"
        onClick={addPost}
        className="w-full border-dashed border-border-strong hover:border-accent hover:bg-accent-tint/40 text-ink-secondary hover:text-accent shadow-none"
      >
        + Add example post
      </Button>

      {posts.length > 0 && (
        <p className="text-xs text-ink-muted">
          {posts.length}/10 posts · {posts.length < 3 ? `Add ${3 - posts.length} more for best results` : 'Good — the model learns better from more examples'}
        </p>
      )}
    </div>
  )
}
