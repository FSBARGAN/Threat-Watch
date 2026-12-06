"""Rules for tagging a post: attack type, matched keywords, and mentioned locations."""

import re
from functools import lru_cache

ATTACK_CATEGORIES: dict[str, list[str]] = {
    "DDoS Attacks": ["ddos", "denial of service", "flooding", "botnet", "amplification"],
    "Hacking": ["hack", "hacked", "hacking", "exploited", "vulnerability", "rce", "breached"],
    "Defacement": ["deface", "defaced", "website defacement"],
    "Data Breach": ["breach", "data leak", "leaked data", "stolen data", "compromised data"],
    "Phishing": ["phishing", "phish", "spear phishing", "email scam"],
}

NO_MATCH = "Other"
UNKNOWN = "Unknown"
NOT_AVAILABLE = "N/A"


def classify_attack(text: str | None) -> str:
    """Return the first attack category whose terms appear in the text."""
    if not text:
        return UNKNOWN
    lowered = text.lower()
    for category, terms in ATTACK_CATEGORIES.items():
        if any(term in lowered for term in terms):
            return category
    return UNKNOWN


def match_keywords(text: str | None, keywords: list[str]) -> list[str]:
    """Return tracked keywords found as whole words in the text, or ['Other']."""
    normalized_text = re.sub(r"[^\w\s]", " ", (text or "").lower())
    found = {
        keyword
        for keyword in keywords
        if re.search(rf"\b{re.escape(keyword.lower().strip())}\b", normalized_text)
    }
    return sorted(found) if found else [NO_MATCH]


@lru_cache(maxsize=1)
def _nlp():
    import spacy  # loaded lazily so tests and imports stay fast

    return spacy.load("en_core_web_sm")


def extract_locations(text: str | None) -> list[str]:
    """Use spaCy named-entity recognition to find countries and cities (GPE)."""
    if not text:
        return [NOT_AVAILABLE]
    locations = [ent.text for ent in _nlp()(text).ents if ent.label_ == "GPE"]
    return locations or [NOT_AVAILABLE]
