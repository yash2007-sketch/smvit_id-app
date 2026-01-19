from flask import Flask, render_template, request, send_file
import qrcode
import os
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import IDCard
from reportlab.pdfgen import canvas

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
QR_FOLDER = "static/qrcodes"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(QR_FOLDER, exist_ok=True)

# ---------------- HOME ----------------
@app.route("/")
def index():
    return render_template("index.html")

# ---------------- FORMS ----------------
@app.route("/student")
def student():
    return render_template("student.html")

@app.route("/faculty")
def faculty():
    return render_template("faculty.html")

@app.route("/visitor")
def visitor():
    return render_template("visitor.html")

# ---------------- GENERATE ID ----------------
@app.route("/generate", methods=["POST"])
def generate():
    role = request.form["role"]
    name = request.form["name"]
    phone = request.form["phone"]
    dept = request.form.get("dept", "")
    gate = request.form["gate"]

    issued_by = "Sir M Visvesvaraya Institute of Technology"
    issue_date = datetime.now().strftime("%d-%m-%Y")
    expiry_date = (datetime.now() + timedelta(days=1)).strftime("%d-%m-%Y")

    uid = role[:1].upper() + datetime.now().strftime("%Y%m%d%H%M%S")

    # ---------- QR DATA ----------
    qr_data = f"""
ID: {uid}
Name: {name}
Role: {role}
Dept: {dept}
Phone: {phone}
Gate: {gate}
Issued By: {issued_by}
Issue Date: {issue_date}
Expiry Date: {expiry_date}
"""

    qr_path = f"{QR_FOLDER}/{uid}.png"
    qrcode.make(qr_data).save(qr_path)

    # ---------- PDF ID ----------
    pdf_path = f"{uid}.pdf"
    c = canvas.Canvas(pdf_path, pagesize=IDCard)

    c.drawImage("static/logo.png", 20, 120, 50, 50, mask="auto")
    c.setFont("Helvetica-Bold", 10)
    c.drawString(80, 150, "SMVIT ID CARD")

    c.setFont("Helvetica", 8)
    c.drawString(20, 110, f"ID: {uid}")
    c.drawString(20, 95, f"Name: {name}")
    c.drawString(20, 80, f"Role: {role}")
    c.drawString(20, 65, f"Dept: {dept}")
    c.drawString(20, 50, f"Phone: {phone}")
    c.drawString(20, 35, f"Gate: {gate}")
    c.drawString(20, 20, f"Expiry: {expiry_date}")

    c.drawImage(qr_path, 130, 20, 50, 50)
    c.save()

    return send_file(pdf_path, as_attachment=True)

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
