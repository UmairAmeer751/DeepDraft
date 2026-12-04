# DeepDraft Dataset Plan (FYP-1 pilot)

Status: DRAFT v1, 3 December 2026. Author: Sohaib Liaqat. Method and virality rule are pending supervisor approval (Ms. Humera Faisal). Decisions will be logged in DECISIONS_LOG.md.

## 1. Purpose
The proposal (objective 1) targets a labelled dataset of at least 5,000 posts from Pakistani brands on LinkedIn, Instagram and X, with virality labels and inter-annotator agreement (Cohen's Kappa) of at least 0.75. FYP-1 builds the pipeline and a **pilot** dataset toward that target. The 5,000-post target and the Kappa target remain the FYP-2 goals. Nothing in this document replaces them.

FYP-1 outputs: this plan, a label guide, a collection and cleaning pipeline, an annotation page, a pilot dataset (real count reported as collected), class balance, and a preliminary Kappa on a double-labelled subset.

## 2. Population
- Public posts by Pakistani business or brand accounts on LinkedIn, Instagram and X.
- Business and brand accounts only. No private individuals' accounts.
- Posts published between [1 January 2025] and 26 November 2026, and **at least 7 days old at the time the counts are recorded**, so engagement has settled.
- Target mix: about 12 to 15 accounts across industries (food, fashion, education, telecom, retail, banking, startups), across all three platforms, with English, Roman Urdu and Urdu-script content.
- Each account contributes 15 to 25 posts, newest eligible first, so that per-account statistics can be computed.

## 3. Sources and permission basis
| Option | Description | FYP-1 status |
|---|---|---|
| A. Manual collection | A team member views a public page in an ordinary browser and records the URL, text and visible counts in a team-only sheet. No bots, no scraping tools, no login bypass, no automation. | Primary method. [Supervisor approval pending] |
| B. Brand-provided data | A business gives written permission to use its own exported post data. | Preferred where available. Keep the permission email. [None yet] |
| C. Official APIs | Only where access is actually approved. | Not used in FYP-1. See the social-API feasibility note. |
| D. Public datasets | Only with a licence that allows academic use. Licence recorded. | Supplementary only. [None yet] |

Every source is recorded in the `dataset_sources` table (access method, terms basis, approver). Platform terms of service are checked by the team before collection, and the method is changed if the supervisor or the terms disallow it. If a platform shows a metric only after login or hides it, the field is left blank and never guessed.

## 4. Fields
Fields follow the `dataset_posts` table in docs/DATA_DICTIONARY.md: platform, post_url, account_name, account_type, follower_count, posted_at, snapshot_at, likes, comments, shares, views (nullable), text, has_media, language_detected, content_hash, status, exclusion_reason, collected_by, plus provenance (source, collection date).
- Counts are snapshots. `snapshot_at` is the date and time they were read.
- follower_count is the account's count at the same snapshot.
- Metric mapping: LinkedIn reactions count as likes. X replies count as comments, and reposts as shares.
- Comment text, commenter identities and any other individuals' data are **not** collected.

## 5. Collection procedure
1. The collector opens the public page in a normal browser and records the account row once (name, URL, followers, snapshot time).
2. For each eligible post: copy the URL, copy the text exactly (Urdu script is pasted, never retyped), read visible counts, record dates, set has_media.
3. Hidden or unavailable values are left empty. Missing values are never replaced with 0 or an estimate.
4. Entries go into a team-only Google Sheet (access limited to the three members). Each evening the sheet is exported to CSV, saved under data/raw/ (gitignored) and the team drive, and imported by the pipeline.
5. Raw data is never committed to Git. Only scripts and aggregate statistics are committed.

## 6. Cleaning rules (clean.py)
1. Trim whitespace and normalise text to Unicode NFC (important for Urdu).
2. De-duplicate by content hash (sha256 of platform plus normalised text) and by post URL.
3. Mark as **excluded** with a reason: missing follower_count, missing both likes and comments, post younger than 7 days at snapshot, text empty, text that contains a private individual's personal details (for example a phone number of a private person), or a non-business account.
4. Detect language with the project's language detector and store it as language_detected. Human labels remain the reference.
5. Mark the remaining rows **clean**.
Every exclusion keeps its reason so the counts can be audited.

## 7. Virality label (defined before any labelling)
**Engagement.** engagement = likes + comments + shares. On a platform where shares are not visible for every post (for example Instagram), engagement = likes + comments for **all** posts of that platform, so the definition is consistent within a platform. Saves are not used. Views are not used in the label.

**Engagement rate.** engagement rate = engagement / follower_count at the snapshot.

**Recommended rule.** Within each account, a post is `viral` if its engagement rate is at least **2 times the median engagement rate of that account's eligible posts**, otherwise `non_viral`. An account needs at least **10 eligible posts**, otherwise its posts get no virality label and are reported as unlabelled.

**Alternative** (under discussion with the supervisor): top 20 percent by engagement rate within each platform.

**Why account-relative.** Normalising by follower count and by the account's own median stops very large brands from dominating the label.

**Limitations to report.** The label is a rule-based proxy for performance, not a measure of reach. Follower counts are snapshots, not the value at posting time. Hidden metrics reduce comparability across platforms. Under a median-relative rule the viral share is determined partly by the rule itself, so the class balance is reported and not assumed. [Final rule: ______, approved by ______ on ______.]

## 8. Human labels and agreement
Annotators label each clean post through the annotation page, following docs/LABEL_GUIDE.md:
- language_label: en, ur, roman_ur, mixed
- content_type: promotional, informational, event, engagement_question, festive, hiring_corporate, other
- sentiment of the post itself: positive, neutral, negative

Cohen's Kappa is computed **on these human labels**. The virality label is computed from engagement by a fixed rule, so agreement on it is not meaningful. [This interpretation is to be confirmed by the supervisor.]

FYP-1 pilot: 100 to 150 posts chosen at random (seed recorded) are labelled independently by two annotators. Kappa is reported **per label type, as preliminary**. Disagreements are discussed and an agreed label is stored as annotator "adjudicated". If Kappa is low, the label guide is revised and that is reported as a finding.

## 9. Split rule for later training
Train and test sets are split **by account, never by post**, so the same brand never appears on both sides. Duplicates and near-duplicates are removed before splitting. The method is documented with the random seed.

## 10. Privacy, ethics and copyright
- Public business accounts only. No private individuals' posts, comments or personal data.
- Posts are third-party content used only for academic research inside this project. Raw posts are kept in a team-only location, not published, and not redistributed.
- The report contains aggregate statistics and, if the supervisor agrees, a few short illustrative examples.
- No credentials, tokens or private account data in the repository, logs or screenshots.
- If an account owner objects, their records are deleted.

## 11. Integrity statement
- No synthetic, generated or duplicated posts are counted as collected data.
- The two fictional demo brands and their example posts (seed data) are team-written demo content and are **never** part of the dataset.
- Test fixtures used in automated tests are labelled as fixtures and are never imported into the development dataset.
- If the final count is below the target, the report states the real number.

## 12. Pilot targets and honest expectations
| Item | FYP-1 pilot | Final (FYP-2) |
|---|---|---|
| Real posts collected | Real count as collected. Working target 200 to 350 [adjust] | At least 5,000 |
| Accounts | About 12 to 15 | To be extended |
| Human-labelled posts | Double-labelled subset of 100 to 150 | Full dataset |
| Cohen's Kappa | Preliminary, per label type | At least 0.75 |
| Virality class balance | Reported as measured | Reported as measured |
| Virality predictor | Not trained in FYP-1 | FYP-2 |
The original FYP-1 plan aimed at 1,000 posts. Manual collection at about 1 to 2 minutes per post, with collection starting on 3 December, makes that unrealistic before the 14 December deadline. The report states the real count and the plan to reach 5,000.

## 13. Risks and fallbacks
| Risk | Fallback |
|---|---|
| Supervisor does not approve manual collection | Stop collection. Use brand-provided data (option B) and report a smaller pilot |
| Metrics hidden on a platform | Leave blank, exclude in cleaning, document in the feasibility summary |
| Too few posts per account for the virality rule | Report unlabelled accounts, or switch to the supervisor-approved alternative rule |
| Low Kappa | Revise the label guide, re-label a sample, report the result honestly |
| Collection speed lower than planned | Report the real count |

## 14. Open decisions (log answers in DECISIONS_LOG.md)
1. Supervisor approval of manual collection: [pending]
2. Final virality rule (median-relative 2x versus top 20 percent): [pending]
3. Kappa measured on human labels, not on the virality label: [pending]
4. Whether short illustrative post examples may appear in the report: [pending]