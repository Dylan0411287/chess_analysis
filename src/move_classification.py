# from the Chess.com expected-points thresholds (Feb 2026)
# Expected points = win chance on a 0-1 scale, from the mover's point of view.
# Each entry is (upper limit of points lost, label), checked in order.
THRESHOLDS = [
    (0.02, "Excellent"),
    (0.05, "Good"),
    (0.10, "Inaccuracy"),
    (0.20, "Mistake"),
]


def classify_move(played, best, win_before, win_after):
    # convert win % (0-100) to expected points (0-1)
    points_lost = (win_before - win_after) / 100

    # engine's top move, or lost nothing at all
    if played == best or points_lost <= 0:
        return "Best"

    for limit, label in THRESHOLDS:
        if points_lost < limit:
            return label
    return "Blunder" # < 0.20 loss