# Frontend regression checklist (U12)

Tester: Umair · Mode: mock (VITE_USE_MOCK=true) unless stated · Build/tag: ____
Date run: ____ · Browsers: Chrome, Edge · Resolutions: 1366x768, 1920x1080

Record Pass or Fail in each column. Add a screenshot filename for any failure.

| # | Check | Expected | Chrome 1366 | Chrome 1920 | Edge 1366 | Edge 1920 | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | Create a brand with every field | Saved; visible after refresh | | | | | |
| F2 | Edit that brand | Changes saved | | | | | |
| F3 | Submit brand form with name empty | Inline error, nothing sent | | | | | |
| F4 | Create a brief | Opens the campaign page | | | | | |
| F5 | Click Generate | Spinner shown, button disabled, three cards appear | | | | | |
| F6 | Open campaign 3 and select the failed run in the run switcher (mock mode). With the real backend, set MOCK_FAIL=rate_limited and click Generate | Error card with the rate-limit message and a Retry button | | | | | |
| F7 | Urdu-mode campaign | Cards right-to-left in Nastaliq font | | | | | |
| F8 | Type past 280 characters on an X card | Counter red, check fails after save | | | | | |
| F9 | Edit and save a post | Text and score update; persist after refresh | | | | | |
| F10 | Open the score breakdown | All dimensions plus the experimental label | | | | | |
| F11 | Regenerate in Roman Urdu | New run shown; old run in run switcher | | | | | |
| F12 | History: filter and reopen | Correct campaign opens | | | | | |
| F13 | Download TXT, MD, JSON | Files open; Urdu intact; edited text included | | | | | |
| F14 | Simulate publish (only if U10 is built) | SIMULATED badge; never "Published" | | | | | |
| F15 | Stop the backend and reload (real mode) | Friendly "cannot reach server" message | | | | | |

Notes: F13 needs the export route (U9 part B). F15 needs VITE_USE_MOCK=false.
Failures found and how they were fixed: