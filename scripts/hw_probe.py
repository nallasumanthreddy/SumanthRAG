"""Record the hardware + generator speed for the reproducibility log (run on the demo machine).
Requires a running Ollama server with the model pulled:  ollama pull llama3.1:8b-instruct-q4_K_M
"""
import json, os, platform, subprocess, time, urllib.request
model = os.environ.get("MODEL", "llama3.1:8b-instruct-q4_K_M")
info = {"os": platform.platform(), "python": platform.python_version(), "cpu": platform.processor(), "cores": os.cpu_count()}
try:
    import psutil; info["ram_gb"] = round(psutil.virtual_memory().total / 2**30, 1)
except ImportError:
    info["ram_gb"] = "install psutil"
try:
    info["gpu"] = subprocess.check_output(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"]).decode().strip()
except Exception:
    info["gpu"] = "none detected"
body = json.dumps({"model": model, "prompt": "Explain what a graduate catalog is in 100 words.", "stream": False,
                   "options": {"temperature": 0, "seed": 13}}).encode()
try:
    t = time.time(); r = json.load(urllib.request.urlopen(urllib.request.Request(
        os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434") + "/api/generate", body, {"Content-Type": "application/json"}), timeout=600))
    info.update({"model": model, "eval_tokens": r["eval_count"], "tokens_per_sec": round(r["eval_count"] / (r["eval_duration"] / 1e9), 1),
                 "wall_s": round(time.time() - t, 1)})
except Exception as e:
    info["ollama"] = f"not reachable: {e}"
print(json.dumps(info, indent=2))
