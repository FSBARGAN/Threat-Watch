from threat_watch.classify import NO_MATCH, UNKNOWN, classify_attack, match_keywords

KEYWORDS = ["Acme Industries", "Contoso", "HP"]


def test_matches_whole_words_case_insensitively():
    text = "Group claims it breached ACME industries and leaked data from Contoso!"
    assert match_keywords(text, KEYWORDS) == ["Acme Industries", "Contoso"]


def test_does_not_match_inside_other_words():
    assert match_keywords("The shop sells chips", KEYWORDS) == [NO_MATCH]


def test_empty_text_returns_other():
    assert match_keywords(None, KEYWORDS) == [NO_MATCH]


def test_classifies_attack_types():
    assert classify_attack("Massive DDoS hit the portal") == "DDoS Attacks"
    assert classify_attack("Website defaced by group X") == "Defacement"
    assert classify_attack("New phishing kit spotted") == "Phishing"


def test_unknown_when_no_category_matches():
    assert classify_attack("Weekly community update") == UNKNOWN
    assert classify_attack(None) == UNKNOWN
