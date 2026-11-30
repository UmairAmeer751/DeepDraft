# DeepDraft design brief

Goal: a calm, precise, professional B2B interface (spirit of Linear, Stripe, Vercel).
Restyle only. Do not change layouts, behaviour, routes, API calls or text content.

## Never change (product rules)
- The amber "Experimental - not validated" badge on scores: always visible, never animated away.
- "SIMULATED" wording for simulated posts. The word "Published" must not appear anywhere.
- Urdu posts: dir="rtl", lang="ur", Noto Nastaliq Urdu font, line height 2. Roman Urdu stays LTR.
- Live character counter turns red past the platform limit.
- Mock-mode label on the dashboard and top bar.
- Green and red check badges must keep strong contrast.

## Avoid (looks AI-generated)
No purple or violet. No gradients, glow, glassmorphism or neon borders. No emoji (use Lucide
line icons, 1.5px). No colour-tinted stat cards. No decorative illustrations. Cards use a 1px
border, not shadows. Shadows only on menus, popovers and toasts.

## Colour tokens (light theme)
page #F6F5F1, surface #FFFFFF, subtle #FBFAF8, border #E6E3DB, border-strong #CFCBBF
text #191917, text-secondary #5C5B54, text-muted #8B8A82
accent #0E6B63, accent-hover #0B5650, accent-pressed #094640, accent-soft #E2F0EE
success #1E7A4C on #E3F2E9; warning/experimental #9A6700 on #FBF0D9;
danger #B42318 on #FCEBE9; neutral #5C5B54 on #EEEDE8

## Type
Inter for UI. Page title 26/32 semibold, section 16/24 semibold, body 14/22, small 12/16
medium, overline 11/16 uppercase +0.06em. Monospace (Geist Mono or ui-monospace) and tabular
figures for counters, scores and IDs.

## Shape and spacing
4px grid (4, 8, 12, 16, 24, 32, 48). Radius 10px cards and inputs, 8px buttons, 999px chips.
Content max width 1080px. Sidebar 240px with a 3px teal bar on the active item.
Focus ring: 2px teal with 2px offset on every interactive element.

## Motion
Durations: 80ms colour/opacity, 140ms hover and toggles, 220ms panels and menus, 360ms page
entrance. Nothing over 400ms except loaders. Enter easing cubic-bezier(0.16,1,0.3,1); exit
cubic-bezier(0.4,0,1,1). Rise 8px on entrance, stagger 40ms (max six children). No bounce,
parallax or looping decoration. Only the spinner and skeleton shimmer may loop.
Respect prefers-reduced-motion: no movement, opacity only.