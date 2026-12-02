
# Spine - WEB VERSION for Render - gTTS version (no Microsoft block)
import os, secrets
from flask import Flask, request, render_template_string, send_from_directory, redirect
app = Flask(__name__)
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "audio"); os.makedirs(OUT, exist_ok=True)
VOICES = {
    "Jenny - US Female": ("en", "com"),
    "Guy - US Male (US accent)": ("en", "us"),
    "Sonia - British Female": ("en", "co.uk"),
    "Ryan - British Male": ("en", "co.uk"),
    "Natasha - Aussie Female": ("en", "com.au"),
    "Emma - US Female 2": ("en", "ca"),
    "Andrew - US Storyteller": ("en", "us"),
    "Eric - US Narrator": ("en", "com"),
}
HTML = """<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Spine - Text to Voice</title>
<style>body{font-family:system-ui;background:#111827;color:#fff;margin:0;padding:18px} .box{background:#1f2937;border:1px solid #374151;border-radius:16px;padding:20px;max-width:700px;margin:0 auto}
textarea,select,input{width:100%;padding:11px;border-radius:10px;border:1px solid #4b5563;background:#111;color:#fff;margin:6px 0;box-sizing:border-box}
button{background:#d7ff3f;border:0;padding:14px;border-radius:12px;font-weight:800;width:100%;cursor:pointer;color:#000;font-size:16px}
a{color:#d7ff3f} .msg{background:#374151;padding:10px;border-radius:10px}</style></head><body>
<div class='box'><h1>🎙️ Spine</h1><p>Paste text -> Pick voice -> Generate MP3</p>
{% if msg %}<p class='msg'>{{msg}}</p>{% endif %}
{% if audio %}<audio controls src='/audio/{{audio}}' style='width:100%'></audio><p><a href='/audio/{{audio}}' download>⬇️ Download MP3</a></p>{% endif %}
<form method='post' action='/generate'>
<label>Text to read:</label><textarea name='text' rows='8' placeholder='Paste your script here...' required>{{text}}</textarea>
<label>Voice:</label><select name='voice'>{% for label in voices %}<option value='{{label}}' {% if label==sel %}selected{% endif %}>{{label}}</option>{% endfor %}</select>
<button>🎙️ Generate MP3</button></form>
<p><small>Works on Render - uses Google TTS, no Microsoft block.</small></p></div></body></html>"""
@app.route('/')
def index(): return render_template_string(HTML, voices=list(VOICES.keys()), sel="Jenny - US Female", text="", msg=request.args.get('msg',''), audio=request.args.get('audio',''))
@app.route('/generate', methods=['POST'])
def generate():
    text=(request.form.get('text') or '').strip()
    if not text: return redirect('/?msg=Type some text first')
    label=request.form.get('voice') or "Jenny - US Female"
    lang, tld = VOICES.get(label, ("en","com"))
    fname=secrets.token_hex(6)+".mp3"; out=os.path.join(OUT, fname)
    try:
        from gtts import gTTS
        gTTS(text=text, lang=lang, tld=tld, slow=False).save(out)
    except Exception as e: return redirect(f'/?msg=Error: {e}')
    return render_template_string(HTML, voices=list(VOICES.keys()), sel=label, text=text, msg="✅ Generated!", audio=fname)
@app.route('/audio/<name>')
def audio(name): return send_from_directory(OUT, name, as_attachment=False)
if __name__=="__main__":
    port=int(os.environ.get("PORT",5000)); app.run(host="0.0.0.0", port=port)
