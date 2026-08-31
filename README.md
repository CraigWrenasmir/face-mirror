# Face Mirror

A prototype kit for a **social-signals wearable** — a camera + tiny display that tells you
how a face might be reading to others (*calm and open*, *tense / guarded*, *playful and social*…).

Live site: **https://craigwrenasmir.github.io/face-mirror/**

- `docs/` — the public site (GitHub Pages)
  - `index.html` — the idea, the pipeline, a roadmap
  - `mirror.html` — live browser demo: MediaPipe face landmarks → hand-written rules → hedged label, with a glasses-HUD preview and an optional Claude vision mode (shared rate-limited server, or your own key)
  - `learn.html` — a learning path: PyTorch, MediaPipe, ESP32 glasses, datasets, the science and the critiques
- `server.py` + `local/` — the original desktop prototype: Flask + webcam → `claude -p` (needs the Claude Code CLI on a Max plan). `./run.sh` then open http://localhost:8060

## Hack points

- **Rules** — `docs/mirror.html`, the `LABELS` array. Each label is a scoring function over MediaPipe's 52 blendshapes + head pose. Add one, change the weights, watch it live.
- **Prompt** — the `PROMPT` string in `docs/mirror.html` and `server.py`. Same JSON contract in both.
- **HUD** — `drawHUD()` renders a 128×64 monochrome frame, the same size as a small transparent OLED. Port that function to your ESP32 (u8g2) and the label text is all you need to send over BLE/Wi-Fi.

## Framing

Faces don't reliably reveal inner states. Everything here is phrased as *how you might read to others*,
with an alternative reading and a confidence, never as a fact about what someone feels.
See `docs/learn.html` → "Read this before you train anything".
