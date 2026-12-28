# Author: @suryaprabhaz
from flask import Flask, request, jsonify, render_template, redirect, url_for, session, abort
from werkzeug.utils import secure_filename
import os
import qrcode
import socket
import time
import uuid
import secrets
from datetime import datetime

app = Flask(__name__)
UPLOAD_FOLDER = os.path.join('static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

# Credentials and signed sessions expire when this single-process server restarts.
app.secret_key = secrets.token_bytes(32)
app.config.update(SESSION_COOKIE_SAMESITE="Strict", SESSION_COOKIE_HTTPONLY=True)
PAIR_CODE = secrets.token_hex(6)


@app.before_request
def require_pairing():
    local = request.remote_addr in {"127.0.0.1", "::1"}
    if request.endpoint == "save":
        if not local:
            abort(403)
        return
    if request.endpoint == "pair" or session.get("paired"):
        return
    if request.endpoint == "static" and request.path.startswith("/static/css/"):
        return
    if request.endpoint in {"index", "upload"} and request.method == "GET":
        return redirect(url_for("pair"))
    abort(403)


@app.after_request
def private_response(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.route("/pair", methods=["GET", "POST"])
def pair():
    if request.method == "POST":
        code = request.form.get("code", "").strip().lower()
        if code.isascii() and secrets.compare_digest(code, PAIR_CODE):
            session.clear()
            session["paired"] = True
            return redirect(url_for("index"))
        return render_template("pair.html", failed=True), 403
    return render_template("pair.html", failed=False)


# Global State
text_data = "Welcome to Gesture Drop!"
image_filename = ""
history = []  # List of {text, time}

@app.route('/')
def index():
    return render_template('mobile_view.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    global image_filename
    message = None
    if request.method == 'POST':
        if 'file' not in request.files:
            return render_template('upload.html', message="No file part")
        file = request.files['file']
        if file.filename == '':
            return render_template('upload.html', message="No selected file")
        
        filename = secure_filename(file.filename)
        if not filename:
            return render_template('upload.html', message="Invalid filename")
        ext = os.path.splitext(filename)[1].lower()
        if ext not in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
            return render_template('upload.html', message="Unsupported image type")
        stored_name = f"{uuid.uuid4().hex}{ext}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], stored_name))
        image_filename = stored_name
        message = f"✅ Uploaded: {filename}"
        
    return render_template('upload.html', message=message)

@app.route('/save', methods=['POST'])
def save():
    global text_data, history
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"status": "error", "message": "Invalid JSON"}), 400

    if not isinstance(data.get("text"), str):
        return jsonify({"status": "error", "message": "Expected text"}), 400
    new_text = data["text"].strip()
    if len(new_text) > 10000:
        return jsonify({"status": "error", "message": "Text too long"}), 413
    
    if new_text and new_text != text_data:
        text_data = new_text
        timestamp = datetime.now().strftime("%H:%M:%S")
        history.insert(0, {"text": text_data, "time": timestamp})
        history = history[:5]  # Keep last 5 items
        app.logger.info("Clipboard updated")
        
    return jsonify({"status": "success"})

@app.route('/get', methods=['GET'])
def get():
    return jsonify({
        "text": text_data,
        "image": image_filename
    })

@app.route('/history', methods=['GET'])
def get_history():
    return jsonify({"history": history})

@app.errorhandler(413)
def request_too_large(_error):
    return jsonify({"status": "error", "message": "Upload exceeds 5 MB limit"}), 413


def get_ip_address():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

if __name__ == '__main__':
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)

    ip = get_ip_address()
    port = 5000
    url = f"http://{ip}:{port}"

    print(f"Mobile address: {url}")
    print(f"Pairing code: {PAIR_CODE}")
    print("Trusted local Wi-Fi only. Restart the server to revoke all pairings.")
    qr = qrcode.QRCode(border=2)
    qr.add_data(url)
    qr.print_ascii(invert=True)
    app.run(host="0.0.0.0", port=port, debug=False)
