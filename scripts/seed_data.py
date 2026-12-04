"""Fictional demo brands for DeepDraft FYP-1.
All brands and posts below are invented by the team. Not real companies, not collected data."""

SEED_BRANDS = [
    {
        "name": "Chai Junction (fictional demo)",
        "industry": "Food & beverage",
        "audience": "Students and young professionals in Lahore",
        "tone": ["warm", "playful"],
        "language_preference": "roman_ur",
        "guidelines": "Short sentences. Mention Lahore. Max 2 emojis.",
        "prohibited_phrases": ["cheapest", "guaranteed"],
        "example_posts": [
            {"platform": "instagram", "text": "Barish aur chai = perfect shaam ☔ Lahore ki sardak par bhaap uthti chai, aur aap ka favourite corner. Aaj shaam aa jayen?"},
            {"platform": "instagram", "text": "Assignment due hai? Chai ready hai. Hum sab ke liye jagah bana lete hain, bas aap aa jayen. #ChaiJunction #Lahore"},
            {"platform": "x", "text": "Subah ki pehli chai, Lahore ki pehli muskurahat ☕ Aaj ka din shuru karein?"},
            {"platform": "instagram", "text": "Doston ke saath ek aur round? Hamari kadak chai aur garam samosay aap ka intezar kar rahe hain. Lahore ke dil mein, aap ke qareeb."},
            {"platform": "linkedin", "text": "Shukriya Lahore, aap ke pyar ka. Hum naye branches ki taiyari kar rahe hain aur hamein barista aur shift lead chahiye. Dilchaspi ho to apply karein, hum aap ka intezar kar rahe hain."},
        ],
    },
    {
        "name": "Meridian Learning (fictional demo)",
        "industry": "Education technology",
        "audience": "Working professionals and graduates in Pakistan seeking career-relevant skills",
        "tone": ["professional", "informative"],
        "language_preference": "en",
        "guidelines": "Formal English. No slang. Lead with the learner benefit. No emojis on LinkedIn.",
        "prohibited_phrases": ["guaranteed job", "100% success", "cheapest"],
        "example_posts": [
            {"platform": "linkedin", "text": "Skills expire faster than degrees. Our Data Analytics Foundations course is designed for working professionals who want practical, job-relevant skills in eight weeks, with live mentor sessions every weekend. Enrolment opens on 15 January."},
            {"platform": "linkedin", "text": "Three habits of professionals who keep learning: set a weekly study block, apply each lesson to a real task, and review progress monthly. Small routines compound. What is yours?"},
            {"platform": "x", "text": "New cohort enrolment opens 15 January. Eight weeks. Live mentors. Real projects. Details at the link in our profile."},
            {"platform": "instagram", "text": "Meet Ayesha, a marketing analyst who completed our Excel for Business course while working full time. Consistent effort and structured guidance. Your next step starts with one lesson."},
            {"platform": "linkedin", "text": "We are hiring a Learning Experience Designer for our Lahore team. You will design course content, work with subject experts and measure learner outcomes. Applications close on 20 January."},
        ],
    },
]