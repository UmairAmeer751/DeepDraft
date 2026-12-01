# DeepDraft Data Dictionary (FYP-1)

Database: PostgreSQL 16. Timestamps are `timestamptz` (UTC). JSON columns use JSONB.
Status: v1, written 1 Dec 2026. Tables 1-6 are created in migration 1 (S2); tables 7-9 in the dataset migration (S6).

## Constraints that apply across tables
- platform IN ('linkedin','instagram','x')
- language_mode IN ('en','ur','roman_ur')
- generation_runs.status IN ('success','partial','failed')
- generated_posts.publish_status IN ('draft','simulated')   -- never 'published' in FYP-1
- dataset_posts.status IN ('raw','clean','excluded')

## 1. brands
A brand profile. One row per brand.
| Column | Type | Null? | Meaning |
|---|---|---|---|
| id | integer PK (identity) | no | Brand id |
| name | varchar(200) | no | Brand name, e.g. "Chai Junction (fictional demo)" |
| industry | varchar(100) | no | Industry |
| audience | text | no | Target audience description |
| tone | JSONB | no, default [] | List of tone words, e.g. ["warm","playful"] |
| language_preference | varchar(20) | no, default 'en' | Preferred language: en, ur, roman_ur or mixed |
| guidelines | text | yes | Free-text style rules |
| prohibited_phrases | JSONB | no, default [] | Phrases the brand never uses |
| created_at | timestamptz | no, default now() | Creation time |
| updated_at | timestamptz | no, default now() | Last update time |

## 2. brand_examples
Example posts that show the brand's voice. Deleted when the brand is deleted (ON DELETE CASCADE).
| Column | Type | Null? | Meaning |
|---|---|---|---|
| id | integer PK | no | Example id |
| brand_id | integer FK -> brands.id | no | Owning brand |
| platform | varchar(20) | no | linkedin / instagram / x |
| text | text | no | The example post text |
| created_at | timestamptz | no, default now() | Creation time |

## 3. campaigns
A campaign brief written by the user.
| Column | Type | Null? | Meaning |
|---|---|---|---|
| id | integer PK | no | Campaign id |
| brand_id | integer FK -> brands.id | no | Brand this brief is for |
| topic | varchar(300) | no | Campaign topic |
| objective | varchar(50) | no | awareness, engagement, lead generation, sales or announcement |
| audience | text | yes | Audience for this campaign (defaults from the brand in the UI) |
| key_message | text | no | Main message to communicate |
| cta | text | yes | Call to action |
| platforms | JSONB | no | List of platforms, e.g. ["linkedin","instagram","x"] |
| language_mode | varchar(20) | no | en / ur / roman_ur |
| created_at | timestamptz | no, default now() | Creation time |

## 4. generation_runs
One row per click of Generate. Failed runs are also saved.
| Column | Type | Null? | Meaning |
|---|---|---|---|
| id | integer PK | no | Run id |
| campaign_id | integer FK -> campaigns.id | no | The brief that was used |
| language_mode | varchar(20) | no | Mode used for this run (may differ from the brief) |
| provider | varchar(50) | no | e.g. gemini, mock |
| model | varchar(100) | no | Model id used |
| prompt_version | varchar(50) | no | e.g. generate_v1 |
| status | varchar(20) | no | success / partial / failed |
| error_code | varchar(50) | yes | timeout, rate_limited, auth_failed, invalid_response, unavailable |
| error_message | text | yes | Error text for failed runs |
| latency_ms | integer | yes | Time taken in milliseconds |
| created_at | timestamptz | no, default now() | Run time |

## 5. generated_posts
One post per platform per run.
| Column | Type | Null? | Meaning |
|---|---|---|---|
| id | integer PK | no | Post id |
| run_id | integer FK -> generation_runs.id | no | Run that produced it |
| platform | varchar(20) | no | linkedin / instagram / x |
| language_mode | varchar(20) | no | Language mode of this post |
| text | text | no | Current text (edited text if edited) |
| hashtags | JSONB | no, default [] | List of hashtags |
| char_count | integer | no | Character count |
| format_checks | JSONB | no, default [] | List of {rule, passed, detail} |
| score | JSONB | yes | {total, status, dimensions[]}; status is "experimental" |
| edited | boolean | no, default false | True after a user edit |
| publish_status | varchar(20) | no, default 'draft' | draft or simulated |
| created_at | timestamptz | no, default now() | Creation time |
| updated_at | timestamptz | no, default now() | Last change time |

## 6. post_revisions
Previous versions of a post, saved on each edit.
| Column | Type | Null? | Meaning |
|---|---|---|---|
| id | integer PK | no | Revision id |
| post_id | integer FK -> generated_posts.id | no | Post that was edited |
| previous_text | text | no | Text before the edit |
| previous_hashtags | JSONB | no, default [] | Hashtags before the edit |
| edited_at | timestamptz | no, default now() | When the edit happened |

## 7. dataset_sources (migration in S6)
Where dataset records come from, with the permission basis.
| Column | Type | Null? | Meaning |
|---|---|---|---|
| id | integer PK | no | Source id |
| name | varchar(200) | no | e.g. "Manual collection - LinkedIn" |
| platform | varchar(20) | yes | linkedin / instagram / x, or null for multi-platform sources |
| access_method | varchar(50) | no | manual, brand_provided, official_api, public_dataset |
| terms_basis | text | no | Why this use is permitted (terms, permission email, licence) |
| approved_by | varchar(100) | yes | Who approved it (e.g. supervisor) |
| notes | text | yes | Extra notes |

## 8. dataset_posts (migration in S6)
Collected public brand posts. Raw files are never committed to Git.
| Column | Type | Null? | Meaning |
|---|---|---|---|
| id | integer PK | no | Record id |
| source_id | integer FK -> dataset_sources.id | no | Source |
| platform | varchar(20) | no | linkedin / instagram / x |
| post_url | text | yes | Link to the original post |
| platform_post_id | varchar(100) | yes | Platform's own post id if visible |
| account_name | varchar(200) | no | Brand account name |
| account_type | varchar(50) | yes | e.g. business, company page |
| follower_count | integer | yes | Followers at snapshot time |
| posted_at | timestamptz | yes | When the post was published |
| snapshot_at | timestamptz | no | When the counts were recorded |
| likes | integer | yes | Likes at snapshot |
| comments | integer | yes | Comments at snapshot |
| shares | integer | yes | Shares/reposts at snapshot, if visible |
| views | integer | yes | Views, if visible |
| text | text | no | Post text (NFC-normalised) |
| has_media | boolean | no, default false | Whether the post has an image/video |
| language_detected | varchar(20) | yes | en / ur / roman_ur / mixed from language_detect.py |
| content_hash | varchar(64) | no, UNIQUE | sha256(platform + normalised text); blocks duplicates |
| status | varchar(20) | no, default 'raw' | raw / clean / excluded |
| exclusion_reason | varchar(200) | yes | Why a row was excluded |
| collected_by | varchar(50) | no | Team member who collected it |
| created_at | timestamptz | no, default now() | Import time |

## 9. annotations (migration in S6)
Human labels. UNIQUE (dataset_post_id, annotator): one label set per person per post.
| Column | Type | Null? | Meaning |
|---|---|---|---|
| id | integer PK | no | Annotation id |
| dataset_post_id | integer FK -> dataset_posts.id | no | Labelled post |
| annotator | varchar(50) | no | Annotator name; "adjudicated" for the agreed label after disagreements |
| language_label | varchar(20) | no | en / ur / roman_ur / mixed |
| content_type | varchar(50) | no | Values defined in docs/LABEL_GUIDE.md (S5) |
| sentiment | varchar(20) | no | positive / neutral / negative |
| notes | text | yes | Annotator comments |
| created_at | timestamptz | no, default now() | Label time |

## Indexes (add in the migrations)
- brand_examples(brand_id), campaigns(brand_id), generation_runs(campaign_id), generated_posts(run_id), post_revisions(post_id)
- dataset_posts(status), dataset_posts(platform), annotations(dataset_post_id)
- content_hash UNIQUE on dataset_posts; UNIQUE (dataset_post_id, annotator) on annotations

## Open points (to confirm with the team)
1. brands.language_preference accepts "mixed" because Umair's form offers it, but the contract's language_mode does not. Confirm with Zebulun that his Pydantic schema allows it.
2. content_type slugs (promotional, informational, event, engagement_question, festive, hiring_corporate, other) will be fixed in LABEL_GUIDE.md (S5).