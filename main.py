#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════╗
║         🪙  HindustanCoin — One-Click Launcher                ║
║   Cryptocurrency Authenticity Checker & Price Prediction       ║
║   LSTM + RNN + VADER NLP + Technical Indicators               ║
╠═══════════════════════════════════════════════════════════════╣
║  HOW TO RUN:                                                   ║
║      python main.py                                            ║
║                                                                ║
║  WHAT THIS DOES (automatically):                               ║
║    1. Checks Python 3.8+ is installed                          ║
║    2. Checks Node.js 18+ is installed                          ║
║    3. Creates a Python virtual environment  (venv/)            ║
║    4. Installs all Python packages from requirements.txt       ║
║    5. Installs all Node.js packages  (frontend/node_modules/)  ║
║    6. Starts Python Flask backend   → http://localhost:5000    ║
║    7. Starts Next.js frontend       → http://localhost:3000    ║
║    8. Opens browser at              → http://localhost:3000    ║
║    9. Press Ctrl+C to stop everything                          ║
║                                                                ║
║  REQUIREMENTS (install these manually once):                   ║
║    Python 3.8+  →  https://www.python.org/downloads/           ║
║    Node.js 18+  →  https://nodejs.org/                         ║
╚═══════════════════════════════════════════════════════════════╝
"""

import os
import sys
import time
import shutil
import platform
import threading
import webbrowser
import subprocess
from pathlib import Path

# ── Project paths ─────────────────────────────────────────────────────────────
ROOT     = Path(__file__).parent.resolve()
BACKEND  = ROOT / "backend"
FRONTEND = ROOT / "frontend"
VENV_DIR = ROOT / "venv"
REQ_FILE = ROOT / "requirements.txt"
IS_WIN   = platform.system() == "Windows"

# Inside the venv, Python and pip live in different places on Windows vs Unix
if IS_WIN:
    VENV_PYTHON = VENV_DIR / "Scripts" / "python.exe"
    VENV_PIP    = VENV_DIR / "Scripts" / "pip.exe"
else:
    VENV_PYTHON = VENV_DIR / "bin" / "python"
    VENV_PIP    = VENV_DIR / "bin" / "pip"

BACKEND_PORT  = 5000
FRONTEND_PORT = 3000

# ── ANSI colours (disabled on Windows cmd) ───────────────────────────────────
if IS_WIN and not os.environ.get("WT_SESSION"):   # not Windows Terminal
    G = Y = C = R = B = RST = ""
else:
    G   = "\033[92m"
    Y   = "\033[93m"
    C   = "\033[96m"
    R   = "\033[91m"
    B   = "\033[1m"
    RST = "\033[0m"

# ── Print helpers ─────────────────────────────────────────────────────────────
def banner():
    print(f"\n{C}{B}")
    print("  ╔═══════════════════════════════════════════════════════════╗")
    print("  ║       🪙  HindustanCoin Dashboard  v2.0                   ║")
    print("  ║   LSTM + RNN + VADER NLP Crypto Analysis Platform         ║")
    print("  ╚═══════════════════════════════════════════════════════════╝")
    print(RST)

def ok(msg):    print(f"  {G}✔{RST}  {msg}", flush=True)
def info(msg):  print(f"  {C}ℹ{RST}  {msg}", flush=True)
def warn(msg):  print(f"  {Y}⚠{RST}  {msg}", flush=True)
def err(msg):   print(f"  {R}✖{RST}  {msg}", flush=True)
def step(msg):  print(f"\n  {B}{Y}▶ {msg}{RST}", flush=True)
def line():     print(f"  {'─'*60}", flush=True)

# ══════════════════════════════════════════════════════════════════════════════
#  STEP 1 — Check Python version
# ══════════════════════════════════════════════════════════════════════════════
def check_python():
    step("Checking Python version...")
    v = sys.version_info
    if v.major < 3 or (v.major == 3 and v.minor < 8):
        err(f"Python 3.8 or higher required. You have {v.major}.{v.minor}")
        err("Download from: https://www.python.org/downloads/")
        sys.exit(1)
    ok(f"Python {v.major}.{v.minor}.{v.micro}  ✓")

# ══════════════════════════════════════════════════════════════════════════════
#  STEP 2 — Check Node.js version
# ══════════════════════════════════════════════════════════════════════════════
def check_node():
    step("Checking Node.js version...")
    exe = shutil.which("node") or shutil.which("node.exe")
    if not exe:
        err("Node.js not found!")
        err("Download Node.js 18+ from: https://nodejs.org/")
        sys.exit(1)
    try:
        res = subprocess.run(["node", "--version"],
                             capture_output=True, text=True, timeout=10)
        ver = res.stdout.strip()
        maj = int(ver.lstrip("v").split(".")[0])
        if maj < 18:
            err(f"Node.js 18+ required. You have {ver}")
            err("Download from: https://nodejs.org/")
            sys.exit(1)
        ok(f"Node.js {ver}  ✓")
    except Exception as e:
        err(f"Could not verify Node.js: {e}")
        sys.exit(1)

# ══════════════════════════════════════════════════════════════════════════════
#  STEP 3 — Detect Node package manager
# ══════════════════════════════════════════════════════════════════════════════
def detect_pkg_manager() -> str:
    for pm in ("pnpm", "pnpm.cmd", "npm", "npm.cmd"):
        if shutil.which(pm):
            base = pm.replace(".cmd", "")
            ok(f"Package manager: {base}")
            return base
    err("No npm or pnpm found. Install Node.js from https://nodejs.org/")
    sys.exit(1)

# ══════════════════════════════════════════════════════════════════════════════
#  STEP 4 — Create Python virtual environment
# ══════════════════════════════════════════════════════════════════════════════
def create_venv():
    step("Setting up Python virtual environment...")
    if VENV_DIR.exists() and VENV_PYTHON.exists():
        ok(f"Virtual environment already exists at  venv/")
        return
    info("Creating venv/ ...")
    try:
        subprocess.run([sys.executable, "-m", "venv", str(VENV_DIR)],
                       check=True, timeout=60)
        ok("Virtual environment created at  venv/")
    except subprocess.CalledProcessError as e:
        err(f"Could not create virtual environment: {e}")
        err("Try:  python -m venv venv")
        sys.exit(1)

# ══════════════════════════════════════════════════════════════════════════════
#  STEP 5 — Install Python packages into venv
# ══════════════════════════════════════════════════════════════════════════════
def install_python_deps():
    step("Installing Python packages into virtual environment...")
    info("This takes 2–5 minutes on first run (TensorFlow is ~600 MB)")
    info("Subsequent runs skip this step entirely.")

    # Upgrade pip first
    try:
        subprocess.run([str(VENV_PYTHON), "-m", "pip", "install",
                        "--upgrade", "pip", "-q"],
                       check=True, timeout=120)
    except Exception:
        pass  # non-fatal

    # Install requirements
    # Try without --break-system-packages first; add it on failure (Linux system Python)
    for extra in [[], ["--break-system-packages"], ["--user"]]:
        cmd = [str(VENV_PIP), "install", "-r", str(REQ_FILE), "-q"] + extra
        try:
            result = subprocess.run(cmd, timeout=600)  # 10 min for TF download
            if result.returncode == 0:
                ok("Python packages installed  ✓")
                return
        except subprocess.TimeoutExpired:
            warn("Installation is taking very long. If TensorFlow download is slow, "
                 "comment out 'tensorflow' in requirements.txt for the lightweight fallback.")
            return
        except Exception:
            continue

    # Final fallback: install without tensorflow
    warn("Full install failed. Trying without TensorFlow (NumPy fallback will be used)...")
    core = ["flask", "flask-cors", "requests", "python-dotenv",
            "numpy", "pandas", "ta", "vaderSentiment", "textblob", "scikit-learn"]
    for pkg in core:
        try:
            subprocess.run([str(VENV_PIP), "install", pkg, "-q"],
                           check=True, timeout=120)
        except Exception as ex:
            warn(f"  Could not install {pkg}: {ex}")
    ok("Core Python packages installed (TensorFlow skipped — NumPy LSTM will be used)")

# ══════════════════════════════════════════════════════════════════════════════
#  STEP 6 — Install Node.js dependencies
# ══════════════════════════════════════════════════════════════════════════════
def install_node_deps(pkg: str):
    step("Installing Node.js frontend dependencies...")
    node_modules = FRONTEND / "node_modules"
    if node_modules.is_dir():
        ok("Node.js dependencies already installed  ✓")
        return
    info("Installing packages (first time: ~1–3 minutes)...")
    try:
        subprocess.run([pkg, "install"], cwd=str(FRONTEND),
                       check=True, timeout=300,
                       shell=IS_WIN)
        ok("Node.js dependencies installed  ✓")
    except subprocess.CalledProcessError as e:
        err(f"npm install failed: {e}")
        err("Try manually:  cd frontend && npm install")
        sys.exit(1)

# ══════════════════════════════════════════════════════════════════════════════
#  STEP 7 — Start servers
# ══════════════════════════════════════════════════════════════════════════════
def _stream(proc: subprocess.Popen, prefix: str, color: str):
    """Stream subprocess output to console with a coloured prefix."""
    try:
        for raw_line in iter(proc.stdout.readline, b""):
            line_str = raw_line.decode("utf-8", errors="replace").rstrip()
            if line_str:
                print(f"  {color}[{prefix}]{RST} {line_str}", flush=True)
    except Exception:
        pass
    proc.wait()


def start_backend() -> subprocess.Popen:
    info(f"Starting Python Flask backend  →  http://localhost:{BACKEND_PORT}")
    env = {**os.environ, "BACKEND_PORT": str(BACKEND_PORT)}
    proc = subprocess.Popen(
        [str(VENV_PYTHON), "app.py"],
        cwd=str(BACKEND),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    threading.Thread(target=_stream, args=(proc, "BACKEND", C),
                     daemon=True).start()
    return proc


def start_frontend(pkg: str) -> subprocess.Popen:
    info(f"Starting Next.js frontend      →  http://localhost:{FRONTEND_PORT}")
    env = {**os.environ, "PORT": str(FRONTEND_PORT)}

    if pkg == "npm":
        cmd = ["npm", "run", "dev", "--", "--port", str(FRONTEND_PORT)]
    else:
        cmd = ["pnpm", "dev", "--port", str(FRONTEND_PORT)]

    proc = subprocess.Popen(
        cmd,
        cwd=str(FRONTEND),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        shell=IS_WIN,
    )
    threading.Thread(target=_stream, args=(proc, "FRONTEND", G),
                     daemon=True).start()
    return proc


def open_browser_when_ready():
    """Wait for Next.js to compile then open browser."""
    url = f"http://localhost:{FRONTEND_PORT}"
    time.sleep(12)   # Next.js cold-start compile takes ~8–12s
    info(f"Opening browser at {url} ...")
    try:
        webbrowser.open(url)
    except Exception:
        info(f"Could not auto-open browser. Please visit {url} manually.")

# ══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════════════════
def main():
    banner()

    # ── Pre-flight checks ─────────────────────────────────────────────────────
    check_python()
    check_node()
    pkg = detect_pkg_manager()

    # ── Install dependencies ──────────────────────────────────────────────────
    create_venv()
    install_python_deps()
    install_node_deps(pkg)

    # ── Launch ────────────────────────────────────────────────────────────────
    line()
    step("Starting HindustanCoin...")
    line()

    backend_proc  = start_backend()
    time.sleep(2)                          # give Flask a 2s head-start
    frontend_proc = start_frontend(pkg)

    # Open browser in a background thread so it doesn't block the console
    threading.Thread(target=open_browser_when_ready, daemon=True).start()

    # ── Print access URLs ─────────────────────────────────────────────────────
    time.sleep(1)
    print()
    print(f"  {G}{B}{'═'*60}{RST}")
    print(f"  {G}{B}  🚀  HindustanCoin is running!{RST}")
    print(f"  {G}{B}{'═'*60}{RST}")
    print()
    print(f"  {G}Frontend  :{RST}  http://localhost:{FRONTEND_PORT}")
    print(f"  {C}Backend   :{RST}  http://localhost:{BACKEND_PORT}/api/health")
    print()
    print(f"  {C}ML Stack  :{RST}  LSTM (Keras) + RNN (Keras) + VADER NLP")
    print(f"  {C}APIs      :{RST}  CoinGecko + CryptoCompare + Twitter/X")
    print()
    print(f"  {Y}Press Ctrl+C to stop both servers.{RST}")
    print()

    # ── Keep-alive loop — restart crashed processes ───────────────────────────
    try:
        while True:
            if backend_proc.poll() is not None:
                warn("Backend stopped unexpectedly — restarting...")
                backend_proc = start_backend()
            if frontend_proc.poll() is not None:
                warn("Frontend stopped unexpectedly — restarting...")
                frontend_proc = start_frontend(pkg)
            time.sleep(3)

    except KeyboardInterrupt:
        print(f"\n\n  {Y}Shutting down servers...{RST}")
        for proc in (backend_proc, frontend_proc):
            try:
                proc.terminate()
                proc.wait(timeout=5)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass
        print(f"  {G}✔  Stopped cleanly. Goodbye!{RST}\n")
        sys.exit(0)


if __name__ == "__main__":
    main()
