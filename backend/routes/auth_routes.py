import hmac
import os
from flask import Blueprint, request, jsonify, session

auth_bp = Blueprint('auth', __name__)


def _sanitize(value, max_len=256):
    if not isinstance(value, str):
        return ''
    return value.replace('\x00', '')[:max_len]


@auth_bp.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Invalid request'}), 400

    username = _sanitize(data.get('username', ''))
    password = _sanitize(data.get('password', ''))

    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400

    admin_user = os.environ.get('ADMIN_USERNAME', '')
    admin_pass = os.environ.get('ADMIN_PASSWORD', '')

    # Constant-time comparison — prevents timing-based credential enumeration
    user_ok = hmac.compare_digest(username.encode('utf-8'), admin_user.encode('utf-8'))
    pass_ok = hmac.compare_digest(password.encode('utf-8'), admin_pass.encode('utf-8'))

    if user_ok and pass_ok:
        session.clear()  # Prevent session fixation
        session.permanent = True
        session['authenticated'] = True
        return jsonify({'success': True})

    return jsonify({'error': 'Invalid username or password'}), 401


@auth_bp.route('/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True})


@auth_bp.route('/auth/check', methods=['GET'])
def check():
    if session.get('authenticated'):
        return jsonify({'authenticated': True})
    return jsonify({'authenticated': False}), 401
