// Platform character limits — keep in sync with backend/app/services/format_rules.py
export const PLATFORM_LIMITS = {
  x: 280,
  linkedin: 3000,
  instagram: 2200,
}

export const PLATFORM_LABELS = {
  x: 'X (Twitter)',
  linkedin: 'LinkedIn',
  instagram: 'Instagram',
}

export const PLATFORM_COLORS = {
  x: 'bg-surface-muted text-ink border-border-strong',
  linkedin: 'bg-accent-tint text-accent border-accent-border',
  instagram: 'bg-rose-50 text-rose-800 border-rose-200',
}

export const PLATFORM_BADGE = {
  x: 'bg-ink text-white',
  linkedin: 'bg-accent text-white',
  instagram: 'bg-rose-700 text-white',
}

export const TONE_OPTIONS = [
  'professional', 'friendly', 'playful', 'formal', 'bold', 'warm', 'informative',
]

export const LANGUAGE_MODES = [
  { value: 'en', label: 'English' },
  { value: 'ur', label: 'اردو  Urdu' },
  { value: 'roman_ur', label: 'Roman Urdu' },
]

export const OBJECTIVES = [
  { value: 'awareness', label: 'Awareness' },
  { value: 'engagement', label: 'Engagement' },
  { value: 'lead_generation', label: 'Lead Generation' },
  { value: 'sales', label: 'Sales' },
  { value: 'announcement', label: 'Announcement' },
]

export const INDUSTRIES = [
  'Food & Beverage',
  'Technology',
  'Fashion & Apparel',
  'Health & Wellness',
  'Education',
  'Finance',
  'Real Estate',
  'Retail',
  'Media & Entertainment',
  'Travel & Tourism',
  'Non-profit',
  'Other',
]
