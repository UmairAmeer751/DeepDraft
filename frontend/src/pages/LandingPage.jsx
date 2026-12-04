import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import SplashCursor from '../components/SplashCursor'
import RotatingText from '../components/RotatingText'
import Button from '../components/Button'
import { useReveal } from '../hooks/useReveal'

const ENABLE_SPLASH_CURSOR = true

const ROTATING_PHRASES = [
  'your brand',
  'your voice',
  'your audience',
  'English',
  'Urdu',
  'Roman Urdu',
]

const SAMPLE_DRAFTS = [
  {
    platform: 'LinkedIn',
    badgeClass: 'bg-accent text-white',
    limit: '3,000 chars',
    text: 'Winter mornings in Lahore hit differently with a warm cup in hand. Starting 1 December, Chai Junction introduces our seasonal menu crafted for campus study sessions and late-evening catchups.',
    hashtags: ['#ChaiJunction', '#Lahore', '#WinterMenu'],
    checks: '198/3,000 · CTA ok',
  },
  {
    platform: 'Instagram',
    badgeClass: 'bg-rose-700 text-white',
    limit: '2,200 chars',
    text: 'Thandi hawa aur garam chai — winter menu is officially here from 1 Dec! Grab your friends and drop by any Lahore branch this weekend.',
    hashtags: ['#ChaiJunction', '#LahoreEats', '#WinterVibes'],
    checks: '156/2,200 · CTA ok',
  },
  {
    platform: 'X (Twitter)',
    badgeClass: 'bg-ink text-white',
    limit: '280 chars',
    text: 'Winter drinks land at Chai Junction on 1 Dec. Swing by any Lahore branch with your crew this weekend.',
    hashtags: ['#ChaiJunction', '#Lahore'],
    checks: '125/280 · CTA ok',
  },
]

const SCORE_DIMENSIONS = [
  { name: 'Prohibited phrases', score: 20, max: 20, note: 'None of your blocked phrases appeared' },
  { name: 'Platform format', score: 20, max: 20, note: 'Within character and hashtag limits' },
  { name: 'Language mode match', score: 15, max: 15, note: 'Matches requested English, Urdu, or Roman Urdu' },
  { name: 'Brief coverage', score: 12, max: 15, note: 'Key message and CTA included' },
  { name: 'Style similarity', score: 18, max: 30, note: 'Overlap with your saved brand examples' },
]

const HOW_IT_WORKS = [
  {
    step: 'Step 1',
    title: 'Define your brand profile',
    desc: 'Capture your industry, target audience, tone tags, writing guidelines, prohibited phrases, and real example posts.',
  },
  {
    step: 'Step 2',
    title: 'Write one campaign brief',
    desc: 'Set the topic, objective, key message, call to action, target platforms, and language mode — English, Urdu, or Roman Urdu.',
  },
  {
    step: 'Step 3',
    title: 'Review, edit, and export',
    desc: 'Inspect format checks and the experimental score breakdown, refine with live character counters, and export to TXT, Markdown, or JSON.',
  },
]

export default function LandingPage() {
  const pageRef = useReveal()
  const [cursorEnabled, setCursorEnabled] = useState(false)
  const [prefersReduced, setPrefersReduced] = useState(false)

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

  return (
    <div ref={pageRef} className="min-h-screen app-bg text-ink relative">
      {cursorEnabled && (
        <SplashCursor
          colors={['#0066cc', '#4f8cff', '#6366f1']}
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
          zIndex={0}
        />
      )}

      {/* 1. Minimal sticky translucent navbar */}
      <header className="sticky top-0 z-40 bg-canvas/80 backdrop-blur-md border-b border-border/80">
        <div className="max-w-6xl mx-auto px-5 sm:px-8 h-14 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-2.5 shrink-0">
            <div className="w-7 h-7 rounded-lg bg-ink text-white flex items-center justify-center">
              <span className="font-semibold text-[11px] tracking-tight">DD</span>
            </div>
            <span className="font-semibold text-ink text-sm tracking-tight">DeepDraft</span>
          </Link>

          <nav aria-label="Landing sections" className="hidden md:flex items-center gap-7 text-xs font-medium text-ink-secondary">
            <a href="#platforms" className="hover:text-ink transition-colors">Platforms</a>
            <a href="#languages" className="hover:text-ink transition-colors">Languages</a>
            <a href="#scoring" className="hover:text-ink transition-colors">Scoring</a>
            <a href="#how-it-works" className="hover:text-ink transition-colors">How it works</a>
            <Link to="/dashboard" className="hover:text-ink transition-colors">Dashboard</Link>
          </nav>

          <div className="flex items-center gap-3 shrink-0">
            <Button to="/brands/new" variant="primary" size="pill">
              Get started
            </Button>
          </div>
        </div>
      </header>

      <main className="relative z-10">
        {/* 2. Hero + Pure HTML/CSS/Tailwind Product Mockup */}
        <section className="pt-14 sm:pt-20 pb-20 sm:pb-28 px-5 sm:px-8">
          <div className="max-w-6xl mx-auto text-center">
            <p className="text-sm sm:text-base font-medium tracking-wide text-accent mb-4">
              DeepDraft
            </p>

            <h1 className="text-5xl sm:text-6xl lg:text-7xl xl:text-[5.25rem] font-bold tracking-[-0.035em] leading-[1.05] text-ink flex flex-wrap items-center justify-center gap-x-3.5 sm:gap-x-4 gap-y-3">
              <span className="sr-only">
                Drafts that sound like your brand, your voice, and your audience in English, Urdu, and Roman Urdu.
              </span>
              <span aria-hidden="true" className="sm:whitespace-nowrap">
                Drafts that sound like
              </span>
              <span aria-live="polite" className="inline-flex">
                <RotatingText
                  texts={ROTATING_PHRASES}
                  rotationInterval={2200}
                  effect="slide"
                  splitBy="characters"
                  staggerFrom="first"
                  staggerDuration={0.025}
                  transition={{ type: 'spring', damping: 30, stiffness: 400 }}
                  auto={!prefersReduced}
                  mainClassName="inline-flex items-center justify-center rounded-2xl px-4 md:px-6 py-1 md:py-2 overflow-hidden text-white bg-linear-to-r from-accent to-accent-indigo shadow-[var(--shadow-accent)] min-w-[13ch] max-w-full whitespace-nowrap"
                  splitLevelClassName="overflow-hidden pb-0.5 sm:pb-1"
                />
              </span>
            </h1>

            <p className="mt-6 text-base sm:text-lg text-ink-secondary max-w-2xl mx-auto leading-relaxed font-normal">
              Draft LinkedIn, Instagram, and X posts in English, Urdu, and Roman Urdu — with format checks and transparent rubric scoring.
            </p>
            <div className="mt-8 flex flex-wrap items-center justify-center gap-3.5">
              <Button to="/brands/new" variant="primary" size="lg">
                Get started
              </Button>
              <Button to="/dashboard" variant="secondary" size="lg">
                Open studio
              </Button>
            </div>
          </div>

          {/* Product Mockup */}
          <div className="max-w-5xl mx-auto mt-14 sm:mt-16">
            <div className="rounded-2xl bg-surface border border-border-strong shadow-[var(--shadow-mockup)] overflow-hidden">
              {/* Window chrome */}
              <div className="px-4 py-3 bg-surface-muted border-b border-border flex items-center justify-between">
                <div className="flex items-center gap-1.5" aria-hidden="true">
                  <span className="w-2.5 h-2.5 rounded-full bg-border-strong" />
                  <span className="w-2.5 h-2.5 rounded-full bg-border-strong" />
                  <span className="w-2.5 h-2.5 rounded-full bg-border-strong" />
                </div>
                <span className="text-xs font-medium text-ink-muted">DeepDraft · Campaign Studio</span>
                <span className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-warning-bg text-warning border border-warning-border">
                  Experimental — not validated
                </span>
              </div>

              {/* Mockup body */}
              <div className="grid md:grid-cols-12 divide-y md:divide-y-0 md:divide-x divide-border">
                {/* Brief summary pane */}
                <div className="md:col-span-5 p-6 bg-surface-muted/40 space-y-4">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold uppercase tracking-wider text-ink-muted">Campaign brief</span>
                    <span className="text-xs font-medium px-2.5 py-0.5 rounded-full bg-accent-tint text-accent border border-accent-border">
                      Roman Urdu
                    </span>
                  </div>
                  <div>
                    <p className="text-base font-semibold text-ink">Winter menu launch</p>
                    <p className="text-xs text-ink-secondary mt-1">Chai Junction (demo brand) · Awareness</p>
                  </div>
                  <div className="space-y-2 pt-2 border-t border-border text-xs text-ink-secondary">
                    <div className="flex justify-between gap-3">
                      <span className="text-ink-muted">Audience</span>
                      <span className="text-ink font-medium text-right">Lahore university students</span>
                    </div>
                    <div className="flex justify-between gap-3">
                      <span className="text-ink-muted">Key message</span>
                      <span className="text-ink font-medium text-right">New winter drinks from 1 Dec</span>
                    </div>
                    <div className="flex justify-between gap-3">
                      <span className="text-ink-muted">CTA</span>
                      <span className="text-ink font-medium text-right">Visit any branch this weekend</span>
                    </div>
                  </div>
                </div>

                {/* Generated draft preview pane */}
                <div className="md:col-span-7 p-6 bg-surface space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-rose-700 text-white">
                        Instagram
                      </span>
                      <span className="text-xs font-mono px-2 py-0.5 rounded-full bg-success-bg text-success border border-success-border">
                        156/2,200
                      </span>
                      <span className="text-xs font-mono px-2 py-0.5 rounded-full bg-success-bg text-success border border-success-border">
                        CTA found
                      </span>
                    </div>
                    <span className="text-sm font-bold text-success tabular-nums">85/100</span>
                  </div>

                  <p className="text-sm text-ink leading-relaxed">
                    Thandi hawa aur garam chai — winter menu is officially here from 1 Dec! Grab your friends and drop by any Lahore branch this weekend.
                  </p>

                  <div className="flex flex-wrap gap-1.5">
                    {['#ChaiJunction', '#LahoreEats', '#WinterVibes'].map((tag) => (
                      <span key={tag} className="text-xs font-medium px-2.5 py-0.5 rounded-full bg-accent-tint text-accent border border-accent-border">
                        {tag}
                      </span>
                    ))}
                  </div>

                  <div className="pt-3 border-t border-border flex items-center justify-between text-xs text-ink-muted">
                    <span>SIMULATED mode · No live posting in FYP-1</span>
                    <span className="font-medium text-accent">Export TXT · MD · JSON</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 3. Three-card section: One brief -> LinkedIn / Instagram / X */}
        <section id="platforms" className="py-20 sm:py-24 px-5 sm:px-8 bg-surface-muted border-y border-border">
          <div className="max-w-6xl mx-auto">
            <div className="max-w-2xl reveal">
              <h2 className="text-3xl sm:text-4xl font-semibold tracking-[-0.025em] text-ink">
                Tailored for every feed.
              </h2>
              <p className="mt-3 text-base text-ink-secondary leading-relaxed">
                Generate platform-specific drafts from a single brief, each checked against its character and hashtag rules.
              </p>
            </div>

            <div className="mt-10 grid md:grid-cols-3 gap-6">
              {SAMPLE_DRAFTS.map((draft) => (
                <article
                  key={draft.platform}
                  className="reveal rounded-[var(--radius-card)] bg-surface border border-border p-6 shadow-[var(--shadow-card)] hover:shadow-[var(--shadow-card-hover)] transition-shadow flex flex-col justify-between"
                >
                  <div>
                    <div className="flex items-center justify-between gap-2 mb-4">
                      <span className={`text-xs font-semibold px-2.5 py-0.5 rounded-full ${draft.badgeClass}`}>
                        {draft.platform}
                      </span>
                      <span className="text-xs font-mono text-ink-muted">{draft.limit}</span>
                    </div>
                    <p className="text-sm text-ink leading-relaxed">{draft.text}</p>
                  </div>

                  <div className="mt-5 pt-4 border-t border-border space-y-2.5">
                    <div className="flex flex-wrap gap-1.5">
                      {draft.hashtags.map((tag) => (
                        <span key={tag} className="text-xs font-medium px-2 py-0.5 rounded-full bg-accent-tint text-accent border border-accent-border">
                          {tag}
                        </span>
                      ))}
                    </div>
                    <p className="text-xs font-mono text-success">{draft.checks}</p>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </section>

        {/* 4. Urdu / Roman Urdu / English support with RTL Urdu sample card */}
        <section id="languages" className="py-20 sm:py-24 px-5 sm:px-8">
          <div className="max-w-6xl mx-auto grid lg:grid-cols-12 gap-10 items-center">
            <div className="lg:col-span-6 space-y-5 reveal">
              <h2 className="text-3xl sm:text-4xl font-semibold tracking-[-0.025em] text-ink">
                Built for English, Urdu, and Roman Urdu.
              </h2>
              <p className="text-base text-ink-secondary leading-relaxed">
                Switch language modes per campaign without rewriting your brand profile. Urdu-script drafts render right-to-left in Noto Nastaliq Urdu, while Roman Urdu keeps natural everyday phrasing.
              </p>
              <div className="flex flex-wrap gap-2 pt-1">
                {['English', 'اردو (Urdu Script)', 'Roman Urdu'].map((mode) => (
                  <span
                    key={mode}
                    className="text-xs font-medium px-3 py-1.5 rounded-full bg-surface-muted text-ink border border-border-strong"
                  >
                    {mode}
                  </span>
                ))}
              </div>
            </div>

            <div className="lg:col-span-6 reveal">
              <div className="rounded-[var(--radius-card)] bg-surface border border-border-strong p-6 shadow-[var(--shadow-card)]">
                <div className="flex items-center justify-between gap-2 pb-4 mb-4 border-b border-border">
                  <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-accent text-white">
                    LinkedIn · اردو
                  </span>
                  <span className="text-xs font-mono text-success">dir=&quot;rtl&quot; · lang=&quot;ur&quot;</span>
                </div>

                <p
                  dir="rtl"
                  lang="ur"
                  className="urdu-text text-right text-lg text-ink leading-[2.2]"
                >
                  لاہور کی سرد شامیں اور چائے جنکشن کا نیا ونٹر مینو۔ یکم دسمبر سے تمام برانچز پر دستیاب — اس ویک اینڈ دوستوں کے ساتھ ضرور تشریف لائیں!
                </p>

                <div className="flex flex-wrap gap-2 mt-4" dir="rtl" lang="ur">
                  {['#چائے_جنکشن', '#لاہور', '#سردیوں_کا_مینو'].map((tag) => (
                    <span
                      key={tag}
                      className="urdu-text text-xs font-medium px-2.5 py-0.5 rounded-full bg-accent-tint text-accent border border-accent-border"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 5. Transparent score breakdown */}
        <section id="scoring" className="py-20 sm:py-24 px-5 sm:px-8 bg-surface-muted border-y border-border">
          <div className="max-w-6xl mx-auto grid lg:grid-cols-12 gap-10 items-center">
            <div className="lg:col-span-6 lg:order-2 space-y-5 reveal">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-warning-bg text-warning border border-warning-border text-xs font-semibold">
                <span className="w-1.5 h-1.5 rounded-full bg-warning shrink-0" aria-hidden="true" />
                Experimental — not validated
              </div>
              <h2 className="text-3xl sm:text-4xl font-semibold tracking-[-0.025em] text-ink">
                A score you can actually inspect.
              </h2>
              <p className="text-base text-ink-secondary leading-relaxed">
                Every draft shows a breakdown across five transparent rules: prohibited phrases, platform format, language match, brief coverage, and style similarity to your saved examples. It is an experimental rubric — never a black-box claim.
              </p>
            </div>

            <div className="lg:col-span-6 lg:order-1 reveal">
              <div className="rounded-[var(--radius-card)] bg-surface border border-border-strong p-6 shadow-[var(--shadow-card)] space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-border">
                  <div className="tabular-nums">
                    <span className="text-3xl font-bold text-ink">85</span>
                    <span className="text-sm text-ink-muted"> / 100</span>
                  </div>
                  <span className="inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded-full bg-warning-bg text-warning border border-warning-border">
                    <span className="w-1.5 h-1.5 rounded-full bg-warning shrink-0" aria-hidden="true" />
                    Experimental — not validated
                  </span>
                </div>

                <div className="space-y-3">
                  {SCORE_DIMENSIONS.map((dim) => {
                    const pct = (dim.score / dim.max) * 100
                    return (
                      <div key={dim.name}>
                        <div className="flex items-center justify-between text-xs mb-1">
                          <span className="font-medium text-ink">{dim.name}</span>
                          <span className="font-mono text-ink-muted tabular-nums">{dim.score}/{dim.max}</span>
                        </div>
                        <div className="h-1.5 bg-surface-muted rounded-full overflow-hidden">
                          <div
                            className={`h-full rounded-full ${pct >= 80 ? 'bg-emerald-600' : 'bg-amber-600'}`}
                            style={{ width: `${pct}%` }}
                          />
                        </div>
                        <p className="text-xs text-ink-secondary mt-1">{dim.note}</p>
                      </div>
                    )
                  })}
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 6. Dark "How it works" 3-step section */}
        <section id="how-it-works" className="py-20 sm:py-28 px-5 sm:px-8 bg-surface-dark text-white">
          <div className="max-w-6xl mx-auto">
            <div className="max-w-2xl reveal">
              <h2 className="text-3xl sm:text-4xl font-semibold tracking-[-0.025em] text-white">
                How DeepDraft works.
              </h2>
              <p className="mt-3 text-base text-[#d2d2d7] leading-relaxed">
                Three focused steps from brand guidelines to ready-to-export drafts.
              </p>
            </div>

            <div className="mt-12 grid md:grid-cols-3 gap-6">
              {HOW_IT_WORKS.map((item) => (
                <div
                  key={item.step}
                  className="reveal rounded-[var(--radius-card)] bg-surface-dark-elevated border border-white/10 p-6 space-y-3"
                >
                  <span className="text-xs font-semibold text-accent-on-dark uppercase tracking-wider">
                    {item.step}
                  </span>
                  <h3 className="text-lg font-semibold text-white">{item.title}</h3>
                  <p className="text-sm text-[#d2d2d7] leading-relaxed">{item.desc}</p>
                </div>
              ))}
            </div>

            <div className="mt-10 rounded-[var(--radius-card)] bg-surface-dark-elevated/70 border border-white/10 p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3 reveal">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-accent-on-dark">
                  Coming soon (FYP-2)
                </p>
                <p className="text-sm text-[#d2d2d7] mt-1">
                  LoRA voice fine-tuning, visual &amp; carousel generation, and scheduled posting are planned for FYP-2. FYP-1 focuses on brand profiles, multi-platform text drafts, editing, history, and export.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* 7. Closing CTA + Simple Footer */}
        <section className="py-20 sm:py-24 px-5 sm:px-8 text-center">
          <div className="max-w-2xl mx-auto reveal">
            <h2 className="text-3xl sm:text-4xl font-semibold tracking-[-0.025em] text-ink">
              Ready to draft your next campaign?
            </h2>
            <p className="mt-3 text-base text-ink-secondary">
              Create a brand profile in under a minute and generate your first set of cross-platform drafts.
            </p>
            <div className="mt-8 flex flex-wrap items-center justify-center gap-3.5">
              <Button to="/brands/new" variant="primary" size="lg">
                Create a brand
              </Button>
              <Button to="/dashboard" variant="secondary" size="lg">
                Go to dashboard
              </Button>
            </div>
          </div>
        </section>
      </main>

      <footer className="relative z-10 border-t border-border bg-surface-muted/60 py-8 px-5 sm:px-8">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-ink-muted">
          <p>DeepDraft · FYP-1 Brand Content Studio</p>
          <div className="flex items-center gap-6">
            <Link to="/dashboard" className="hover:text-ink transition-colors">Dashboard</Link>
            <Link to="/brands" className="hover:text-ink transition-colors">Brands</Link>
            <Link to="/campaigns/new" className="hover:text-ink transition-colors">New campaign</Link>
            <Link to="/campaigns" className="hover:text-ink transition-colors">History</Link>
          </div>
        </div>
      </footer>
    </div>
  )
}
