"""Pass/fail rules for retrieval and answers."""

import re


def mentions(text, item):
    """Whole-word match, so 'Tom' does not match 'customer'. A tuple means any."""
    options = item if isinstance(item, tuple) else (item,)
    return any(
        re.search(rf"(?<!\w){re.escape(o)}(?!\w)" if o[-1].isalnum() else re.escape(o), text, re.I)
        for o in options
    )


def retrieval_passes(case, tasks):
    """True or False, or None when the case expects no particular record."""
    return case["ids"] <= {task["id"] for task in tasks} if case["ids"] else None


def answer_passes(case, answer):
    has_all = all(mentions(answer, item) for item in case["need"])
    return has_all and not any(mentions(answer, item) for item in case["ban"])
