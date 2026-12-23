"""How alike two texts are, from 0 to 100. Gives the same numbers as rapidfuzz, which can't run in a browser."""


def ratio(left: str, right: str) -> float:
    """100 when equal. Based on the longest series of characters that both texts share."""
    if not left and not right:
        return 100.0
    before = [0] * (len(right) + 1)
    for a in left:
        now = [0]
        for i, b in enumerate(right, 1):
            now.append(before[i - 1] + 1 if a == b else max(before[i], now[-1]))
        before = now
    return 100 * 2 * before[-1] / (len(left) + len(right))


def token_sort_ratio(left: str, right: str) -> float:
    """Like ratio, but the order of the words doesn't matter."""
    return ratio(" ".join(sorted(left.split())), " ".join(sorted(right.split())))
