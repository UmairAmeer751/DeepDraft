import { useEffect, useRef } from 'react'

/**
 * Bidirectional scroll-reveal hook.
 * Observes `.reveal` elements inside the returned containerRef (or the container itself if it has `.reveal`).
 * Does NOT unobserve after first reveal: toggles visibility on enter/exit and sets entry direction
 * (slides up when scrolling down, slides down when scrolling back up).
 * Elements stay visible if IntersectionObserver is unavailable or prefers-reduced-motion is enabled.
 */
export function useReveal(deps = []) {
  const containerRef = useRef(null)

  useEffect(() => {
    const root = containerRef.current
    if (!root) return

    const prefersReduced =
      typeof window !== 'undefined' &&
      window.matchMedia?.('(prefers-reduced-motion: reduce)').matches

    if (prefersReduced || typeof IntersectionObserver === 'undefined') return

    const targets = root.classList.contains('reveal')
      ? [root, ...root.querySelectorAll('.reveal')]
      : Array.from(root.querySelectorAll('.reveal'))

    if (targets.length === 0) return

    const vh = window.innerHeight || 800
    targets.forEach((el) => {
      const rect = el.getBoundingClientRect()
      if (rect.top > vh * 0.94) {
        el.classList.remove('reveal-visible', 'reveal-from-top')
        el.classList.add('reveal-from-bottom')
      } else if (rect.bottom < vh * 0.06) {
        el.classList.remove('reveal-visible', 'reveal-from-bottom')
        el.classList.add('reveal-from-top')
      } else {
        el.classList.remove('reveal-from-bottom', 'reveal-from-top')
        el.classList.add('reveal-visible')
      }
    })

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          const el = entry.target
          if (entry.isIntersecting) {
            el.classList.remove('reveal-from-bottom', 'reveal-from-top')
            el.classList.add('reveal-visible')
          } else {
            el.classList.remove('reveal-visible')
            if (entry.boundingClientRect.top > 0) {
              el.classList.remove('reveal-from-top')
              el.classList.add('reveal-from-bottom')
            } else {
              el.classList.remove('reveal-from-bottom')
              el.classList.add('reveal-from-top')
            }
          }
        })
      },
      { threshold: 0.1, rootMargin: '-24px 0px -32px 0px' }
    )

    targets.forEach((el) => observer.observe(el))

    return () => observer.disconnect()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)

  return containerRef
}
