import { useState, useRef } from 'react'

/**
 * TagInput — reusable chip/tag input.
 * Press Enter or comma to add a tag. Click × to remove.
 */
export default function TagInput({ tags = [], onChange, placeholder = 'Type and press Enter' }) {
  const [input, setInput] = useState('')
  const inputRef = useRef(null)

  function addTag(raw) {
    const val = raw.trim().replace(/^,+|,+$/g, '').trim()
    if (!val || tags.includes(val)) return
    onChange([...tags, val])
    setInput('')
  }

  function removeTag(tag) {
    onChange(tags.filter((t) => t !== tag))
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' || e.key === ',') {
      e.preventDefault()
      addTag(input)
    } else if (e.key === 'Backspace' && !input && tags.length > 0) {
      removeTag(tags[tags.length - 1])
    }
  }

  return (
    <div
      className="flex flex-wrap gap-1.5 px-3 py-2 rounded-[var(--radius-control)] bg-surface border border-border-strong min-h-[42px] cursor-text focus-within:ring-2 focus-within:ring-accent/25 focus-within:border-accent transition-colors"
      onClick={() => inputRef.current?.focus()}
    >
      {tags.map((tag) => (
        <span
          key={tag}
          className="inline-flex items-center gap-1 text-xs font-medium px-2.5 py-0.5 bg-surface-muted text-ink border border-border rounded-full"
        >
          {tag}
          <button
            type="button"
            onClick={(e) => { e.stopPropagation(); removeTag(tag) }}
            aria-label={`Remove ${tag}`}
            className="text-ink-muted hover:text-ink transition-colors"
          >
            ×
          </button>
        </span>
      ))}
      <input
        ref={inputRef}
        type="text"
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyDown={handleKeyDown}
        onBlur={() => input && addTag(input)}
        placeholder={tags.length === 0 ? placeholder : ''}
        className="flex-1 min-w-[120px] bg-transparent text-ink text-sm placeholder:text-ink-muted outline-none"
      />
    </div>
  )
}
