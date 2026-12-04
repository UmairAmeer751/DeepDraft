import Button from './Button'

export default function ErrorCard({ message, onRetry }) {
  return (
    <div
      role="alert"
      className="p-4 rounded-[var(--radius-card)] bg-danger-bg border border-danger-border flex items-start gap-3"
    >
      <svg
        className="w-5 h-5 text-danger shrink-0 mt-0.5"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth={1.75}
        aria-hidden="true"
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126ZM12 15.75h.007v.008H12v-.008Z"
        />
      </svg>
      <div className="flex-1 min-w-0">
        <p className="text-sm text-danger font-semibold mb-1">Something went wrong</p>
        <p className="text-xs text-danger/90 break-words leading-relaxed">{message}</p>
        {onRetry && (
          <Button
            variant="danger"
            size="sm"
            onClick={onRetry}
            className="mt-3"
          >
            Retry
          </Button>
        )}
      </div>
    </div>
  )
}
