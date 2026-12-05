# DeepDraft Label Guide (FYP-1 pilot)

Version 1.0, 3 December 2026. Author: Sohaib Liaqat.
Used by annotators on the annotation page. Labels are chosen from the fixed lists below.
All examples in this guide are **invented for illustration**. They are not collected data.

## General rules
1. Label **one post at a time**, using only the post text, plus the platform and media flag shown on the page.
2. Do **not** discuss labels with the other annotator before both have finished the shared subset. Discuss disagreements afterwards.
3. Ignore emojis, hashtags, URLs and @mentions when deciding the language.
4. If unsure between two labels, pick the one that best matches the **main purpose of the post** (content type) or the **main language of the sentences** (language). Write the doubt in the notes field.
5. Never edit the post text. If a post looks unsuitable (private person, personal details, not a business account), tick "exclude" in notes and tell the data lead.
6. Do not look up how many likes or shares the post got. Labels describe the **text**, not its success.

## 1. language_label
Choose the language of the post text.

| Label | Definition | Example (invented) |
|---|---|---|
| `en` | Written in English. Urdu words appear only as names or one-off terms. | "Our winter menu launches on 1 December. Visit any branch this weekend." |
| `ur` | Written mainly in **Urdu script**. Latin letters appear only for brand names, hashtags or URLs. | "سردیوں کے نئے مشروبات یکم دسمبر سے دستیاب ہیں۔ اس ہفتے کسی بھی برانچ پر تشریف لائیں۔" |
| `roman_ur` | Urdu written in **Latin letters** (Roman Urdu), with or without English words mixed in (code-mixing). | "Winter ke naye drinks 1 December se aa rahe hain. Is weekend kisi bhi branch par aayein!" |
| `mixed` | Contains **substantial** Urdu-script text **and** substantial English or Roman Urdu text, for example one sentence in Urdu script and another in English. | "نئی کلیکشن آ گئی ہے! Shop now at the link in our bio." |

Edge cases:
- Roman Urdu plus English only: `roman_ur`.
- A single English hashtag or brand name inside an Urdu-script post: `ur`.
- A post of only emojis, links or numbers: label it `en` and write "no text" in notes, or exclude it.
- If you cannot tell whether a short post is English or Roman Urdu (for example "Thank you Lahore"): choose `en`.

## 2. content_type
Choose the **main purpose** of the post. Use this order of priority when a post could fit several classes: `hiring_corporate` > `event` > `festive` > `promotional` > `engagement_question` > `informational` > `other`. (Pick the first class in this list that clearly applies.)

| Label | Definition | Example 1 (invented) | Example 2 (invented) |
|---|---|---|---|
| `promotional` | Sells or promotes a product, service, discount or offer, usually with a call to buy, order or visit. | "Winter sale: 20% off all hoodies this weekend only. Shop now at the link in bio." | "Naye winter drinks ab har branch par dastiyab hain. Aaj hi try karein!" |
| `informational` | Shares facts, tips, product updates or explanations, with no direct sales push. | "Our app update adds offline mode and faster search. Update to version 3.2." | "Bijli bachane ke 5 asaan tareeqe: AC ka temperature 26 par rakhein, aur zaroorat na ho to lights band karein." |
| `event` | Announces or reminds about a dated event, webinar, launch event or live session. | "Join our free webinar on digital marketing, Saturday 12 December, 4 PM. Register at the link." | "Is Sunday humara live music night hai Lahore branch par. Saat baje aa jayen." |
| `engagement_question` | Mainly asks the audience a question or invites replies, polls or opinions. | "What is your go-to winter drink? Tell us in the comments." | "Aap ki favourite chai kaunsi hai: kadak ya doodh patti? Comments mein batayen." |
| `festive` | Greetings or content about a festival, national day or season, with no sales offer. (If it includes a discount, use `promotional`.) | "Wishing everyone a joyful Independence Day from all of us." | "Eid Mubarak! Aap sab ko dili mubarakbad." |
| `hiring_corporate` | Job openings, company news, milestones, awards, partnerships or announcements about the organisation itself. | "We are hiring a Data Analyst in Lahore. Applications close on 20 January." | "Hamari team ne is saal 10 branches ka sang-e-meel hasil kar liya. Shukriya aap sab ka." |
| `other` | Fits none of the above. Use rarely. | "Throwback Thursday: our founder at the first stall, 2015." | "Monday mood 😅" |

Edge cases:
- Hiring post that also mentions a deadline: `hiring_corporate` (not `event`).
- Eid greeting plus a sale: `promotional`.
- A question that is clearly a sales hook ("Ready for the best phone deal?"): `promotional`.
- A question that only invites opinions: `engagement_question`.
- If you used `other`, write a short reason in notes. Many `other` labels are a sign the guide needs a new class.

## 3. sentiment
Choose the **sentiment of the post text itself**, not the audience's reaction and not how the brand is doing.

| Label | Definition | Example (invented) |
|---|---|---|
| `positive` | Enthusiastic, celebratory, grateful, or promising a good outcome. | "So proud of our team for reaching 10 branches. Thank you, Lahore!" |
| `neutral` | Factual or plain. No clear emotion. | "Store timings: 10 AM to 10 PM, Monday to Saturday." |
| `negative` | Apology, complaint, warning, bad news or criticism. | "We apologise for today's delivery delays. We are working to fix this." |

Edge cases:
- Promotional posts are usually `positive` or `neutral`. Pick `positive` only if the tone is clearly enthusiastic.
- Sarcasm: label what the writer means, and note it.
- Mixed feelings: choose the dominant tone.

## 4. Annotation procedure
1. Open the annotation page and pick your annotator name.
2. For each post, read the text, then set the three labels. Add a note if you had doubts.
3. Save and go to the next one. Do not go back and change labels after seeing the other annotator's answers.
4. Pilot subset: 100 to 150 posts chosen at random (seed recorded) are labelled by two annotators independently.

## 5. Agreement and revisions
- Cohen's Kappa is computed **per label type** (language, content type, sentiment), as preliminary pilot results.
- Disagreements are discussed afterwards and the agreed label is stored as annotator "adjudicated".
- If Kappa is low for a label type, we review its definition, list the confusing cases here, and re-label a sample. This is reported as a finding.
- Rule changes are recorded below and the version number is increased.

| Version | Date | Change |
|---|---|---|
| 1.0 | 3 Dec 2026 | First version with invented examples |