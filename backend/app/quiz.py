"""Marks a spoken quiz answer. Speech-to-text may spell an English word in Devanagari
or slightly differently, so we accept listed spellings and close matches."""
import difflib


def is_correct(said: str, accepted: list) -> bool:
    said = said.strip().lower()
    if not said:
        return False
    words = said.split()
    for a in accepted:
        if len(a) <= 3:  # numbers and tiny words must match a whole word: "10" is not in "100"
            if a in words:
                return True
            continue
        if a in said:
            return True
        # fuzzy match only for longer words, so "10" never matches "100"
        if len(a) >= 5 and any(difflib.SequenceMatcher(None, a, w).ratio() >= 0.8 for w in words):
            return True
    return False
