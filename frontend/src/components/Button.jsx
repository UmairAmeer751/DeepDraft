import { Link } from 'react-router-dom'

const VARIANTS = {
  primary:
    'bg-accent hover:bg-accent-hover text-white border border-transparent shadow-xs hover:shadow-sm',
  secondary:
    'bg-surface hover:bg-surface-muted text-ink border border-border-strong shadow-2xs hover:shadow-xs',
  ghost:
    'bg-transparent hover:bg-surface-muted text-ink-secondary hover:text-ink border border-transparent',
  danger:
    'bg-danger-bg hover:bg-danger text-danger hover:text-white border border-danger-border hover:border-danger',
}

const SIZES = {
  sm: 'px-3 py-1.5 text-xs gap-1.5 rounded-[var(--radius-control)]',
  md: 'px-4 py-2 text-sm gap-2 rounded-[var(--radius-control)]',
  lg: 'px-6 py-3 text-sm gap-2 rounded-full',
  pill: 'px-4 py-1.5 text-xs gap-1.5 rounded-full',
}

const BASE =
  'inline-flex items-center justify-center font-medium select-none cursor-pointer ' +
  'transition-all duration-150 ease-out ' +
  'hover:-translate-y-[1px] active:scale-[0.97] active:translate-y-0 ' +
  'focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent ' +
  'disabled:opacity-50 disabled:cursor-not-allowed disabled:pointer-events-none ' +
  'motion-reduce:transition-none motion-reduce:hover:translate-y-0 motion-reduce:active:scale-100'

/**
 * Shared Button component used for every button and button-like link in DeepDraft.
 * Supports variants (primary, secondary, ghost, danger), sizes (sm, md, lg, pill),
 * loading state, disabled state, React Router `to`, or `href`.
 */
export default function Button({
  variant = 'primary',
  size = 'md',
  loading = false,
  disabled = false,
  to,
  href,
  type = 'button',
  className = '',
  children,
  ...rest
}) {
  const classes = [
    BASE,
    VARIANTS[variant] ?? VARIANTS.primary,
    SIZES[size] ?? SIZES.md,
    className,
  ]
    .filter(Boolean)
    .join(' ')

  const content = (
    <>
      {loading && (
        <svg
          className="w-3.5 h-3.5 animate-spin shrink-0"
          viewBox="0 0 24 24"
          fill="none"
          aria-hidden="true"
        >
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="3" />
          <path
            className="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8v3a5 5 0 00-5 5H4z"
          />
        </svg>
      )}
      {children}
    </>
  )

  if (to) {
    return (
      <Link
        to={to}
        className={classes}
        aria-disabled={disabled || loading ? 'true' : undefined}
        {...rest}
      >
        {content}
      </Link>
    )
  }

  if (href) {
    return (
      <a href={href} className={classes} {...rest}>
        {content}
      </a>
    )
  }

  return (
    <button
      type={type}
      disabled={disabled || loading}
      className={classes}
      {...rest}
    >
      {content}
    </button>
  )
}
