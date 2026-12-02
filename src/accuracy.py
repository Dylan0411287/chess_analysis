import math
import statistics

# cp=centipawns
def win_percent(cp):
    # this tells us the chance of winning (0-100) for a player based on given position
    return 50 + 50 * (2 / (1 + math.exp(-0.00368208 * cp)) - 1) # reference Lichess


def move_accuracy(win_before, win_after):
    # now we convert win % to accuracy (0-100), based on how much win % it threw away.
    if win_after >= win_before:
        return 100.0
    drop = win_before - win_after
    raw = 103.1668 * math.exp(-0.04354 * drop) - 3.1669 # from Lichess
    return max(0.0, min(100.0, raw))  # ensure values between 0-100



def game_accuracy(white_wins, moves):
    # white_wins: White's win % for every position (start + after each move), length n + 1
    # moves: list of (side, accuracy) for each of the n moves

    n = len(moves)
    if n == 0:
        return {"White": 0.0, "Black": 0.0}

    # 1 - window size grows with game length, between 2 and 8
    size = max(2, min(8, n // 10)) # floor

    # 2 - sliding windows, padded at the start so there's one per move
    windows = [white_wins[:size]] * (size - 2) # 
    for start in range(len(white_wins) - size + 1):
        windows.append(white_wins[start:start + size])

    # 3 - weight = volatility (standard deviation) of each window
    weights = [max(0.5, min(12.0, statistics.pstdev(w))) for w in windows] # cap at 12 to prevent
    # extremely volatile sections dominating the accuracy too much.

    # 4 - weighted mean and harmonic mean for each side, then average them
    result = {}
    for side in ("White", "Black"):
        pairs = [(acc, w) for (s, acc), w in zip(moves, weights) if s == side]
        if not pairs:
            result[side] = 0.0
            continue
        accs = [acc for acc, _ in pairs]
        weighted = sum(acc * w for acc, w in pairs) / sum(w for _, w in pairs)
        harmonic = statistics.harmonic_mean([max(a, 1.0) for a in accs])
        result[side] = (weighted + harmonic) / 2
    return result
