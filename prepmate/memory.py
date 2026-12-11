import re
from .database import upsert_memory, get_memories, delete_memory

SKILL_TERMS = [
    "Python", "SQL", "Machine Learning", "Statistics", "Deep Learning",
    "Data Science", "NLP", "Data Engineering", "System Design"
]


def extract_profile_facts(message: str) -> dict:
    """Extract only facts explicitly stated as information about the user.

    In particular, a request for 'advanced resources' must not overwrite the
    learner's stored experience level.
    """
    text = message.strip()
    lower = text.lower()
    facts = {}

    # Save a target role only when the user explicitly names a recognized role.
    # Generic phrases such as "resources for placements" must not become a role.
    role_aliases = {
        "Data Scientist": r"data scientist",
        "Data Analyst": r"data analyst",
        "ML Engineer": r"(?:ml engineer|machine learning engineer)",
        "Data Engineer": r"data engineer",
        "Software Engineer": r"software engineer",
        "Business Analyst": r"business analyst",
    }
    explicit_role_context = re.search(
        r"(?:i am targeting|i'm targeting|my target role is|"
        r"i am preparing for|i'm preparing for|preparing for|"
        r"targeting|projects for|resources for)\s+(?:a\s+|an\s+)?",
        lower
    )
    if explicit_role_context:
        tail = lower[explicit_role_context.end():]
        for role, alias_pattern in role_aliases.items():
            if re.match(alias_pattern + r"\b", tail):
                facts["target_role"] = role
                break

    # Skills are saved only when the message expresses a preference or goal.
    skill_context = any(phrase in lower for phrase in [
        "prefer", "preferred skills", "my skills", "focus on", "working on",
        "interested in", "target skills", "skills are"
    ])
    if skill_context:
        found_skills = [skill for skill in SKILL_TERMS if skill.lower() in lower]
        if found_skills:
            facts["preferred_skills"] = ", ".join(found_skills)

    duration = re.search(r"(?:i have|within|in|over)\s+(\d+)\s*(months?|mos?)", lower)
    if not duration:
        duration = re.search(r"(\d+)\s*(months?|mos?)\s+(?:to prepare|for preparation)", lower)
    if duration:
        facts["timeline"] = f"{duration.group(1)} months"

    # Require an explicit self-description; adjectives describing resources
    # or interview difficulty are not learner-level declarations.
    level_patterns = [
        r"(?:my experience level is|my level is|i am at an? |i am an? |i'm an? |experience level:)\s+(beginner|intermediate|advanced)\b",
        r"\b(beginner|intermediate|advanced)\s+(?:learner|in python|in sql|in machine learning)\b"
    ]
    for pattern in level_patterns:
        match = re.search(pattern, lower)
        if match:
            facts["experience_level"] = match.group(1).title()
            break

    return facts


def update_memory_from_message(profile_id: str, message: str) -> dict:
    # Repair legacy/stale profile values created by older extraction logic.
    # A target role must be a recognized job role, never a generic context word.
    valid_roles = {
        "Data Scientist", "Data Analyst", "ML Engineer", "Data Engineer",
        "Software Engineer", "Business Analyst"
    }
    existing = get_memories(profile_id)
    saved_role = existing.get("target_role")
    if saved_role and saved_role not in valid_roles:
        delete_memory(profile_id, "target_role")

    for key, value in extract_profile_facts(message).items():
        upsert_memory(profile_id, key, value)
    return get_memories(profile_id)


def format_memory(memories: dict) -> str:
    if not memories:
        return "I haven't saved a preparation profile for you yet."
    labels = {
        "target_role": "Target role",
        "preferred_skills": "Preferred skills",
        "timeline": "Preparation timeline",
        "experience_level": "Experience level"
    }
    order = ["target_role", "preferred_skills", "timeline", "experience_level"]
    return "\n".join(
        f"- {labels.get(key, key)}: {memories[key]}"
        for key in order if key in memories
    )
