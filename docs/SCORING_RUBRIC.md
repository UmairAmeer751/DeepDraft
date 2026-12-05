# DeepDraft — Brand Consistency Score v0 (FYP-1)

**Status:** experimental. Not validated. Every score returned by the API carries `"status": "experimental"`.
**Owner:** Zebulun. **Code:** `backend/app/services/scoring.py`. **Version:** v0, 5 Dec 2026.

## Purpose
Give each generated post a transparent 0–100 score with a one-line explanation per dimension, so a user can see *why* a post scored as it did. It measures rule compliance and wording overlap with the brand's example posts. It does **not** measure true brand voice, persuasiveness or quality.

## Dimensions

| Dimension | Max | How it is computed |
|---|---|---|
| `prohibited_phrases` | 20 | 20 if no prohibited phrase appears (case-insensitive, whole phrase, text + hashtags); 0 if any appears. The explanation lists the phrases found. |
| `platform_format` | 20 | 20 × (hard checks passed ÷ hard checks run). Hard checks: `not_empty`, `max_chars`, `hashtag_count`, `no_prohibited_phrase`. |
| `language_mode_match` | 15 | 15 if the detected language equals the requested mode; 7.5 if Roman Urdu was requested and the post was detected as `mixed`; otherwise 0. |
| `brief_coverage` | 15 | 7.5 if the CTA check passed + 7.5 if at least half of the key-message content words (3+ letters, not stopwords) appear in the post text. |
| `style_similarity` | 30 | TF-IDF on character 3–5-grams (word-boundary aware). Cosine similarity between the post text and each brand example; take the highest. Score = 30 × min(similarity ÷ 0.5, 1). 0 if the brand has no examples. |

**Note:** a prohibited phrase is penalised twice — it zeroes `prohibited_phrases` (−20) and fails one of the four hard format checks, so `platform_format` drops from 20 to 15 (−5). Total effect: −25. This is intentional: it is the most serious brand rule.

**Total** = sum of the five dimensions, rounded to one decimal, 0–100. The same input always gives the same score.

## Why these choices
- **Character n-grams** work for English, Urdu script and Roman Urdu without a tokenizer or a language model.
- **The 0.5 similarity cap** means a post does not need to copy an example to get full marks; a similarity of 0.5 or more already counts as "close in wording".
- **Weights** are the team's initial judgement, not learned from data.

## Known limitations (report these)
1. Style similarity measures **wording overlap**, not brand voice. A post can score high by reusing example phrases.
2. Key-message coverage compares English brief words with the post. **Urdu-script posts usually lose these 7.5 points** even when the message is covered, because the words are translated. Scores are therefore not comparable across language modes.
3. The CTA check uses the same word-overlap rule, with the same Urdu-script weakness.
4. Language detection uses script ratios and a small Roman Urdu word list; heavy code-mixing can be labelled `mixed`.
5. Weights and the 0.5 cap are not tuned.

## Validation plan (FYP-2)
Compare v0 scores with human brand-consistency ratings on at least 200 labelled posts. The proposal target (≥ 85% accuracy) is **not claimed in FYP-1**. FYP-1 reports only per-dimension statistics from the pilot evaluation (Z12).
