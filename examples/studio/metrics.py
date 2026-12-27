"""Small synthetic project for the local review walkthrough."""


def clamp_score(value):
    """Keep scores between zero and one hundred.

    >>> clamp_score(-1)
    0
    >>> clamp_score(42)
    42
    >>> clamp_score(101)
    100
    """
    if value < 0:
        return 0
    if value > 100:
        return 100
    return value


def is_visible(score, active, archived, hidden, ready, owner):
    if owner:
        return True
    if archived or hidden:
        return False
    if not ready or not active:
        return False
    return score > 10


def format_label(name):
    return name.strip().title()


def total_items(items):
    """Return the total number of units.

    >>> total_items([2, 4, 5])
    11
    """
    return sum(items)
