import chess
import chess.engine
import chess.pgn

stockfish_path = "engine/stockfish-windows-x86-64-universal/stockfish/stockfish-windows-x86-64-universal.exe"
pgn_path = "games/rosukz_vs_milksh8k3_2023.09.14.pgn"
limit = chess.engine.Limit(depth=16)

def format_score(score):
    # Turn a Stockfish score into text , for example +0.50 or M2
    if score.is_mate():
        return f"M{score.mate()}"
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
for i, move in enumerate(moves):
    before = analyses[i]
    after = analyses[i + 1]

    mover = "White" if board.turn == chess.WHITE else "Black"
    played = board.san(move)
    best = board.san(before["pv"][0]) if "pv" in before else "-"

    # score from White's view, mate is counted as a huge number
    cp_before = before["score"].white().score(mate_score=10000)
    cp_after = after["score"].white().score(mate_score=10000)
    # How much the player lost (positive = got worse for them)
    loss = cp_before - cp_after if mover == "White" else cp_after - cp_before

    print(f"{board.fullmove_number:>3}. {mover:<5} {played:<7} "
          f"eval {format_score(after['score'].white()):>6}  "
          f"best {best:<7} loss {max(loss, 0):>5} cp")

    board.push(move)