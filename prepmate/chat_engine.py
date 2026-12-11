import re
from .database import initialize_database, save_turn, get_memories, get_recent_turns
from .memory import update_memory_from_message, format_memory

MEMORY_INTENTS = [
    "what do you remember", "what do you know about me", "my profile",
    "show my profile", "what are my preferences", "what are my preparation preferences",
    "show my preferences", "recall my profile",
    "what is my target role", "what's my target role",
    "what is my target job", "which role am i targeting"
]

CATEGORY_PATTERNS = {
    "Aptitude": [r"\baptitude\b", r"\bquantitative ability\b", r"\bquantitative aptitude\b"],
    "Logical Reasoning": [r"\blogical reasoning\b", r"\blogical ability\b"],
    "Verbal Ability": [r"\bverbal ability\b", r"\bverbal aptitude\b", r"\benglish ability\b"],
    "SQL": [r"\bsql\b", r"\bdatabase queries\b"],
    "Python": [r"\bpython\b"],
    "Machine Learning": [r"\bmachine learning\b", r"\bml\b"],
    "Statistics": [r"\bstatistics?\b", r"\bprobability\b"],
    "Data Science": [r"\bdata science\b"],
    "Deep Learning": [r"\bdeep learning\b"],
    "NLP": [r"\bnlp\b", r"natural language processing"],
    "Data Engineering": [r"\bdata engineering\b"],
    "System Design": [r"\bsystem design\b"],
    "Interview Preparation": [r"\binterview preparation\b", r"\binterview prep\b"],
    "Projects": [r"\bprojects?\b", r"\bhands[- ]on project\b", r"\bportfolio project\b"],
}

ROLE_PATTERNS = {
    "Data Scientist": [r"\bdata scientist\b", r"\bdata science role\b"],
    "Data Analyst": [r"\bdata analyst\b", r"\banalyst role\b"],
    "ML Engineer": [r"\bml engineer\b", r"\bmachine learning engineer\b"],
    "General Placement": [r"\bgeneral placement\b", r"\bplacement preparation\b"],
}

def requested_categories(message):
    """Return every explicitly named topic; never broaden a single topic implicitly."""
    text = message.lower()
    return [category for category, patterns in CATEGORY_PATTERNS.items()
            if any(re.search(pattern, text) for pattern in patterns)]

def requested_category(message):
    """Backward-compatible single-category helper."""
    categories = requested_categories(message)
    return categories[0] if len(categories) == 1 else None

def _catalogue_topic_vocabulary(retriever):
    """Build a lightweight vocabulary from resource categories and skill tags."""
    vocabulary = set()
    # Keep known intent labels available for test/lightweight retrievers that
    # expose search() but not their underlying catalogue records.
    for label in list(CATEGORY_PATTERNS) + list(ROLE_PATTERNS):
        vocabulary.update(re.findall(r"[a-z0-9+#.]+", label.lower()))
    for resource in getattr(retriever, "resources", []):
        values = [resource.get("category", ""), resource.get("title", "")]
        values.extend(resource.get("skills", []))
        for value in values:
            vocabulary.update(re.findall(r"[a-z0-9+#.]+", str(value).lower()))
    return vocabulary


GENERIC_TOPIC_WORDS = {
    "a", "an", "the", "my", "me", "some", "any", "more", "best",
    "good", "top", "beginner", "basic", "basics", "intermediate",
    "advanced", "expert", "practical", "hands", "on", "learning",
    "resources", "resource", "courses", "course", "tutorials",
    "tutorial", "materials", "material", "guides", "guide",
    "books", "book", "practice", "problems", "problem",
    "for", "about", "on", "in", "of", "and", "or", "with",
    "please", "suggest", "recommend", "find", "give", "me",
    "what", "how", "can", "you", "could", "would", "like",
    "role", "job", "career", "preparation", "prep", "placements",
    "placement", "interview", "interviews"
}


def _explicit_topic_phrases(message):
    """Extract likely subject phrases from common resource/topic request wording."""
    text = re.sub(r"\s+", " ", message.lower()).strip(" .?!")
    candidates = []

    patterns = [
        r"\b(?:resources?|courses?|tutorials?|books?|guides?|materials?|practice problems?)\s+(?:for|about|on|in|covering)\s+(.+)$",
        r"\b(?:what about|how about|learn about|study|focused on|focus on|covering)\s+(.+)$",
        r"\b(?:for|about|on)\s+(.+)$",
        r"\b(?:suggest|recommend|find|show me|give me)\s+(.+?)\s+(?:resources?|courses?|tutorials?|guides?)\b"
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            candidates.append(match.group(1))

    phrases = []
    for candidate in candidates:
        # A conjunction separates independently requested subjects.
        for part in re.split(r"\s+(?:and|or)\s+|[,;/]", candidate):
            part = re.sub(r"\b(?:at the|at|level|for placements?)\b.*$", "", part).strip()
            part = re.sub(r"^(?:the|a|an|my|some|any)\s+", "", part).strip()
            part = re.sub(r"\b(?:beginner|basic|intermediate|advanced|expert|practical)\b", "", part)
            part = re.sub(r"\s+", " ", part).strip(" .?!")
            if part and part not in phrases:
                phrases.append(part)
    return phrases


def unsupported_explicit_topics(message, retriever):
    """
    Identify explicit subject phrases absent from the resource catalogue.

    Only resource/learning requests and contextual topic follow-ups are checked.
    This prevents ordinary informational questions from being mistaken for
    resource searches while still catching mixed supported/unsupported topics.
    """
    resource_intent = re.search(
        r"\b(?:resources?|courses?|tutorials?|books?|guides?|materials?|practice|learn|study|suggest|recommend|find|show me|give me)\b",
        message.lower()
    )
    if not resource_intent and not is_follow_up(message):
        return []

    vocabulary = _catalogue_topic_vocabulary(retriever)
    unsupported = []
    for phrase in _explicit_topic_phrases(message):
        if requested_role(phrase):
            continue
        tokens = re.findall(r"[a-z0-9+#.]+", phrase.lower())
        meaningful = [token for token in tokens if token not in GENERIC_TOPIC_WORDS]
        if not meaningful:
            continue
        # A topic is supported only when every meaningful token is represented
        # in the catalogue taxonomy. This deliberately checks the full phrase,
        # not semantic similarity: a generic word such as "computing" appearing
        # in an unrelated title (e.g. numerical computing) must not make
        # "quantum computing" appear supported.
        missing_tokens = [token for token in meaningful if token not in vocabulary]
        if not missing_tokens:
            continue
        if phrase not in unsupported:
            unsupported.append(phrase)
    return unsupported

def requested_role(message):
    """Return a role only when it is explicitly present in the current message."""
    text = message.lower()
    for role, patterns in ROLE_PATTERNS.items():
        if any(re.search(pattern, text) for pattern in patterns):
            return role
    return None

def requested_level(message):
    text = message.lower()
    if any(term in text for term in ["advanced", "expert-level", "more difficult", "next level"]):
        return "Advanced"
    if any(term in text for term in ["beginner", "basic", "fundamentals", "introductory"]):
        return "Beginner"
    if "intermediate" in text:
        return "Intermediate"
    return None


MORE_RESOURCE_PATTERNS = [
    r"\bmore\b", r"\banother\b", r"\bsome more\b",
    r"\badditional\b", r"\bother resources\b"
]


def is_more_request(message):
    """Identify requests for additional results, not merely a topic/difficulty switch."""
    text = message.lower().strip()
    return any(re.search(pattern, text) for pattern in MORE_RESOURCE_PATTERNS)


def previously_shown_resource_ids(recent_turns):
    """Collect resource IDs from the current follow-up chain, including its first request."""
    seen = set()
    for turn in reversed(recent_turns):
        seen.update(str(value) for value in turn.get("resource_ids", []) if value)
        # Include the originating request, then stop at its boundary. Consecutive
        # elliptical follow-ups remain part of the same recommendation chain.
        if not is_follow_up(turn.get("user_message", "")):
            break
    return seen


FOLLOW_UP_PATTERNS = [
    r"^what about\b", r"^how about\b", r"^and\b", r"^also\b",
    r"^can you suggest (?:some )?(?:more|another)",
    r"^suggest (?:some )?(?:more|another)",
    r"^(?:can you )?suggest (?:some )?(?:advanced|beginner|intermediate) (?:ones|resources)\b",
    r"^give me (?:some )?(?:more|another)",
    r"^more (?:resources|examples|options)\b", r"^another (?:set|few|one)\b",
    r"\b(those|these|ones|them)\b", r"^same for\b",
    r"^show me (?:some )?more\b",
]

def is_follow_up(message):
    """Detect elliptical follow-ups that depend on the preceding resource request."""
    text = message.lower().strip(" .?!\\t")
    return any(re.search(pattern, text) for pattern in FOLLOW_UP_PATTERNS)

def previous_resource_context(recent_turns):
    """Recover the most recent explicit category and difficulty from this profile's chat."""
    category = None
    level = None
    for turn in reversed(recent_turns):
        user_message = turn.get("user_message", "")
        if not category:
            found = requested_categories(user_message)
            if found:
                category = found[-1]
        if not level:
            level = requested_level(user_message)
        if category and level:
            break
    return {"category": category, "level": level}

def resolve_request_context(message, recent_turns):
    """Resolve only missing dimensions of a follow-up; explicit current-turn values win."""
    categories = requested_categories(message)
    level = requested_level(message)
    inherited = previous_resource_context(recent_turns) if is_follow_up(message) else {}
    if not categories and inherited.get("category"):
        categories = [inherited["category"]]
    if not level and inherited.get("level"):
        level = inherited["level"]
    return {
        "categories": categories,
        "level": level,
        "is_follow_up": bool(inherited),
        "inherited_category": inherited.get("category"),
        "inherited_level": inherited.get("level")
    }

class PrepMateEngine:
    def __init__(self, retriever):
        self.retriever = retriever
        initialize_database()

    def respond(self, profile_id, message):
        clean = message.strip()
        if not clean:
            return {"text": "Please enter a question or describe what you want to prepare for.", "resources": [], "memories": get_memories(profile_id)}

        # Read prior turns before saving the current message so context is not self-derived.
        recent_turns = get_recent_turns(profile_id)
        memories = update_memory_from_message(profile_id, clean)
        lower = clean.lower().strip(" ?.!\\t")
        is_memory_intent = any(term in lower for term in MEMORY_INTENTS)
        context = resolve_request_context(clean, recent_turns)
        more_request = is_more_request(clean)
        excluded_resource_ids = previously_shown_resource_ids(recent_turns) if more_request else set()
        unsupported_topics = unsupported_explicit_topics(clean, self.retriever)

        if is_memory_intent:
            target_role_question = any(term in lower for term in [
                "what is my target role", "what's my target role",
                "what is my target job", "which role am i targeting"
            ])
            if target_role_question:
                if memories.get("target_role"):
                    answer = f"Your saved target role is **{memories['target_role']}**."
                else:
                    answer = "You don't currently have a target role saved in your preparation profile. Tell me the role you're targeting, and I can save it."
            else:
                answer = "Here is the preparation profile I have saved for you:\\n" + format_memory(memories)
            results = []
        elif unsupported_topics:
            topic_text = ", ".join(f"**{topic}**" for topic in unsupported_topics)
            answer = (
                f"I couldn't find resources for {topic_text} in the current resource collection. "
                "I haven't substituted unrelated resources. Try a topic available in the catalogue "
                "or broaden your request."
            )
            results = []
        else:
            categories = context["categories"]
            level = context["level"]
            explicit_role = requested_role(clean)
            # The saved target role remains relevant even when a skill category is specified.
            effective_role = explicit_role or (memories.get("target_role") if not categories else None)
            query_parts = [clean]
            if categories:
                query_parts.append("topic " + " ".join(categories))
            if level:
                query_parts.append("difficulty " + level)
            if not explicit_role and memories.get("target_role"):
                query_parts.append("target role " + memories["target_role"])
            if memories.get("preferred_skills") and not categories:
                query_parts.append("preferred skills " + memories["preferred_skills"])

            try:
                results = self.retriever.search(" ".join(query_parts), top_k=100, level=level)
            except TypeError:
                results = self.retriever.search(" ".join(query_parts), top_k=100)

            # Exclude resources already displayed in this recommendation chain when
            # the user explicitly asks for additional resources.
            if excluded_resource_ids:
                results = [
                    item for item in results
                    if str(item.get("id") or item.get("title", "")) not in excluded_resource_ids
                ]

            # Hard constraints are applied after semantic candidate retrieval.
            if categories:
                category_set = {c.casefold() for c in categories}
                results = [r for r in results if r.get("category", "").casefold() in category_set]

            if effective_role:
                role_key = effective_role.casefold()
                results = [
                    r for r in results
                    if not r.get("target_roles") or role_key in {x.casefold() for x in r.get("target_roles", [])}
                ]

            # Project intent means project briefs, not generic courses that mention projects.
            if "Projects" in categories:
                results = [
                    r for r in results
                    if r.get("category", "").casefold() == "projects"
                    and r.get("resource_type") == "Hands-on Project"
                ]

            preferred = [s.strip().lower() for s in memories.get("preferred_skills", "").split(",") if s.strip()]
            for item in results:
                searchable = " ".join([item.get("title", ""), item.get("category", ""), item.get("description", ""), " ".join(item.get("skills", []))]).lower()
                profile_bonus = 0.04 * sum(skill in searchable for skill in preferred)
                item["ranking_score"] = item.get("similarity", 0.0) + profile_bonus
            results.sort(key=lambda item: item.get("ranking_score", item.get("similarity", 0.0)), reverse=True)
            results = results[:5]

            if results:
                answer = "I found resources matching your request"
                if level:
                    answer += f" at the {level.lower()} level"
                if categories:
                    answer += " in " + ", ".join(categories)
                if effective_role:
                    answer += f" for the {effective_role} role"
                answer += "."
            else:
                if more_request and excluded_resource_ids:
                    answer = "You've already seen all the matching resources available in the current collection for this topic and difficulty. I haven't repeated previously suggested resources."
                else:
                    answer = "I couldn't find a close match in the current resource collection. Try specifying a skill, topic or role."

            if memories:
                answer += "\n\nYour saved profile:\n" + format_memory(memories)

        shown_resource_ids = [str(item.get("id") or item.get("title", "")) for item in results]
        save_turn(profile_id, clean, answer, shown_resource_ids)
        return {
            "text": answer,
            "resources": results,
            "memories": memories,
            "recent_turns": get_recent_turns(profile_id),
            "context": context,
            "excluded_resource_ids": sorted(excluded_resource_ids),
            "more_request": more_request
        }
