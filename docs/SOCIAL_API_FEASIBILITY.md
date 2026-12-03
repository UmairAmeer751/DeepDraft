# Social API feasibility (U11)

Research only. No API key was created and nothing was purchased.
Date checked: 30 Nov 2026. Items marked "verify" were not confirmed on an official page.

| Item | Buffer | LinkedIn | X | Instagram (Graph API) |
| --- | --- | --- | --- | --- |
| Account or app required | Buffer account; org owner creates an API key; channels connected in Buffer. Free Plan observed in the app (0/3 channels) | Developer app linked to a verified LinkedIn Page; Community Management API product | X developer account with prepaid credits | Meta developer app; Instagram professional (business or creator) account |
| Access tier or approval | No separate approval found. Keys per plan: Free 1, Essentials 3, Team 5 | Development tier by default (500 calls/app/24h, 100/member/24h, max 12 months). Standard tier needs approval and a screen recording | Pay-per-use credits; no approval found. Free tier ended for new developers (Feb 2026) | Standard Access is enough for own or managed accounts. Advanced Access needs App Review and Business Verification. Page Publishing Authorization may be required |
| Current price | Free $0; Essentials $60/yr; Team $120/yr (plus tax). Paid plans appear per channel (verify) | No fee found in the pages read (verify) | $0.015 per post; $0.20 per post containing a URL; $0.005 per post read (third-party summaries of X's pricing page, verify on docs.x.com) | No fee found in the pages read (verify) |
| Create posts | Yes (createPost) | Yes (Posts API, POST /rest/posts) | Yes (POST /2/tweets) | Yes (create container, then media_publish) |
| Schedule posts | Yes (dueAt). Free plan: 10 scheduled posts per channel | Not provided by the API; DeepDraft's own scheduler is needed | Not found in the pages read; own scheduler likely needed (verify) | The API publishes on request; own scheduler needed. App should enforce the publishing limit |
| Media | Images from public URLs only (no upload endpoint). Ordered assets list gives carousel order | Images, multi-image (2 to 20), documents. Organic carousel not supported | Media supported (limits: verify) | JPEG only, 8 MB. Carousel up to 10 items, cropped to the first image (default 1:1). Containers expire after 24 h |
| Analytics | Not reliable; post metrics are experimental, personal use | Organization analytics via Community Management API (verify scope) | Reads are billed per item | Insights available (verify permissions) |
| Limits | Plan dependent | Dev tier limits above | 10,000 posts/24h per app, 100/15 min per user (third-party, verify) | 50 published posts per 24 h per account; carousel counts as one |
| Blocker for DeepDraft today | Needs a paid plan for the 200-post reliability test; public image host (S3) | Verified Page and approval time; no organic carousel; PNG carousel becomes multi-image | Cost per post; avoid links in posts | PNG exports must become JPEG; public image URLs; PPA and app setup |

## Sources
- Buffer: developers.buffer.com (Posts & Scheduling, Hosting Media, Create Image Post, assets migration guide), Buffer billing page.
- LinkedIn: learn.microsoft.com/linkedin (Community Management API migration guide, app review, Posts API, MultiImage API).
- X: third-party pricing summaries of docs.x.com; one cites X's pricing page read on 29 Oct 2026.
- Instagram: developers.facebook.com/documentation/instagram-platform (Content Publishing, overview).

## Recommendation for FYP-2
1. Use Buffer as the first publishing adapter (one integration covers all three platforms), with the Publisher interface unchanged.
2. Keep native adapters as a second step: Instagram with Standard Access on our own test accounts, LinkedIn Development tier, X pay-per-use.
3. Apply now for LinkedIn Development tier (page verification takes time) and create a Meta developer app with test accounts.
4. Host exported images on S3 with public URLs, and add a PNG-to-JPEG step for Instagram.
5. Do not buy any plan or credits without team and supervisor agreement. Rough cost for a 200-post test on X: about $3 without links (200 x $0.015).
6. Analytics for the dashboard should come from native platform APIs, not Buffer.