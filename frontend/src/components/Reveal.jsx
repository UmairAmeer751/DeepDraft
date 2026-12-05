import { useReveal } from '../hooks/useReveal'

/**
 * Reusable scroll-reveal wrapper for card sections.
 */
export default function Reveal({ as: Component = 'div', className = '', children, ...rest }) {
  const ref = useReveal()
  return (
    <Component ref={ref} className={`reveal ${className}`.trim()} {...rest}>
      {children}
    </Component>
  )
}
