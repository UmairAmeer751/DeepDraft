# DeepDraft — Data and API Plan (FYP-1)

## Platform text limits used by format_rules.py

Checked: 4 December 2026.

| Platform | Limit used | Official source |
|---|---|---|
| X | 280 characters per post (standard account) | https://help.x.com/en/using-twitter/how-to-tweet |
| X (counting rules) | Weighted counting: most characters count 1, emojis count 2 | https://docs.x.com/resources/fundamentals/counting-characters |
| LinkedIn | 3,000 characters per post | https://www.linkedin.com/help/linkedin/answer/86780 |
| Instagram | 2,200 characters per caption (also max 30 hashtags, 20 @ tags) | https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media |

## Notes and known limitations
- X Premium allows longer posts; DeepDraft targets the standard 280-character limit.
- DeepDraft counts characters with Python len() on text plus appended hashtags. X counts
  emojis as 2 and shortens URLs, so a post near 280 may count differently on X. Reported as
  a limitation; FYP-2 can use X's twitter-text counting rules.
- Hashtag limits in DeepDraft (X 3, LinkedIn 5, Instagram 15) and the LinkedIn target length
  (300–1,300) are DeepDraft style rules, not platform rules.