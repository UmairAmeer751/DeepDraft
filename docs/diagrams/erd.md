# DeepDraft ERD (FYP-1)

```mermaid
erDiagram
    brands ||--o{ brand_examples : "has examples"
    brands ||--o{ campaigns : "has briefs"
    campaigns ||--o{ generation_runs : "has runs"
    generation_runs ||--o{ generated_posts : "has posts"
    generated_posts ||--o{ post_revisions : "has revisions"
    dataset_sources ||--o{ dataset_posts : "provides"
    dataset_posts ||--o{ annotations : "labelled by"

    brands {
        int id PK
        string name
        string industry
        string audience
        jsonb tone
        string language_preference
        text guidelines
        jsonb prohibited_phrases
        timestamptz created_at
        timestamptz updated_at
    }
    brand_examples {
        int id PK
        int brand_id FK
        string platform
        text text
        timestamptz created_at
    }
    campaigns {
        int id PK
        int brand_id FK
        string topic
        string objective
        string audience
        text key_message
        text cta
        jsonb platforms
        string language_mode
        timestamptz created_at
    }
    generation_runs {
        int id PK
        int campaign_id FK
        string language_mode
        string provider
        string model
        string prompt_version
        string status
        string error_code
        text error_message
        int latency_ms
        timestamptz created_at
    }
    generated_posts {
        int id PK
        int run_id FK
        string platform
        string language_mode
        text text
        jsonb hashtags
        int char_count
        jsonb format_checks
        jsonb score
        boolean edited
        string publish_status
        timestamptz created_at
        timestamptz updated_at
    }
    post_revisions {
        int id PK
        int post_id FK
        text previous_text
        jsonb previous_hashtags
        timestamptz edited_at
    }
    dataset_sources {
        int id PK
        string name
        string platform
        string access_method
        text terms_basis
        string approved_by
        text notes
    }
    dataset_posts {
        int id PK
        int source_id FK
        string platform
        text post_url
        string platform_post_id
        string account_name
        string account_type
        int follower_count
        timestamptz posted_at
        timestamptz snapshot_at
        int likes
        int comments
        int shares
        int views
        text text
        boolean has_media
        string language_detected
        string content_hash UK
        string status
        string exclusion_reason
        string collected_by
        timestamptz created_at
    }
    annotations {
        int id PK
        int dataset_post_id FK
        string annotator
        string language_label
        string content_type
        string sentiment
        text notes
        timestamptz created_at
    }
```