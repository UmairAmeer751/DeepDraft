/**
 * Reusable iPhone-style frame for hero and footer mockups.
 * Keeps the dynamic island anchored inside the phone container.
 */
export default function PhoneMock({
  variant = 'dark',
  size = 'hero',
  time = '9:41',
  className = '',
  children,
}) {
  const sizeClass =
    size === 'footer-tall'
      ? 'phone-footer phone-footer-tall'
      : size === 'footer'
        ? 'phone-footer'
        : ''

  return (
    <div className={['phone', variant, sizeClass, className].filter(Boolean).join(' ')}>
      <span className="side-btn side-vol-up" aria-hidden="true" />
      <span className="side-btn side-vol-down" aria-hidden="true" />
      <span className="side-btn side-power" aria-hidden="true" />
      <div className="scr">
        <div className="island" aria-hidden="true" />
        <div className="st">
          <b>{time}</b>
          <span className="st-icons" aria-hidden="true">
            <span className="sig">▮▮▮</span>
            <span className="bat" />
          </span>
        </div>
        {children}
      </div>
    </div>
  )
}
