import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import SplashCursor from '../components/SplashCursor'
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
  const [cursorEnabled, setCursorEnabled] = useState(false)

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

  return (
    <div className="dd-landing">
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
        <nav aria-label="Primary navigation">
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

          <div className="phones">
            <div className="phone dark">
              <div className="scr">
                <div className="st">
                  <b>9:41</b>
                  <span>LinkedIn · X</span>
                </div>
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
              </div>
            </div>

            <div className="phone light">
              <div className="notch" aria-hidden="true" />
              <div className="scr">
                <div className="st">
                  <b>9:41</b>
                  <span>Rubric</span>
                </div>
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    fontSize: '10px',
                    fontWeight: 600,
                    marginTop: '4px',
                  }}
                >
                  <span>Score</span>
                  <span className="exp-badge">Experimental</span>
                </div>
                <div className="lbl" style={{ marginTop: '10px' }}>
                  Consistency breakdown
                </div>
                <div className="amt" style={{ fontSize: '19px' }}>
                  85 / 100
                </div>
                <div className="donut" style={{ marginTop: '6px' }} />
              </div>
            </div>
          </div>
        </header>

        {/* 3. SECTION HEAD + STATS + 4. BENTO */}
        <section className="sec" id="features">
          <div className="wrap">
            <div className="head">
              <h2>One brief. Three feeds. Zero guesswork.</h2>
              <div className="r">
                Define your brand voice once, generate platform-ready drafts, and inspect every check before exporting.
                <br />
                <Link className="btn p" to="/brands/new">
                  Create a brand
                </Link>
              </div>
            </div>

            <div className="stats">
              <div className="stat">
                <small>▤ Platforms</small>
                <strong>3 platforms</strong>
                <p>LinkedIn, Instagram, X — each checked against its character and hashtag rules.</p>
              </div>
              <div className="stat">
                <small>🌐 Languages</small>
                <strong>3 modes</strong>
                <p>English, Urdu, and Roman Urdu — switchable per campaign without rewriting your brand.</p>
              </div>
              <div className="stat">
                <small>◎ Scoring</small>
                <strong>5 dimensions</strong>
                <p>Transparent rubric covering phrases, format, language match, brief coverage, and voice.</p>
              </div>
            </div>
          </div>

          <div className="bento" id="languages">
            <div className="cell">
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

            <div className="cell">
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

            <div className="cell">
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

            <div className="cell">
              <h3>Urdu right-to-left support</h3>
              <p>
                Urdu-script drafts render right-to-left in Noto Nastaliq Urdu alongside English and Roman Urdu campaigns.
              </p>
              <div className="map">
                <svg viewBox="0 0 300 190" preserveAspectRatio="none" aria-hidden="true">
                  <g fill="none" stroke="#5a55b4" strokeWidth="1" strokeDasharray="3 3">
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
            <div className="t">
              <h2>Everything in one studio</h2>
              <p>
                <b>From brand setup to export-ready drafts in three focused steps.</b>
              </p>
            </div>
            {SUPPORT_ITEMS.map((item) => (
              <div key={item.title}>
                <div className="ic" aria-hidden="true">
                  {item.icon}
                </div>
                <h3>{item.title}</h3>
                <p className="s">{item.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* 6. 3-PANEL FLOW SHOWCASE */}
        <section className="wrap" style={{ paddingTop: '10px' }} id="about">
          <div className="head">
            <h2>Brief to Export in One Flow</h2>
            <div className="r">
              One structured brief produces editable drafts for every selected platform, ready to copy or export.
              <br />
              <Link className="btn p" to="/dashboard">
                Open dashboard
              </Link>
            </div>
          </div>

          <div className="testi">
            <div className="tcol a">
              <div className="face" aria-hidden="true" />
              <div className="panel-card">
                <strong>01 · Brief</strong>
                Brand: Chai Junction (fictional demo)
                <br />
                Mode: Roman Urdu · LinkedIn, Instagram, X
                <br />
                CTA: Visit any Lahore branch this weekend
              </div>
              <span>
                Input <small>(Campaign brief)</small>
              </span>
            </div>

            <div className="tcol b">
              <q>
                We built DeepDraft so teams and creators never have to trade their brand&apos;s voice for speed — whether drafting in English, Urdu script, or Roman Urdu.
              </q>
              <span>
                Why DeepDraft <small>(FYP-1 Content Studio)</small>
              </span>
            </div>

            <div className="tcol c">
              <div className="face" aria-hidden="true" />
              <div className="panel-card">
                <strong>03 · Export</strong>
                Format: TXT · Markdown · JSON
                <br />
                Checks: Character limits &amp; CTA verified
                <br />
                Rubric: 85/100 (Experimental)
              </div>
              <span>
                Output <small>(Clean export)</small>
              </span>
            </div>
          </div>
        </section>

        {/* 7. BIG CTA */}
        <section className="big">
          <div>
            <h2>
              From one brief to
              <br />
              ready-to-edit posts.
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
        <footer>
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

          <div className="fphones" aria-hidden="true">
            <div className="phone">
              <div className="scr">
                <div style={{ padding: '12px 6px', fontSize: '9px', opacity: 0.75 }}>
                  LinkedIn · X
                  <div style={{ fontSize: '14px', fontWeight: 500, color: '#fff', marginTop: '8px' }}>214/280</div>
                </div>
              </div>
            </div>
            <div className="phone">
              <div className="scr">
                <div style={{ padding: '14px 8px', fontSize: '20px', fontWeight: 500, marginTop: '26px' }}>
                  85 / 100
                  <div style={{ fontSize: '8px', opacity: 0.7, marginTop: '4px' }}>Experimental rubric</div>
                </div>
              </div>
            </div>
            <div className="phone">
              <div className="scr">
                <div style={{ padding: '14px 8px', fontSize: '14px', fontWeight: 500, marginTop: '26px' }}>
                  اردو RTL
                  <div style={{ fontSize: '8px', color: '#6b6b73', marginTop: '4px' }}>TXT · MD · JSON</div>
                </div>
              </div>
            </div>
          </div>
        </footer>
      </div>
    </div>
  )
}
