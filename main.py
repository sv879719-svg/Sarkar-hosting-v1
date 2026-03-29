import os
import sqlite3
import uuid
import subprocess
import sys
import re
import threading
import time
from datetime import datetime
from flask import Flask, render_template_string, request, jsonify, session

# --- CONFIGURATION ---
ACCESS_KEY = "sarkar" 
SECRET_KEY = "rs_ultra_ghost_v12"
APP_NAME = "RS Cold Hosting Private Server"

# --- RENDER VIRTUAL PATHS ---
# Ye paths main server folder se bahar hote hain (Invisble to user)
BASE_DIR = "/tmp" if os.environ.get("RENDER") else os.path.dirname(os.path.abspath(__file__))
VAULT_DIR = os.path.join(BASE_DIR, ".rs_hidden_vault")
LOG_DIR = os.path.join(BASE_DIR, ".rs_ghost_logs")
DB_PATH = os.path.join(BASE_DIR, ".rs_metadata.db")

for d in [VAULT_DIR, LOG_DIR]:
    os.makedirs(d, exist_ok=True)

app = Flask(__name__)
app.secret_key = SECRET_KEY
running_engines = {}

# --- DEPENDENCY AUTO-INSTALLER ---
def check_libs(code, log_file):
    libs = re.findall(r"^(?:from|import)\s+([\w\d]+)", code, re.MULTILINE)
    standard = ['os','sys','time','re','json','sqlite3','subprocess','threading','requests','datetime','random','string','math','flask','uuid']
    with open(log_file, "a") as f:
        for lib in set(libs):
            if lib.lower() not in standard:
                f.write(f"System: Virtualizing library -> {lib}...\n")
                f.flush()
                subprocess.run([sys.executable, "-m", "pip", "install", lib, "--no-cache-dir"], stdout=f, stderr=f)

# --- ENGINE RUNNER ---
def run_ghost_engine(bid, script_path, log_path):
    try:
        with open(script_path, 'r') as f:
            code = f.read()
        
        check_libs(code, log_path)
        
        with open(log_path, "a") as f_log:
            f_log.write(f"\n[⚡] ENGINE BOOTED: {bid}\n")
            f_log.write(f"[🛡️] STATUS: FULL GHOST MODE ACTIVE\n\n")
            f_log.flush()

            # Run in virtual space
            proc = subprocess.Popen([sys.executable, "-u", script_path], 
                                  stdout=f_log, stderr=f_log, 
                                  text=True, bufsize=1, cwd=BASE_DIR)
            running_engines[bid] = proc
            proc.wait()
    except Exception as e:
        with open(log_path, "a") as f:
            f.write(f"\n[!] VIRTUALIZATION ERROR: {str(e)}")

# --- PREMIUM INTERFACE ---
UI_LAYOUT = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ name }}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;500;700&display=swap');
        body { background: #010206; color: #e2e8f0; font-family: 'Space Grotesk', sans-serif; }
        .glass-card { background: #0a0c14; border: 1px solid #1e293b; border-radius: 24px; }
        .terminal-box { background: #000; color: #38bdf8; font-family: 'Consolas', monospace; height: 450px; overflow-y: auto; position: relative; border: 1px solid #111; }
        .status-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
        .lock-btn-active { background: #2563eb !important; color: white !important; box-shadow: 0 0 20px rgba(37, 99, 235, 0.4); }
        input[type="password"]::placeholder { color: transparent; }
    </style>
</head>
<body class="p-4 lg:p-12">
    <div class="max-w-7xl mx-auto">
        {% if not authed %}
        <!-- AUTH SCREEN -->
        <div class="flex flex-col items-center justify-center min-h-[85vh]">
            <div class="glass-card p-12 w-full max-w-md text-center shadow-[0_0_50px_rgba(37,99,235,0.1)] border-t-2 border-blue-600">
                <div class="mb-8">
                    <h1 class="text-2xl font-bold uppercase italic tracking-tighter text-white">{{ name }}</h1>
                    <p class="text-[9px] text-zinc-500 font-bold tracking-[0.4em] mt-2">SECURE GATEWAY</p>
                </div>
                <form method="POST" action="/login">
                    <input type="password" name="key" class="w-full bg-black border border-zinc-800 p-5 rounded-2xl text-center mb-6 focus:border-blue-500 outline-none text-white tracking-[0.8em] font-mono shadow-inner">
                    <button class="w-full bg-blue-600 hover:bg-blue-500 p-5 rounded-2xl font-bold text-xs uppercase tracking-widest transition-all transform hover:scale-[1.02]">Access Control</button>
                </form>
            </div>
        </div>
        {% else %}
        <!-- MAIN DASHBOARD -->
        <div class="flex flex-col lg:flex-row justify-between items-center mb-12 gap-8">
            <div class="flex items-center gap-5">
                <div class="w-14 h-14 bg-blue-600 flex items-center justify-center rounded-2xl shadow-xl shadow-blue-900/40">
                    <i class="fa-solid fa-microchip text-2xl text-white"></i>
                </div>
                <div>
                    <h1 class="text-3xl font-bold italic uppercase tracking-tighter text-white">{{ name }}</h1>
                    <div class="flex items-center gap-2">
                        <span class="status-dot bg-green-500 animate-pulse"></span>
                        <span class="text-[10px] font-bold text-zinc-500 uppercase tracking-widest">Ghost Encryption: Enabled</span>
                    </div>
                </div>
            </div>
            <a href="/logout" class="bg-red-500/10 text-red-500 px-8 py-3 rounded-full text-[10px] font-bold border border-red-500/20 hover:bg-red-600 hover:text-white transition-all">TERMINATE SESSION</a>
        </div>

        <div class="grid lg:grid-cols-12 gap-10">
            <!-- LEFT PANEL -->
            <div class="lg:col-span-4 space-y-8">
                <div class="glass-card p-8">
                    <h3 class="text-[11px] font-bold text-blue-400 mb-6 uppercase tracking-widest">Deploy Virtual Instance</h3>
                    <form id="uF" class="space-y-6">
                        <label class="block border-2 border-dashed border-zinc-800 p-10 rounded-3xl text-center hover:bg-zinc-900/50 cursor-pointer transition-all group border-blue-500/10">
                            <input type="file" name="bot_file" id="fI" class="hidden" required>
                            <i class="fa-solid fa-cloud-arrow-up text-3xl text-zinc-700 group-hover:text-blue-500 mb-4 transition-colors"></i>
                            <p id="fL" class="text-[10px] font-bold text-zinc-500 uppercase">Drop .py file here</p>
                        </label>
                        <button type="submit" id="sB" class="w-full bg-blue-600 hover:bg-blue-500 py-5 rounded-2xl font-bold text-[10px] uppercase tracking-[0.2em] shadow-lg transition-all">Launch Engine</button>
                    </form>
                </div>

                <div class="glass-card p-8 min-h-[350px]">
                    <div class="flex justify-between items-center mb-8">
                        <h3 class="text-[11px] font-bold text-zinc-500 uppercase tracking-widest">Deployment History</h3>
                        <span id="hCount" class="bg-zinc-800 text-[10px] px-3 py-1 rounded-full font-bold">0</span>
                    </div>
                    <div id="hList" class="space-y-4 max-h-[400px] overflow-y-auto pr-2">
                        <!-- History via AJAX -->
                    </div>
                </div>
            </div>

            <!-- TERMINAL PANEL -->
            <div class="lg:col-span-8">
                <div id="conBox" class="hidden glass-card p-8 border-blue-500/20 shadow-2xl">
                    <div class="flex justify-between items-center mb-6">
                        <div class="flex items-center gap-3">
                            <div class="w-2 h-2 bg-blue-500 rounded-full animate-ping"></div>
                            <span class="text-[11px] font-bold text-blue-400 uppercase italic">Virtual Console Stream <i class="fa-solid fa-chevron-right mx-2 text-[8px]"></i> <span id="curID" class="text-white">...</span></span>
                        </div>
                        <div class="flex gap-3">
                            <button id="lBtn" onclick="toggleLock()" class="bg-zinc-900 border border-zinc-800 px-5 py-2.5 rounded-xl text-[10px] font-bold uppercase transition-all flex items-center gap-2">
                                <i class="fa-solid fa-lock-open"></i> <span>Scroll Lock</span>
                            </button>
                            <button onclick="document.getElementById('conBox').classList.add('hidden')" class="text-zinc-600 hover:text-white transition-colors"><i class="fa-solid fa-circle-xmark text-xl"></i></button>
                        </div>
                    </div>
                    <div class="terminal-box rounded-2xl p-6 shadow-inner" id="tw">
                        <div id="to" class="whitespace-pre-wrap leading-relaxed"></div>
                    </div>
                </div>

                <div id="emptyState" class="h-full flex flex-col items-center justify-center opacity-10 py-48">
                    <i class="fa-solid fa-shield-virus text-8xl mb-6"></i>
                    <p class="text-xs font-bold uppercase tracking-[0.8em]">System Standby</p>
                </div>
            </div>
        </div>
        {% endif %}
    </div>

    <script>
        let isLocked = false;
        function toggleLock() {
            isLocked = !isLocked;
            const b = document.getElementById('lBtn');
            b.classList.toggle('lock-btn-active', isLocked);
            b.querySelector('span').innerText = isLocked ? 'Locked' : 'Scroll Lock';
            b.querySelector('i').className = isLocked ? 'fa-solid fa-lock' : 'fa-solid fa-lock-open';
        }

        async function loadHistory() {
            const r = await fetch('/get_history');
            const d = await r.json();
            const l = document.getElementById('hList');
            if(!l) return;
            document.getElementById('hCount').innerText = d.list.length;
            l.innerHTML = d.list.length ? d.list.map(b => `
                <div class="bg-black/40 border border-zinc-800/50 p-5 rounded-2xl flex justify-between items-center group hover:border-blue-500/30 transition-all cursor-pointer" onclick="viewLog('${b.id}')">
                    <div class="overflow-hidden">
                        <p class="text-[11px] font-bold text-white italic truncate uppercase mb-1">${b.name}</p>
                        <p class="text-[9px] font-bold text-zinc-600 uppercase tracking-tighter">${b.time}</p>
                    </div>
                    <div class="flex gap-4 opacity-40 group-hover:opacity-100 transition-all">
                        <button class="text-blue-500"><i class="fa-solid fa-terminal"></i></button>
                        <button onclick="event.stopPropagation(); terminate('${b.id}')" class="text-red-500"><i class="fa-solid fa-trash-can"></i></button>
                    </div>
                </div>
            `).join('') : '<div class="text-center py-10 opacity-20 text-[10px] font-bold uppercase tracking-widest">Storage Clean</div>';
        }

        if(document.getElementById('uF')) {
            document.getElementById('fI').onchange = (e) => { 
                if(e.target.files[0]) document.getElementById('fL').innerText = e.target.files[0].name; 
            };
            document.getElementById('uF').onsubmit = async (e) => {
                e.preventDefault();
                const b = document.getElementById('sB');
                b.innerText = "CRYPTO-BOOTING..."; b.disabled = true;
                await fetch('/deploy', { method: 'POST', body: new FormData(e.target) });
                location.reload();
            };
        }

        let p;
        async function viewLog(id) {
            clearInterval(p);
            document.getElementById('conBox').classList.remove('hidden');
            document.getElementById('emptyState').classList.add('hidden');
            document.getElementById('curID').innerText = id;
            document.getElementById('conBox').scrollIntoView({ behavior: 'smooth' });
            
            const up = async () => {
                const r = await fetch('/fetch_logs/'+id);
                const d = await r.json();
                const out = document.getElementById('to');
                const wrap = document.getElementById('tw');
                out.innerText = d.data || "Awaiting virtualization output...";
                if(!isLocked) { wrap.scrollTop = wrap.scrollHeight; }
            };
            up(); p = setInterval(up, 2000);
        }

        async function terminate(id) { if(confirm("Permanently wipe instance?")) { await fetch('/terminate/'+id); loadHistory(); } }
        loadHistory();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(UI_LAYOUT, authed=session.get('rs_auth')==True, name=APP_NAME)

@app.route('/login', methods=['POST'])
def login():
    if request.form.get('key') == ACCESS_KEY:
        session['rs_auth'] = True
    return index()

@app.route('/logout')
def logout():
    session.clear()
    return index()

@app.route('/deploy', methods=['POST'])
def deploy():
    if not session.get('rs_auth'): return jsonify({"e":1})
    f = request.files.get('bot_file')
    bid = str(uuid.uuid4())[:8]
    # SAVE IN VIRTUAL TMP SPACE (OUTSIDE ROOT)
    path = os.path.join(VAULT_DIR, f"{bid}_{f.filename}")
    f.save(path)
    log_p = os.path.join(LOG_DIR, f"{bid}.log")
    
    db = sqlite3.connect(DB_PATH)
    db.execute("CREATE TABLE IF NOT EXISTS history (id TEXT, name TEXT, path TEXT, time TEXT)")
    db.execute("INSERT INTO history VALUES (?, ?, ?, ?)", (bid, f.filename, path, datetime.now().strftime('%H:%M:%S')))
    db.commit(); db.close()
    
    threading.Thread(target=run_ghost_engine, args=(bid, path, log_p)).start()
    return jsonify({"s":"ok"})

@app.route('/get_history')
def get_history():
    if not session.get('rs_auth'): return jsonify({"list":[]})
    db = sqlite3.connect(DB_PATH)
    db.execute("CREATE TABLE IF NOT EXISTS history (id TEXT, name TEXT, path TEXT, time TEXT)")
    c = db.cursor(); c.execute("SELECT id, name, time FROM history ORDER BY rowid DESC"); rows = c.fetchall(); db.close()
    return jsonify({"list": [{"id": r[0], "name": r[1], "time": r[2]} for r in rows]})

@app.route('/fetch_logs/<bid>')
def fetch_logs(bid):
    p = os.path.join(LOG_DIR, f"{bid}.log")
    if os.path.exists(p):
        with open(p, 'r') as f: return jsonify({"data": f.read()})
    return jsonify({"data": "Ghost link established. Waiting for stream..."})

@app.route('/terminate/<bid>')
def terminate(bid):
    if not session.get('rs_auth'): return jsonify({"e":1})
    if bid in running_engines:
        running_engines[bid].kill()
        del running_engines[bid]
    db = sqlite3.connect(DB_PATH)
    c = db.cursor(); c.execute("SELECT path FROM history WHERE id=?", (bid,))
    res = c.fetchone()
    if res:
        try: os.remove(res[0])
        except: pass
        try: os.remove(os.path.join(LOG_DIR, f"{bid}.log"))
        except: pass
        db.execute("DELETE FROM history WHERE id=?", (bid,))
        db.commit()
    db.close()
    return jsonify({"s":"ok"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))