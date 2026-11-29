import chess
import chess.engine

stockfish_path = "engine/stockfish-windows-x86-64-universal/stockfish/stockfish-windows-x86-64-universal.exe"
engine = chess.engine.SimpleEngine.popen_uci(stockfish_path)
board = chess.Board()  #starting position

info = engine.analyse(board, chess.engine.Limit(depth=15))
print("Score:", info["score"].white())
print("Best move:", board.san(info["pv"][0]))

engine.quit()