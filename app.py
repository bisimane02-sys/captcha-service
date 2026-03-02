from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from captcha.image import ImageCaptcha
import random
import string
import os

app = Flask(__name__)
CORS(app)

CAPTCHA_TEXT_LENGTH = 6
current_captcha_answer = ""

if not os.path.exists('static'):
    os.makedirs('static')

def generate_random_text():
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choices(chars, k=CAPTCHA_TEXT_LENGTH))

@app.route("/captcha", methods=["GET"])
def get_captcha():
    global current_captcha_answer
    current_captcha_answer = generate_random_text()

    image = ImageCaptcha(width=280, height=90)
    image.write(current_captcha_answer, 'static/captcha.png')

    return jsonify({
        "status": "generated",
        "debug_text": current_captcha_answer
    })

@app.route("/static/<path:filename>")
def serve_static(filename):
    return send_from_directory('static', filename)

@app.route("/verify", methods=["POST"])
def verify_captcha():
    data = request.get_json()

    if not data or "captcha" not in data:
        return jsonify({"error": "Missing 'captcha' key"}), 400

    user_input = data.get("captcha").strip().upper()

    if user_input == current_captcha_answer:
        return jsonify({"status": "verified"})
    return jsonify({"status": "failed"}), 401

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("🚀 Captcha Service Running...")
    app.run(host="0.0.0.0", port=port)