#!/usr/bin/env python3
"""Face Mirror — a local prototype that reads the social signals your own face
is sending, using a vision-capable Claude via `claude -p` (keyless, on Max).

Runs entirely on this machine. Frames are written to ./frames/latest.jpg,
handed to Claude via the Read tool, and overwritten on the next snapshot.
"""
import json, os, re, subprocess, sys, time
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory

HERE = Path(__file__).resolve().parent
FRAMES = HERE / "frames"
FRAMES.mkdir(exist_ok=True)
MODEL = os.environ.get("MIRROR_MODEL", "haiku")   # haiku = fast/cheap; sonnet = richer
PORT = int(os.environ.get("PORT", "8060"))

app = Flask(__name__, static_folder=None)

PROMPT = """You are a gentle, hedged "social mirror". Read the image at {path}.
It is a webcam frame of a person who has consented and WANTS feedback on what
signals their own face and posture are sending right now.

Important framing: faces do not reveal inner states reliably. You are describing
how the person might READ to others, not what they truly feel. Use hedged language.
If the image is dark, empty, or there is no clear face, say so.

Reply with ONLY a JSON object, no prose, no code fence:
{{
  "reads_as": "<2-4 word label, e.g. 'calm and open', 'tense / guarded', 'playful and social', 'tired but engaged', 'no face visible'>",
  "confidence": <0-100 integer>,
  "could_also_be": "<an alternative reading, 2-5 words>",
  "signals": [
    {{"cue": "<short cue e.g. 'slight smile'>", "reads": "<what it may read as, 4-8 words>"}},
    ... 3 to 5 items
  ],
  "one_liner": "<one friendly sentence, second person, about how you're coming across>",
  "tip": "<optional tiny, optional adjustment, or empty string>"
}}"""


def ask_claude(prompt: str):
    proc = subprocess.run(
        ["claude", "-p", "--model", MODEL, "--allowedTools", "Read",
         "--output-format", "json"],
        input=prompt, capture_output=True, text=True, timeout=120,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"claude exited {proc.returncode}: {proc.stderr[:400]}")
    try:
        text = json.loads(proc.stdout).get("result", proc.stdout)
    except json.JSONDecodeError:
        text = proc.stdout
    text = text.strip()
    text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
    text = re.sub(r"\n?```$", "", text).strip()
    s, e = text.find("{"), text.rfind("}")
    if s == -1 or e == -1:
        raise ValueError(f"no JSON in reply: {text[:200]}")
    return json.loads(text[s:e + 1])


@app.get("/")
def index():
    return send_from_directory(HERE / "local", "index.html")


@app.post("/api/read")
def read_frame():
    """Body: raw JPEG bytes. Returns Claude's reading."""
    data = request.get_data()
    if not data or len(data) < 1000:
        return jsonify(error="no frame"), 400
    path = FRAMES / "latest.jpg"
    path.write_bytes(data)
    t0 = time.time()
    try:
        result = ask_claude(PROMPT.format(path=path))
    except Exception as e:
        print(f"[read] {e}", file=sys.stderr)
        return jsonify(error=str(e)), 500
    result["seconds"] = round(time.time() - t0, 1)
    result["model"] = MODEL
    return jsonify(result)


if __name__ == "__main__":
    print(f"Face Mirror → http://localhost:{PORT}  (model: {MODEL})")
    app.run(host="127.0.0.1", port=PORT, debug=False, threaded=True)
