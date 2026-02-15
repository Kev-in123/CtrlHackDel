from flask import Flask, render_template, request, jsonify, send_from_directory, Response
import os
import json

# local imports
from reader import Reader
try:
    from test_elevenlabs import synthesize_text_bytes
except Exception:
    synthesize_text_bytes = None
try:
    from questions import generate_questions_from_lecture
except Exception:
    generate_questions_from_lecture = None

# Get the absolute path to the src directory
base_dir = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(base_dir, 'templates')
static_dir = os.path.join(base_dir, 'static')

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)

# --- Simple CORS support for local development ---
@app.route('/favicon.ico')
def favicon():
    return send_from_directory(os.path.join(app.root_path, 'templates', 'static'),
                               'favicon.png', mimetype='image/png')
    
@app.after_request
def add_cors_headers(response):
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
    payload = request.get_json(silent=True) or {}
    url = payload.get('url')
    if not url:
        return jsonify(success=False, error='Missing url'), 400

    try:
        r = Reader(url)
        # write transcript to src/misc/out.txt
        out_dir = os.path.join(os.path.dirname(__file__), 'misc')
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, 'out.txt')
        r.clean_write()

        # attempt to run question generation if generator is available
        q_path = os.path.join(os.path.dirname(__file__), 'questions.json')
        if generate_questions_from_lecture:
            try:
                # call generator; may raise if API quota exhausted
                generate_questions_from_lecture(out_path, q_path)
            except Exception as ge:
                # don't fail the whole request for generator errors
                print('Question generator error:', ge)

        # load questions if present
        questions = []
        if os.path.exists(q_path):
            try:
                with open(q_path, 'r', encoding='utf-8') as fh:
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

        # try generate questions from this text as well
        q_path = os.path.join(os.path.dirname(__file__), 'questions.json')
        if generate_questions_from_lecture:
            try:
                generate_questions_from_lecture(out_path, q_path)
            except Exception as ge:
                print('Question generator error:', ge)

        questions = []
        if os.path.exists(q_path):
            try:
                with open(q_path, 'r', encoding='utf-8') as fh:
                    qdata = json.load(fh)
                    if isinstance(qdata, dict) and 'questions' in qdata:
                        questions = qdata['questions']
                    elif isinstance(qdata, list):
                        questions = qdata
            except Exception:
                questions = []

        return jsonify(success=True, message='Text saved', questions=questions), 200
    except Exception as e:
        return jsonify(success=False, error=str(e)), 500


@app.route('/api/reader', methods=['POST'])
def api_reader():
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
    return send_from_directory(os.path.dirname(__file__), 'questions.json')


@app.route('/files/out.txt', methods=['GET'])
def serve_out_txt():
    return send_from_directory(os.path.join(os.path.dirname(__file__), 'misc'), 'out.txt')


def run(host: str = '127.0.0.1', port: int = 5000, debug: bool = True):
    app.run(host=host, port=int(port), debug=debug)


@app.route('/api/question/<int:idx>/audio', methods=['GET'])
def question_audio(idx: int):
    # Return synthesized audio for a question index (0-based)
    q_path = os.path.join(os.path.dirname(__file__), 'questions.json')
    if not os.path.exists(q_path):
        return jsonify(success=False, error='questions.json not found'), 404

    try:
        with open(q_path, 'r', encoding='utf-8') as fh:
            qdata = json.load(fh)
            questions = qdata['questions'] if isinstance(qdata, dict) and 'questions' in qdata else (qdata if isinstance(qdata, list) else [])
    except Exception as e:
        return jsonify(success=False, error=f'Failed to load questions: {e}'), 500

    if idx < 0 or idx >= len(questions):
        return jsonify(success=False, error='Question index out of range'), 400

    question_text = questions[idx].get('question') if isinstance(questions[idx], dict) else str(questions[idx])
    if not question_text:
        return jsonify(success=False, error='Question text missing'), 400

    if not synthesize_text_bytes:
        return jsonify(success=False, error='Text-to-speech not available on server'), 500

    try:
        audio_bytes = synthesize_text_bytes(question_text)
        return Response(audio_bytes, mimetype='audio/mpeg')
    except Exception as e:
        return jsonify(success=False, error=f'Error synthesizing audio: {e}'), 500


if __name__ == '__main__':
    run()

