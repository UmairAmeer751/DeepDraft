"""Builds docs/evaluation/language_test_set.csv (30 briefs) from 10 fictional scenarios.
Run from the repo root:  python scripts/make_language_test_set.py
Scenarios are invented for evaluation. They are not collected data."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CAFE = "Chai Junction (fictional demo)"
EDTECH = "Meridian Learning (fictional demo)"
OBJECTIVES = {"awareness", "engagement", "lead_generation", "sales", "announcement"}
MODES = ["en", "ur", "roman_ur"]

# (brand, topic, objective, key_message, cta)
SCENARIOS = [
    (CAFE, "Winter menu launch", "awareness",
     "New winter drinks including kahwa and masala hot chocolate arrive on 15 December.",
     "Visit any branch this weekend."),
    (CAFE, "Eid special tea platter", "sales",
     "A family tea platter with samosas and sweets is available for three days of Eid.",
     "Pre-order at your nearest branch."),
    (CAFE, "Hiring baristas for the Gulberg branch", "lead_generation",
     "We are hiring baristas and shift leads for our new Gulberg branch in Lahore.",
     "Send your CV by direct message."),
    (CAFE, "Customer appreciation", "engagement",
     "We served 50,000 cups this winter and want to thank our regulars.",
     "Tell us your favourite order in the comments."),
    (CAFE, "Independence Day celebration", "announcement",
     "Green and white themed cups and a free paper flag with every order on 14 August.",
     "Visit us on 14 August."),
    (EDTECH, "Free webinar on starting a data analytics career", "lead_generation",
     "A free live webinar for graduates and professionals on Saturday 19 December at 4 PM.",
     "Register using the link in our profile."),
    (EDTECH, "Excel for Business course launch", "awareness",
     "A new six-week evening course for working professionals. Enrolment opens on 11 January.",
     "Join the waiting list."),
    (EDTECH, "App update with offline lessons", "announcement",
     "Version 3.2 of the Meridian app adds offline lessons and faster video loading.",
     "Update the app today."),
    (EDTECH, "Learner success story", "engagement",
     "A learner finished our Excel course while working full time and now leads reporting at her team.",
     "Share what you want to learn next."),
    (EDTECH, "Partial scholarships for fresh graduates", "announcement",
     "Ten partial scholarships are open to fresh graduates. Applications close on 31 January.",
     "Apply through the link in our profile."),
]

def main():
    names = {CAFE, EDTECH}
    rows = []
    n = 0
    for brand, topic, objective, key_message, cta in SCENARIOS:
        assert brand in names, f"brand not in seed data: {brand}"
        assert objective in OBJECTIVES, f"bad objective: {objective}"
        n += 1
        for mode in MODES:
            rows.append({
                "brief_id": f"B{n:02d}_{mode}", "brand": brand, "topic": topic,
                "objective": objective, "key_message": key_message, "cta": cta,
                "language_mode": mode,
            })
    assert len(rows) == 30
    out = ROOT / "docs" / "evaluation" / "language_test_set.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["brief_id", "brand", "topic", "objective",
                                          "key_message", "cta", "language_mode"])
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} briefs to {out}")

if __name__ == "__main__":
    main()