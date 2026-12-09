import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import SplashCursor from '../components/SplashCursor'
import PhoneMock from '../components/PhoneMock'
import './LandingPage.css'

const ENABLE_SPLASH_CURSOR = true
const PLUS_JAKARTA_URL =
  'https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600&display=swap'

const SUPPORT_ITEMS = [
  {
    icon: '✎',
    title: 'Brand profiles',
    desc: 'Capture your industry, target audience, tone tags, writing guidelines, prohibited phrases, and real example posts.',
  },
  {
    icon: '▤',
    title: 'Campaign briefs',
    desc: 'Set the topic, objective, key message, call to action, target platforms, and language mode in one structured brief.',
  },
  {
    icon: '▦',
    title: 'Multi-platform drafts',
    desc: 'Generate tailored drafts for LinkedIn, Instagram, and X from a single campaign brief without losing brand voice.',
  },
  {
    icon: '☺',
    title: 'Edit & re-score',
    desc: 'Refine copy inline with live character counters and re-run the 5-dimension rubric whenever you adjust a draft.',
  },
  {
    icon: '↻',
    title: 'History & export',
    desc: 'Review past generation runs side-by-side and export any campaign cleanly as TXT, Markdown, or JSON.',
  },
]

export default function LandingPage() {
  const rootRef = useRef(null)
  const footerRef = useRef(null)
  const [cursorEnabled, setCursorEnabled] = useState(false)
  const [prefersReduced, setPrefersReduced] = useState(false)
  const [scrolled, setScrolled] = useState(false)

  useEffect(() => {
    if (typeof document === 'undefined') return
    const link = document.createElement('link')
    link.rel = 'stylesheet'
    link.href = PLUS_JAKARTA_URL
    link.dataset.deepdraftLandingFont = 'true'
    document.head.appendChild(link)
    return () => {
      link.remove()
    }
  }, [])

  useEffect(() => {
    if (typeof window === 'undefined') return
    const reducedMq = window.matchMedia?.('(prefers-reduced-motion: reduce)')
    const coarseMq = window.matchMedia?.('(pointer: coarse)')

    const sync = () => {
      const reduced = reducedMq?.matches ?? false
      const isTouch = coarseMq?.matches ?? false
      setPrefersReduced(reduced)
      setCursorEnabled(ENABLE_SPLASH_CURSOR && !reduced && !isTouch)
    }

    sync()
    reducedMq?.addEventListener?.('change', sync)
    coarseMq?.addEventListener?.('change', sync)
    return () => {
      reducedMq?.removeEventListener?.('change', sync)
      coarseMq?.removeEventListener?.('change', sync)
    }
  }, [])

  // Scroll-reveal IntersectionObserver + one-shot stat count-up (only 3, 3, 5)
  useEffect(() => {
    const root = rootRef.current
    if (!root) return

    const targets = root.querySelectorAll('[data-reveal]')
    if (prefersReduced || typeof IntersectionObserver === 'undefined') {
      targets.forEach((el) => el.classList.add('is-in'))
      return
    }

    root.classList.add('js-reveal')

    const animateCount = (el, target) => {
      const suffix = el.dataset.suffix || ''
      const start = performance.now()
      const duration = 650
      const step = (now) => {
        const progress = Math.min(1, (now - start) / duration)
        const eased = 1 - Math.pow(1 - progress, 3)
        const val = Math.round(eased * target)
        el.textContent = `${val}${suffix}`
        if (progress < 1) requestAnimationFrame(step)
      }
      requestAnimationFrame(step)
    }

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          const el = entry.target
          if (entry.isIntersecting) {
            el.classList.add('is-in')
            const counter = el.querySelector('[data-count]')
            if (counter && !counter.dataset.counted) {
              counter.dataset.counted = 'true'
              const target = Number(counter.dataset.count)
              if (Number.isFinite(target)) animateCount(counter, target)
            }
          } else {
            el.classList.remove('is-in')
            el.dataset.from = entry.boundingClientRect.top <= 0 ? 'top' : 'bottom'
          }
        })
      },
      { threshold: 0.15, rootMargin: '0px 0px -40px 0px' }
    )

    targets.forEach((el) => observer.observe(el))

    return () => {
      observer.disconnect()
      root.classList.remove('js-reveal')
    }
  }, [prefersReduced])

  // Passive rAF-throttled scroll parallax + nav scroll state
  useEffect(() => {
    if (typeof window === 'undefined') return
    const root = rootRef.current
    let rafId = 0

    const update = () => {
      rafId = 0
      const y = window.scrollY || 0
      setScrolled(y > 40)

      if (!root || prefersReduced) return
      root.style.setProperty('--px-rings', `${Math.min(40, y * 0.08).toFixed(1)}px`)
      root.style.setProperty('--px-hero-phones', `${Math.max(-28, -y * 0.05).toFixed(1)}px`)

      if (footerRef.current) {
        const rect = footerRef.current.getBoundingClientRect()
        const vh = window.innerHeight || 800
        const progress = Math.max(0, Math.min(1, (vh - rect.top) / (rect.height + 120)))
        const offset = (1 - progress) * 26
        root.style.setProperty('--px-footer-phones', `${offset.toFixed(1)}px`)
      }
    }

    const onScroll = () => {
      if (!rafId) rafId = requestAnimationFrame(update)
    }

    update()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => {
      window.removeEventListener('scroll', onScroll)
      if (rafId) cancelAnimationFrame(rafId)
    }
  }, [prefersReduced])

  return (
    <div ref={rootRef} className="dd-landing">
      {cursorEnabled && (
        <SplashCursor
          colors={['#5a55b4', '#4f8cff', '#9ff3ee']}
          rainbow={false}
          theme="light"
          intensity={0.22}
          size={0.85}
          force={0.75}
          swirl={2}
          trail={0.45}
          momentum={0.6}
          shading={0.4}
          glow={0}
          quality="low"
          clickSplash={true}
          intro={false}
          zIndex={50}
        />
      )}

      <div className="page">
        {/* 1. NAV */}
        <nav aria-label="Primary navigation" className={scrolled ? 'is-scrolled' : ''}>
          <a className="logo" href="#top">
            <i aria-hidden="true" />
            DeepDraft
          </a>
          <ul>
            <li>
              <a href="#features">Features</a>
            </li>
            <li>
              <a href="#how-it-works">How it works</a>
            </li>
            <li>
              <a href="#languages">Languages</a>
            </li>
            <li>
              <a href="#about">About</a>
            </li>
          </ul>
          <Link className="btn" to="/dashboard">
            Open dashboard
          </Link>
        </nav>

        {/* 2. HERO */}
        <header className="hero" id="top">
          <div className="rings" aria-hidden="true" />
          <h1>
            <span>
              <b>One brief. Every platform.</b>
            </span>
            <span>
              <b>In your brand&apos;s voice.</b>
            </span>
          </h1>
          <p>
            AI-powered brand-adaptive content for LinkedIn, Instagram and X, in English, Urdu and Roman Urdu.
          </p>
          <div className="cta">
            <a className="btn w" href="#how-it-works">
              See how it works
            </a>
            <Link className="btn p" to="/brands/new">
              Create a brand
            </Link>
          </div>

          <div className="phones-parallax">
            <div className="phones">
              <PhoneMock variant="dark">
                <div className="sub-tag">LinkedIn · X</div>
                <div className="who">
                  <i aria-hidden="true" />
                  Chai Junction (fictional demo)
                </div>
                <p className="draft-copy">
                  Winter drinks land at Chai Junction on 1 Dec. Swing by any Lahore branch with your crew this weekend.
                </p>
                <div className="draft-tags">#ChaiJunction #Lahore #WinterMenu</div>
                <div className="lbl" style={{ display: 'flex', justifyContent: 'space-between', marginTop: '10px' }}>
                  <span>X character check</span>
                  <span>214/280</span>
                </div>
                <div className="bar">
                  <u />
                </div>
                <div className="pb">
                  <span>Edit draft</span>
                  <span>Re-score</span>
                </div>
              </PhoneMock>

              <PhoneMock variant="light">
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    fontSize: '10px',
                    fontWeight: 600,
                    marginTop: '2px',
                  }}
                >
                  <span>Rubric Score</span>
                  <span className="exp-badge">Experimental</span>
                </div>
                <div className="lbl" style={{ marginTop: '8px' }}>
                  Consistency breakdown
                </div>
                <div className="amt" style={{ fontSize: '19px' }}>
                  85 / 100
                </div>
                <div className="donut" style={{ marginTop: '6px' }} />
              </PhoneMock>
            </div>
          </div>
        </header>

        {/* 3. SECTION HEAD + STATS + 4. BENTO */}
        <section className="sec" id="features">
          <div className="wrap">
            <div className="head">
              <h2 data-reveal="left">One brief. Three feeds. Zero guesswork.</h2>
              <div className="r" data-reveal="right" style={{ '--d': '100ms' }}>
                Define your brand voice once, generate platform-ready drafts, and inspect every check before exporting.
                <br />
                <Link className="btn p" to="/brands/new">
                  Create a brand
                </Link>
              </div>
            </div>

            <div className="stats">
              <div className="stat" data-reveal="up" style={{ '--d': '0ms' }}>
                <small>▤ Platforms</small>
                <strong data-count="3" data-suffix=" platforms">
                  3 platforms
                </strong>
                <p>LinkedIn, Instagram, X — each checked against its character and hashtag rules.</p>
              </div>
              <div className="stat" data-reveal="up" style={{ '--d': '100ms' }}>
                <small>🌐 Languages</small>
                <strong data-count="3" data-suffix=" modes">
                  3 modes
                </strong>
                <p>English, Urdu, and Roman Urdu — switchable per campaign without rewriting your brand.</p>
              </div>
              <div className="stat" data-reveal="up" style={{ '--d': '200ms' }}>
                <small>◎ Scoring</small>
                <strong data-count="5" data-suffix=" dimensions">
                  5 dimensions
                </strong>
                <p>Transparent rubric covering phrases, format, language match, brief coverage, and voice.</p>
              </div>
            </div>
          </div>

          <div className="bento" id="languages">
            <div className="cell" data-reveal="up" style={{ '--d': '0ms' }}>
              <h3>Brand profiles that remember your voice</h3>
              <p>
                Store tone tags, audience notes, writing guidelines, prohibited phrases, and real example posts in one reusable profile.
              </p>
              <div className="cards">
                <div className="card k">
                  Tone &amp; Rules
                  <span className="card-meta">Warm · Concise · No clichés</span>
                </div>
                <div className="card v">
                  DeepDraft Voice
                  <span className="chip" />
                  <span className="mc" />
                  <span className="card-meta">Chai Junction (fictional demo)</span>
                </div>
              </div>
            </div>

            <div className="cell" data-reveal="up" style={{ '--d': '100ms' }}>
              <h3>Consistency score with per-dimension explanation</h3>
              <p>
                Inspect how each draft scores across five rules, clearly marked as an experimental rubric rather than a black-box claim.
              </p>
              <div className="bal">
                <small>
                  Rubric score · <span className="exp-badge">Experimental</span>
                </small>
                <strong>
                  85 / 100 <span style={{ fontSize: '11px', opacity: 0.6 }}>5 checks</span>
                </strong>
                <span className="o" aria-hidden="true" />
                <div className="acts">
                  <span>✎ Edit &amp; Re-score</span>
                  <span>↓ Export JSON</span>
                </div>
              </div>
            </div>

            <div className="cell" data-reveal="up" style={{ '--d': '180ms' }}>
              <h3>Format checks per platform</h3>
              <p>
                Live character counters, hashtag limits, and call-to-action checks keep every LinkedIn, Instagram, and X draft within bounds.
              </p>
              <div className="chart">
                <div className="donut" />
                <em>
                  214/280
                  <small>X limit ok · CTA found</small>
                </em>
              </div>
            </div>

            <div className="cell" data-reveal="up" style={{ '--d': '260ms' }}>
              <h3>Urdu right-to-left support</h3>
              <p>
                Urdu-script drafts render right-to-left in Noto Nastaliq Urdu alongside English and Roman Urdu campaigns.
              </p>
              <div className="map">
                <svg viewBox="0 0 300 190" preserveAspectRatio="none" aria-hidden="true">
                  <g fill="none" stroke="#5a55b4" strokeWidth="1">
                    <path d="M55 34 Q105 -4 148 44" />
                    <path d="M148 44 Q196 -2 238 30" />
                    <path d="M148 44 Q98 92 78 102" />
                    <path d="M238 30 Q260 74 236 92" />
                  </g>
                </svg>
                <span className="flag" style={{ left: '42px', top: '20px' }}>
                  EN
                </span>
                <span className="flag" style={{ left: '134px', top: '30px' }}>
                  اردو
                </span>
                <span className="flag" style={{ left: '224px', top: '18px' }}>
                  RU
                </span>
                <div className="urdu-sample">
                  <p className="urdu-text" dir="rtl" lang="ur">
                    لاہور کی سرد شامیں اور چائے جنکشن کا نیا ونٹر مینو — اس ویک اینڈ ضرور تشریف لائیں!
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 5. SUPPORT GRID */}
        <section id="how-it-works">
          <div className="support">
            <div className="t" data-reveal="left">
              <h2>Everything in one studio</h2>
              <p>
                <b>From brand setup to export-ready drafts in three focused steps.</b>
              </p>
            </div>
            {SUPPORT_ITEMS.map((item, idx) => (
              <div key={item.title} data-reveal="up" style={{ '--d': `${(idx + 1) * 80}ms` }}>
                <div className="ic" aria-hidden="true">
                  {item.icon}
                </div>
                <h3>{item.title}</h3>
                <p className="s">{item.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* 6. BRIEF TO EXPORT IN ONE FLOW (3 PLATFORM CARDS) */}
        <section className="wrap" style={{ paddingTop: '10px' }} id="about">
          <div className="head">
            <h2 data-reveal="left">Brief to Export in One Flow</h2>
            <div className="r" data-reveal="right" style={{ '--d': '100ms' }}>
              One structured brief produces editable sample drafts for every selected platform, ready to copy or export.
              <br />
              <Link className="btn p" to="/dashboard">
                Open dashboard
              </Link>
            </div>
          </div>

          <div className="testi">
            {/* Panel 1: LinkedIn-style post card */}
            <div className="tcol a" data-reveal="up" style={{ '--d': '0ms' }}>
              <div className="flow-card">
                <div className="flow-head">
                  <div className="flow-author">
                    <span className="flow-avatar">CJ</span>
                    <span>Chai Junction (fictional demo)</span>
                  </div>
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="#0a66c2" aria-label="LinkedIn">
                    <path d="M4.98 3.5C4.98 4.88 3.87 6 2.5 6S0 4.88 0 3.5 1.12 1 2.5 1s2.48 1.12 2.48 2.5zM.5 8h4V23h-4V8zm7.5 0h3.8v2.05h.05c.53-1 1.83-2.05 3.77-2.05 4.03 0 4.78 2.65 4.78 6.1V23h-4v-7.8c0-1.86-.03-4.25-2.59-4.25-2.59 0-2.99 2.02-2.99 4.11V23h-4V8z" />
                  </svg>
                </div>
                <p className="flow-copy">
                  Winter mornings in Lahore hit differently with a warm cup in hand. Starting 1 December, Chai Junction introduces our seasonal menu for campus study sessions.
                </p>
                <div className="flow-tags">#ChaiJunction #Lahore #WinterMenu</div>
                <div className="flow-foot">
                  <span>Sample LinkedIn draft</span>
                  <span>1,240/3,000</span>
                </div>
              </div>
              <div className="tcol-cap">
                <span>1 - Brief</span>
              </div>
            </div>

            {/* Panel 2: X-style post card */}
            <div className="tcol b" data-reveal="up" style={{ '--d': '120ms' }}>
              <div className="flow-card">
                <div className="flow-head">
                  <div className="flow-author">
                    <span className="flow-avatar">CJ</span>
                    <span>Chai Junction</span>
                  </div>
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-label="X">
                    <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z" />
                  </svg>
                </div>
                <p className="flow-copy">
                  Winter drinks land at Chai Junction on 1 Dec. Swing by any Lahore branch with your crew this weekend.
                </p>
                <div className="flow-tags">#ChaiJunction #Lahore</div>
                <div className="flow-foot">
                  <span className="check-pill">✓ Format ok</span>
                  <span>214/280</span>
                </div>
              </div>
              <div className="tcol-cap">
                <span>2 - Drafts</span>
              </div>
            </div>

            {/* Panel 3: Instagram-style post card with CSS/SVG chai cup */}
            <div className="tcol c" data-reveal="up" style={{ '--d': '240ms' }}>
              <div className="flow-card">
                <div className="flow-head">
                  <div className="flow-author">
                    <span className="flow-avatar">CJ</span>
                    <span>chaijunction.demo</span>
                  </div>
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#161616" strokeWidth="2" aria-label="Instagram">
                    <rect x="2" y="2" width="20" height="20" rx="5" />
                    <circle cx="12" cy="12" r="4.5" />
                    <circle cx="17.5" cy="6.5" r="1" fill="#161616" stroke="none" />
                  </svg>
                </div>
                <div className="ig-art" aria-hidden="true">
                  <svg width="86" height="86" viewBox="0 0 100 100" fill="none">
                    <path d="M38 24c0-5 5-7 5-12M50 22c0-6 5-8 5-13M62 24c0-5 5-7 5-12" stroke="#9ff3ee" strokeWidth="3" strokeLinecap="round" />
                    <path d="M26 36h44v24c0 12-10 20-22 20s-22-8-22-20V36z" fill="#fff" fillOpacity="0.95" />
                    <path d="M70 42h6c5 0 9 4 9 9s-4 9-9 9h-6" stroke="#9ff3ee" strokeWidth="4" strokeLinecap="round" />
                    <ellipse cx="48" cy="36" rx="22" ry="4.5" fill="#9ff3ee" />
                    <path d="M20 84h56" stroke="rgba(255,255,255,0.65)" strokeWidth="4" strokeLinecap="round" />
                  </svg>
                </div>
                <p className="flow-copy">
                  Thandi hawa aur garam chai — winter menu starts 1 Dec!
                </p>
                <div className="flow-tags">#ChaiJunction #WinterVibes</div>
              </div>
              <div className="tcol-cap">
                <span>3 - Export</span>
                <span className="export-chips">
                  <span>TXT</span>
                  <span>MD</span>
                  <span>JSON</span>
                </span>
              </div>
            </div>
          </div>
        </section>

        {/* 7. BIG CTA */}
        <section className="big" data-reveal="fade">
          <div>
            <h2>
              <span>
                <b>From one brief to</b>
              </span>
              <span>
                <b>ready-to-edit posts.</b>
              </span>
            </h2>
            <p>
              Create a brand profile, run a campaign brief across LinkedIn, Instagram, and X, and export clean drafts in seconds.
            </p>
            <div className="stores">
              <Link className="store" to="/dashboard">
                Open dashboard
              </Link>
              <Link className="store" to="/brands/new">
                Create a brand
              </Link>
            </div>
          </div>
        </section>

        {/* 8. FOOTER */}
        <footer ref={footerRef} data-reveal="fade">
          <a className="logo" href="#top">
            <i aria-hidden="true" />
            DeepDraft
          </a>
          <span className="big-o" aria-hidden="true" />
          <span className="big-o" aria-hidden="true" />
          <span className="big-o" aria-hidden="true" />

          <div className="fl l">
            <a href="#features">Features</a>
            <a href="#how-it-works">Docs</a>
            <a href="#languages">Languages</a>
            <a href="#about">Contact</a>
          </div>
          <div className="fl r">
            <Link to="/dashboard">Dashboard</Link>
            <Link to="/brands/new">Create a brand</Link>
            <a href="https://github.com" target="_blank" rel="noreferrer">
              GitHub
            </a>
            <a href="https://linkedin.com" target="_blank" rel="noreferrer">
              LinkedIn
            </a>
          </div>

          <div className="fphones-parallax" aria-hidden="true">
            <div className="fphones">
              <PhoneMock variant="dark" size="footer">
                <div className="sub-tag">Brand profile</div>
                <div style={{ fontSize: '10px', fontWeight: 600, color: '#fff' }}>
                  Chai Junction
                </div>
                <div className="f-chips">
                  <span>Warm</span>
                  <span>Concise</span>
                  <span>No clichés</span>
                </div>
              </PhoneMock>

              <PhoneMock variant="dark" size="footer-tall">
                <div className="sub-tag">Generated draft</div>
                <p className="draft-copy" style={{ marginTop: '4px' }}>
                  Winter drinks land at Chai Junction on 1 Dec. Swing by any Lahore branch!
                </p>
                <div className="draft-tags">#ChaiJunction #Lahore</div>
                <div className="lbl" style={{ display: 'flex', justifyContent: 'space-between', marginTop: '10px' }}>
                  <span>X check</span>
                  <span>214/280</span>
                </div>
                <div className="bar">
                  <u />
                </div>
              </PhoneMock>

              <PhoneMock variant="light" size="footer">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontSize: '8.5px', fontWeight: 600 }}>Score</span>
                  <span className="exp-badge">Experimental</span>
                </div>
                <div style={{ fontSize: '15px', fontWeight: 600, marginTop: '6px' }}>85 / 100</div>
                <div
                  className="donut"
                  style={{ width: '68px', height: '68px', marginTop: '8px', WebkitMask: 'radial-gradient(circle, transparent 0 22px, #000 23px)', mask: 'radial-gradient(circle, transparent 0 22px, #000 23px)' }}
                />
              </PhoneMock>
            </div>
          </div>
        </footer>
      </div>
    </div>
  )
}
