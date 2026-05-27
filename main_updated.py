import sys
import os
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from flask import Flask, request, jsonify, session, redirect, url_for
from utils.nlp_processing import generate_response
from config import OPENAI_API_KEY
from security_check import evaluate_biometric_status
import logging
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    app = Flask(__name__, static_folder='static', static_url_path='')

    # Use environment variable for secret key in production
    app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

    @app.route('/')
    def index():
        if not session.get('authenticated'):
            return redirect(url_for('login'))
        # After login, redirect to privacy check page
        return redirect(url_for('privacy_check'))

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        from flask import request, render_template_string
        if request.method == 'POST':
            user_id = request.form.get('user_id', '')
            password = request.form.get('password', '')
            if user_id == "utsav057" and password == "voiceassistant123":
                session['authenticated'] = True
                return redirect(url_for('biometric_mfa'))
            else:
                return render_template_string(LOGIN_PAGE, error="Invalid user ID or password")
        return render_template_string(LOGIN_PAGE, error=None)

    @app.route('/biometric_mfa')
    def biometric_mfa():
        if not session.get('authenticated'):
            return redirect(url_for('login'))
        # Enforce biometric authentication before proceeding
        if not session.get('biometric_authenticated'):
            return app.send_static_file('biometric_mfa.html')
        return redirect(url_for('privacy_check'))

    @app.route('/privacy_check', methods=['GET', 'POST'])
    def privacy_check():
        from flask import request, render_template
        if not session.get('authenticated'):
            return redirect(url_for('login'))
        if not session.get('biometric_authenticated'):
            return redirect(url_for('biometric_mfa'))
        if request.method == 'POST':
            # Simulate privacy checks passed
            session['privacy_passed'] = True
            return redirect(url_for('profile'))
        return app.send_static_file('privacy_check.html')

    @app.route('/profile', methods=['GET', 'POST'])
    def profile():
        from flask import request, render_template
        if not session.get('authenticated'):
            return redirect(url_for('login'))
        if request.method == 'POST':
            # Save user profile details in session for simplicity
            session['user_name'] = request.form.get('name')
            session['user_email'] = request.form.get('email')
            session['user_phone'] = request.form.get('phone')
            return redirect(url_for('choose_mode'))
        return app.send_static_file('profile.html')

    @app.route('/choose_mode', methods=['GET', 'POST'])
    def choose_mode():
        from flask import request
        if not session.get('authenticated') or not session.get('privacy_passed'):
            return redirect(url_for('login'))
        if request.method == 'POST':
            mode = request.form.get('mode')
            session['mode'] = mode
            if mode == 'chat':
                return redirect(url_for('chat'))
            elif mode == 'talk':
                return redirect(url_for('talk'))
        return app.send_static_file('choose_mode.html')

    @app.route('/chat')
    def chat():
        if not session.get('authenticated') or not session.get('privacy_passed') or session.get('mode') != 'chat':
            return redirect(url_for('login'))
        return app.send_static_file('chat.html')

    @app.route('/talk')
    def talk():
        if not session.get('authenticated') or not session.get('privacy_passed') or session.get('mode') != 'talk':
            return redirect(url_for('login'))
        return app.send_static_file('talk.html')

    @app.route('/logout')
    def logout():
        session.clear()
        return redirect(url_for('login'))

    @app.route('/api/message', methods=['POST'])
    def message():
        # Temporarily disable authentication for testing
        # if not session.get('authenticated'):
        #     return jsonify({'response': 'Unauthorized', 'explanation': 'User not authenticated'}), 401
        data = request.get_json()
        user_text = data.get('text', '')
        result = generate_response(user_text)
        return jsonify(result)

    @app.route('/api/biometric_mfa/face', methods=['POST'])
    def api_biometric_face():
        if not session.get('authenticated'):
            return jsonify({'success': False, 'message': 'User not authenticated'}), 401
        data = request.get_json()
        face = data.get('face')
        if not face:
            return jsonify({'success': False, 'message': 'Missing face data'}), 400

        samples_file = 'biometric_samples.json'
        if os.path.exists(samples_file):
            with open(samples_file, 'r') as f:
                stored_samples = json.load(f)
        else:
            stored_samples = {}

        user_id = 'default'

        if user_id not in stored_samples or not stored_samples[user_id].get('face'):
            # Register face
            stored_samples.setdefault(user_id, {})['face'] = face
            with open(samples_file, 'w') as f:
                json.dump(stored_samples, f)
            session['biometric_authenticated'] = True
            return jsonify({'success': True, 'message': 'Face registered and authenticated'})
        else:
            # Authenticate face
            if face == stored_samples[user_id].get('face'):
                session['biometric_authenticated'] = True
                return jsonify({'success': True, 'message': 'Face authentication successful'})
            else:
                return jsonify({'success': False, 'message': 'Face authentication failed'}), 403

    @app.route('/api/biometric_mfa/fingerprint', methods=['POST'])
    def api_biometric_fingerprint():
        if not session.get('authenticated'):
            return jsonify({'success': False, 'message': 'User not authenticated'}), 401
        data = request.get_json()
        fingerprint = data.get('fingerprint')
        if not fingerprint:
            return jsonify({'success': False, 'message': 'Missing fingerprint data'}), 400

        samples_file = 'biometric_samples.json'
        if os.path.exists(samples_file):
            with open(samples_file, 'r') as f:
                stored_samples = json.load(f)
        else:
            stored_samples = {}

        user_id = 'default'

        if user_id not in stored_samples or not stored_samples[user_id].get('fingerprint'):
            # Register fingerprint
            stored_samples.setdefault(user_id, {})['fingerprint'] = fingerprint
            with open(samples_file, 'w') as f:
                json.dump(stored_samples, f)
            session['biometric_authenticated'] = True
            return jsonify({'success': True, 'message': 'Fingerprint registered and authenticated'})
        else:
            # Authenticate fingerprint
            if fingerprint == stored_samples[user_id].get('fingerprint'):
                session['biometric_authenticated'] = True
                return jsonify({'success': True, 'message': 'Fingerprint authentication successful'})
            else:
                return jsonify({'success': False, 'message': 'Fingerprint authentication failed'}), 403

    @app.route('/api/biometric_mfa/retina', methods=['POST'])
    def api_biometric_retina():
        if not session.get('authenticated'):
            return jsonify({'success': False, 'message': 'User not authenticated'}), 401
        data = request.get_json()
        retina = data.get('retina')
        if not retina:
            return jsonify({'success': False, 'message': 'Missing retina data'}), 400

        samples_file = 'biometric_samples.json'
        if os.path.exists(samples_file):
            with open(samples_file, 'r') as f:
                stored_samples = json.load(f)
        else:
            stored_samples = {}

        user_id = 'default'

        if user_id not in stored_samples or not stored_samples[user_id].get('retina'):
            # Register retina
            stored_samples.setdefault(user_id, {})['retina'] = retina
            with open(samples_file, 'w') as f:
                json.dump(stored_samples, f)
            session['biometric_authenticated'] = True
            return jsonify({'success': True, 'message': 'Retina registered and authenticated'})
        else:
            # Authenticate retina
            if retina == stored_samples[user_id].get('retina'):
                session['biometric_authenticated'] = True
                return jsonify({'success': True, 'message': 'Retina authentication successful'})
            else:
                return jsonify({'success': False, 'message': 'Retina authentication failed'}), 403

    return app

LOGIN_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <title>Login</title>
</head>
<body>
    <h2>Login</h2>
    {% if error %}
    <p style="color:red;">{{ error }}</p>
    {% endif %}
    <form method="post">
        <label>User ID: <input type="text" name="user_id" required /></label><br/>
        <label>Password: <input type="password" name="password" required /></label><br/>
        <button type="submit">Login</button>
    </form>
</body>
</html>
"""

if __name__ == "__main__":
    # For production deployment, always run the web server
    app = create_app()

    # Get port from environment variable (for Heroku, Railway, etc.)
    port = int(os.environ.get('PORT', 5000))

    # Run the app
    app.run(host='0.0.0.0', port=port, debug=False)
