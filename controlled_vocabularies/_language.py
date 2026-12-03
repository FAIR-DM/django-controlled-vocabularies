"""The reading-language rule, which the core and the browsing pages share."""


def entries_in_reading_language(
    entries: list[dict], language: str, default_language: str
) -> list[dict]:
    """Pick the entries to show of a translatable predicate.

    Args:
        entries: Every entry stored under the predicate.
        language: The language being read.
        default_language: The vocabulary's default, used when there is no entry in
            ``language``.

    Returns:
        The entries in the reading language, else in the default language, else the
        ones that carry no language.
    """
    for wanted in (language, default_language):
        found = [e for e in entries if e.get("@language", "").lower() == wanted.lower()]
        if found:
            return found
    return [entry for entry in entries if "@language" not in entry]
