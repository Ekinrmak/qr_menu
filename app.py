# -*- coding: utf-8 -*-
import os, uuid
from flask import Flask, request, render_template, url_for, send_from_directory, abort
import qrcode
from werkzeug.utils import secure_filename

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB
UPLOAD_FOLDER = os.environ.get("UPLOAD_DIR", os.path.join(BASE_DIR, "uploads"))
QRCODE_FOLDER = os.path.join(BASE_DIR, "static", "qrcodes")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(QRCODE_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "pdf"}

def is_allowed(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.get("/")
def index():
    return render_template("upload.html")

@app.post("/upload")
def upload():
    if "file" not in request.files:
        return "Dosya bulunamadı", 400
    file = request.files["file"]
    if file.filename == "":
        return "Dosya seçilmedi", 400
    if not is_allowed(file.filename):
        return "Sadece PNG/JPG/GIF/PDF desteklenir", 400

    ext = file.filename.rsplit(".", 1)[1].lower()
    slug = f"{uuid.uuid4().hex}.{ext}"
    safe_name = secure_filename(slug)
    save_path = os.path.join(UPLOAD_FOLDER, safe_name)
    file.save(save_path)

    base_url = os.environ.get("PUBLIC_BASE_URL") or request.host_url.rstrip("/")
    
    menu_url = base_url + url_for("menu_page", slug=safe_name)

    qr_img = qrcode.make(menu_url)
    qr_path = os.path.join(QRCODE_FOLDER, f"{safe_name}.png")
    qr_img.save(qr_path)

    return render_template("show_qr.html", menu_url=menu_url, qr_filename=f"{safe_name}.png")

@app.get("/menu/<slug>")
def menu_page(slug: str):
    file_path = os.path.join(UPLOAD_FOLDER, slug)
    if not os.path.isfile(file_path):
        abort(404)
    return render_template("menu.html", filename=slug)

@app.get("/file/<filename>")
def serve_file(filename: str):
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=False)

@app.get("/static/qrcodes/<filename>")
def serve_qr(filename: str):
    return send_from_directory(QRCODE_FOLDER, filename, as_attachment=False)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)


