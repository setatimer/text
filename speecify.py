
# Speecify Clone - WEB VERSION for Render
# Run locally: pip install flask edge-tts  then  python speecify.py  then open http://127.0.0.1:5000
# On Render: Build: pip install -r requirements.txt  Start: gunicorn speecify:app --bind 0.0.0.0:$PORT
import os, asyncio, secrets
from flask import Flask, request, render_template_string, send_from_directory, redirect

app = Flask(__name__)
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "audio"); os.makedirs(OUT, exist_ok=True)

VOICES = {
    "Jenny - Warm Female (US)": "en-US-JennyNeural",
    "Aria - News Female (US)": "en-US-AriaNeural",
    "Guy - Warm Male (US)": "en-US-GuyNeural",
    "Davis - Deep Male (US)": "en-US-DavisNeural",
    "Sonia - British Female": "en-GB-SoniaNeural",
    "Ryan - British Male": "en-GB-RyanNeural",
    "Natasha - Aussie Female": "en-AU-NatashaNeural",
    "Emma - Emotional": "en-US-EmmaMultilingualNeural",
    "Andrew - Storyteller": "en-US-AndrewMultilingualNeural",
    "Eric - Narrator": "en-US-EricNeural",
}

HTML = """<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Speecify Clone</title>
<style>body{font-family:system-ui;background:#111827;color:#fff;margin:0;padding:18px} .box{background:#1f2937;border:1px solid #374151;border-radius:16px;padding:20px;max-width:700px;margin:0 auto}
textarea,select,input{width:100%;padding:11px;border-radius:10px;border:1px solid #4b5563;background:#111;color:#fff;margin:6px 0;box-sizing:border-box}
button{background:#d7ff3f;border:0;padding:14px;border-radius:12px;font-weight:800;width:100%;cursor:pointer;color:#000;font-size:16px}
a{color:#d7ff3f} .msg{background:#374151;padding:10px;border-radius:10px}</style></head><body>
<div class='box'><h1>🎙️ Speecify Clone</h1><p>Paste text -> Pick voice -> Generate MP3</p>
{% if msg %}<p class='msg'>{{msg}}</p>{% endif %}
{% if audio %}<audio controls src='/audio/{{audio}}' style='width:100%'></audio><p><a href='/audio/{{audio}}' download>⬇️ Download MP3</a></p>{% endif %}
<form method='post' action='/generate'>
<label>Text to read:</label><textarea name='text' rows='8' placeholder='Paste your script here...' required>{{text}}</textarea>
<label>Voice:</label><select name='voice'>{% for label in voices %}<option value='{{label}}' {% if label==sel %}selected{% endif %}>{{label}}</option>{% endfor %}</select>
<label>Speed: <input name='rate' value='+0%' placeholder='+0% / +20% / -10%'></label>
<label>Pitch: <input name='pitch' value='+0Hz' placeholder='+0Hz / +5Hz'></label>
<button>🎙️ Generate MP3</button></form>
<p><small>Same voices as your desktop version. Now works on Render / in browser.</small></p></div></body></html>"""

async def make_tts(text, voice_id, rate, pitch, out):
    import edge_tts
    comm = edge_tts.Communicate(text, voice_id, rate=rate, pitch=pitch)
    await comm.save(out)
    return out

@app.route('/')
def index():
    return render_template_string(HTML, voices=list(VOICES.keys()), sel="Jenny - Warm Female (US)", text="", msg=request.args.get('msg',''), audio=request.args.get('audio',''))
@app.route('/generate', methods=['POST'])
def generate():
    text = (request.form.get('text') or '').strip()
    if not text: return redirect('/?msg=Type some text first')
    label = request.form.get('voice') or "Jenny - Warm Female (US)"
    voice_id = VOICES.get(label, "en-US-JennyNeural")
    rate = request.form.get('rate') or '+0%'
    pitch = request.form.get('pitch') or '+0Hz'
    fname = secrets.token_hex(6) + ".mp3"
    out = os.path.join(OUT, fname)
    try:
        asyncio.run(make_tts(text, voice_id, rate, pitch, out))
    except Exception as e:
        return redirect(f'/?msg=Error: {e}')
    return render_template_string(HTML, voices=list(VOICES.keys()), sel=label, text=text, msg="✅ Generated!", audio=fname)
@app.route('/audio/<name>')
def audio(name): return send_from_directory(OUT, name, as_attachment=False)

if __name__=="__main__":
    port=int(os.environ.get("PORT",5000)); print(f"Speecify web at http://127.0.0.1:{port}"); app.run(host="0.0.0.0", port=port, debug=False)
