from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json

# local imports
from reader import Reader

# Get the absolute path to the src directory
base_dir = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(base_dir, 'templates')
static_dir = os.path.join(base_dir, 'static')

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)

# --- Simple CORS support for local development ---
# Allows requests from 127.0.0.1 and localhost (use cautiously in production).
@app.after_request
def add_cors_headers(response):
    # Allow any origin for local dev; change to a specific origin in production.
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    return response


@app.route("/")
def index():
    return render_template('home.html')


# --- Minimal API endpoints to support front-end auto-forwarding ---
@app.route('/api/process-youtube', methods=['POST'])
def api_process_youtube():
    """Accepts JSON { "url": "..." }, attempts to fetch transcript via Reader
    and returns a minimal JSON response. This is intentionally light-weight so
    you can connect your own processing pipeline later.
    """
    payload = request.get_json(silent=True) or {}
    url = payload.get('url')
    if not url:
        return jsonify(success=False, error='Missing url'), 400

    try:
        r = Reader(url)
        r.clean_write()  # writes transcript to src/misc/out.txt (existing Reader behaviour)

        # Try to load questions.json if present (optional)
        questions_path = os.path.join(os.path.dirname(__file__), 'questions.json')
        questions = []
        if os.path.exists(questions_path):
            try:
                with open(questions_path, 'r', encoding='utf-8') as fh:
                    qdata = json.load(fh)
                    if isinstance(qdata, dict) and 'questions' in qdata:
                        questions = qdata['questions']
                    elif isinstance(qdata, list):
                        questions = qdata
            except Exception:
                questions = []

        return jsonify(success=True, message='Transcript saved', questions=questions), 200
    except Exception as e:
        return jsonify(success=False, error=str(e)), 500


@app.route('/api/process-text', methods=['POST'])
def api_process_text():
    """Accepts { "text": "..." } and writes to `src/misc/out.txt`. Returns JSON."""
    payload = request.get_json(silent=True) or {}
    text = payload.get('text')
    if not text:
        return jsonify(success=False, error='Missing text'), 400

    try:
        out_dir = os.path.join(os.path.dirname(__file__), 'misc')
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, 'out.txt')
        with open(out_path, 'w', encoding='utf-8') as fh:
            fh.write(text)
        return jsonify(success=True, message='Text saved', questions=[]), 200
    except Exception as e:
        return jsonify(success=False, error=str(e)), 500


@app.route('/api/reader', methods=['POST'])
def api_reader():
    """Thin wrapper that invokes Reader(url).clean_write() and returns status."""
    payload = request.get_json(silent=True) or {}
    url = payload.get('url')
    if not url:
        return jsonify(success=False, error='Missing url'), 400

    try:
        r = Reader(url)
        r.clean_write()
        return jsonify(success=True, message='Reader: transcript saved'), 200
    except Exception as e:
        return jsonify(success=False, error=str(e)), 500


@app.route('/files/questions.json', methods=['GET'])
def serve_questions_json():
    """Serve `src/questions.json` so the front-end can open it via /files/questions.json."""
    return send_from_directory(os.path.dirname(__file__), 'questions.json')


@app.route('/files/out.txt', methods=['GET'])
def serve_out_txt():
    """Serve `src/misc/out.txt` so the front-end can open/download it."""
    return send_from_directory(os.path.join(os.path.dirname(__file__), 'misc'), 'out.txt')


def run(host: str = '127.0.0.1', port: int = 5000, debug: bool = True):
    """Console entrypoint for running the Flask app.

    Example (packaged):
      quizathon            # runs on 127.0.0.1:5000
    """
    app.run(host=host, port=int(port), debug=debug)


if __name__ == '__main__':
    run()
