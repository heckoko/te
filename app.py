import os
import sqlite3
from fastapi import FastAPI, Request
from pydantic import BaseModel
import chess
import random
import subprocess
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

DATABASE = os.path.join(os.path.dirname(__file__), "chess.db")
STOCKFISH_PATH = os.getenv("STOCKFISH_PATH", "")  # optional path to stockfish binary

app = FastAPI(title="Chess Robin Backend")

# Serve frontend static files under /web (serves index.html when opening /web/)
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
if os.path.isdir(frontend_dir):
    app.mount("/web", StaticFiles(directory=frontend_dir, html=True), name="web")

def init_db():
    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        username TEXT,
        rating INTEGER DEFAULT 1500,
        wins INTEGER DEFAULT 0,
        losses INTEGER DEFAULT 0,
        draws INTEGER DEFAULT 0
    );
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS matches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pgn TEXT,
        white_id TEXT,
        black_id TEXT,
        result TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)
    conn.commit()
    conn.close()

init_db()

class MoveRequest(BaseModel):
    fen: str
    level: int = 50  # 1..100

class ExplainRequest(BaseModel):
    fen: str
    move: str = None

def stockfish_bestmove(fen, movetime_ms=1000, skill=None, elo=None):
    # Try to run Stockfish via UCI in a safe way using communicate with timeout.
    try:
        if not STOCKFISH_PATH:
            raise FileNotFoundError("No stockfish path configured")
        # Prepare UCI command sequence. We add 'quit' so engine exits and communicate returns.
        cmds = ["uci"]
        if skill is not None:
            cmds.append(f"setoption name Skill Level value {skill}")
        if elo is not None:
            cmds.append("setoption name UCI_LimitStrength value true")
            cmds.append(f"setoption name UCI_Elo value {elo}")
        cmds.append(f"position fen {fen}")
        cmds.append(f"go movetime {movetime_ms}")
        cmds.append("quit")
        cmdstr = "\n".join(cmds) + "\n"

        p = subprocess.Popen([STOCKFISH_PATH], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        # timeout: give a small cushion over movetime
        timeout_s = movetime_ms / 1000.0 + 3.0
        out, err = p.communicate(cmdstr, timeout=timeout_s)
        # parse output for bestmove
        best = None
        for line in out.splitlines():
            line = line.strip()
            if line.startswith("bestmove"):
                parts = line.split()
                if len(parts) >= 2:
                    best = parts[1]
                    break
        if best:
            return best
        # if engine didn't return bestmove, fallback
        raise RuntimeError("No bestmove from engine")
    except Exception:
        # fallback: random legal move (server-side)
        try:
            board = chess.Board(fen)
            moves = list(board.legal_moves)
            if not moves:
                return None
            mv = random.choice(moves)
            return mv.uci()
        except Exception:
            return None

@app.post("/api/move")
async def api_move(req: MoveRequest):
    # map level to parameters
    L = max(1, min(100, req.level))
    skill = round((L-1)*20/99)
    movetime = round(100 + (L-1)*(5000-100)/99)
    elo = round(800 + (L-1)*(3000-800)/99)
    best = stockfish_bestmove(req.fen, movetime_ms=movetime, skill=skill, elo=elo)
    return {"bestmove": best, "skill": skill, "movetime_ms": movetime, "elo": elo}

@app.post("/api/explain")
async def api_explain(req: ExplainRequest):
    board = chess.Board(req.fen)
    lastmove = req.move
    # simple heuristic explanation
    expl = ""
    if board.is_checkmate():
        expl = "Позиция матовая или есть мат в позиции."
    elif board.is_check():
        expl = "Ваш король под шахом — нужно защититься."
    else:
        # material balance
        pieces = list(board.piece_map().values())
        score = 0
        vals = {"P":1,"N":3,"B":3,"R":5,"Q":9,"K":0}
        for p in pieces:
            v = vals.get(p.symbol().upper(),0)
            score += v if p.color else -v  # white positive
        expl = f"Материальный баланс (положительное — в пользу белых): {score}."
    # If STOCKFISH available, add best line short analysis
    analysis = ""
    try:
        if STOCKFISH_PATH:
            best = stockfish_bestmove(req.fen, movetime_ms=400, skill=10)
            analysis = f"Краткий лучший ход по движку: {best}."
    except Exception:
        analysis = ""
    return {"explanation": expl, "analysis": analysis}

@app.get("/api/ping")
async def ping():
    return {"ok": True}

@app.post("/api/save_match")
async def save_match(request: Request):
    data = await request.json()
    pgn = data.get("pgn","")
    white = data.get("white_id")
    black = data.get("black_id")
    result = data.get("result")
    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()
    cur.execute("INSERT INTO matches (pgn, white_id, black_id, result) VALUES (?,?,?,?)", (pgn, white, black, result))
    conn.commit()
    conn.close()
    return {"ok": True}

if __name__ == "__main__":
    try:
        import uvicorn
        # Запускаем приложение через uvicorn
        uvicorn.run(app, host="127.0.0.1", port=8000)
    except Exception as e:
        print("Не удалось запустить сервер uvicorn:", e)
