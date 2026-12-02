from collections import Counter

import chess
import chess.engine
import chess.pgn

from accuracy import win_percent, move_accuracy, game_accuracy
from move_classification import classify_move

stockfish_path = "engine/stockfish-windows-x86-64-universal/stockfish/stockfish-windows-x86-64-universal.exe"
pgn_path = "games/milksh8k3_vs_TNwertik216111_2026.12.01.pgn"
limit = chess.engine.Limit(depth=18)

def format_score(score):
    """Turn a Stockfish score into text like +0.35, M3 or #."""
    if score.is_mate():
        mate_in = score.mate()
        return "#" if mate_in == 0 else f"M{mate_in}"
    return f"{score.score() / 100:+.2f}"


# step 1 - read the game
with open(pgn_path, encoding="utf-8") as f:
    game = chess.pgn.read_game(f)
moves = list(game.mainline_moves())

# 2 - start the engine
engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)
engine.configure({"Threads": 4, "Hash": 256})

# 3 - Evaluate every position once (start position + after each move)
board = game.board()
analyses = [engine.analyse(board, limit)]
for move in moves:
    board.push(move)
    analyses.append(engine.analyse(board, limit))
engine.quit()

# 4 - Walk through the game and print basic analysis
board = game.board()
move_results = []  # list of (side, accuracy)
labels = [] # list of (side, classification)

for i, move in enumerate(moves):
    before = analyses[i]
    after = analyses[i + 1]

    mover = "White" if board.turn == chess.WHITE else "Black"
    played = board.san(move)
    best_move = before["pv"][0] if "pv" in before else None
    best = board.san(before["pv"][0]) if "pv" in before else "-"

    # Scores from the mover's point of view
    pov = chess.WHITE if mover == "White" else chess.BLACK
    cp_before = before["score"].pov(pov).score(mate_score=10000)
    cp_after = after["score"].pov(pov).score(mate_score=10000)

    win_before = win_percent(cp_before) # cp/score on move i
    win_after = win_percent(cp_after) # cp/score on move i+1
    acc = move_accuracy(win_before, win_after)
    label = classify_move(move, best_move, win_before, win_after)
    
    move_results.append((mover, acc))
    labels.append((mover,label))

    print(f"{board.fullmove_number:>3}. {mover:<5} {played:<7} "
          f"eval {format_score(after['score'].white()):>6}  "
          f"{label:<10} "
          f"acc {acc:5.1f}  best {best}")

    board.push(move)

# 5. Summary
white_wins = [win_percent(a["score"].white().score(mate_score=10000)) for a in analyses]
accuracy = game_accuracy(white_wins, move_results)

print()
order = ["Best", "Excellent", "Good", "Inaccuracy", "Mistake", "Blunder"]
for side in ("White", "Black"):
    counts = Counter(label for s, label in labels if s == side)
    print(f"{side} accuracy: {accuracy[side]:.1f}%")
    for name in order:
        print(f"   {name:<10} {counts[name]}")
    print()