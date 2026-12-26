import json
from pathlib import Path

from .config import CONFIG_PATH


def initialize_profile(role: str, country: str, skills: str = "", experience: int = 0, path: Path = CONFIG_PATH):
    if not role.strip() or not country.strip() or not 0 <= experience <= 80:
        raise ValueError("Provide a role, country and experience between 0 and 80 years")
    config = {
        "target_titles": [role.strip()],
        "candidate_location": country.strip(),
        "required_skills": [s.strip() for s in skills.split(",") if s.strip()],
        "preferred_skills": [],
        "experience_max_years": experience,
        "avoid_keywords": ["unpaid"],
        "require_india_eligibility": country.strip().casefold() == "india",
        "eligible_country_terms": [country.strip().casefold(), "worldwide"],
        "remote_preferences": [],
        "employment_types": [],
        "minimum_score": 0,
        "require_human_approval_before_submit": True,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(config, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    return path
