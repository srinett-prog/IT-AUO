from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import requests
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
CORS(app)

CEIPAL_API_KEY  = 'f10390a9b03e7a58669692d8e0993899d15f57f5984d1de7e1'
CEIPAL_EMAIL    = 'it@inteliblue.com'
CEIPAL_PASSWORD = 'BRIrkI@8fi09874512'
CEIPAL_BASE     = 'https://api.ceipal.com/v2'

ceipal_token = None

def get_ceipal_token():
    global ceipal_token
    url = f"{CEIPAL_BASE}/createAuthtoken/"
    res = requests.post(url, json={
        'email':    CEIPAL_EMAIL,
        'password': CEIPAL_PASSWORD,
        'apiKey':   CEIPAL_API_KEY
    }, headers={'Content-Type': 'application/json'}, timeout=15)
    print(f"AUTH status: {res.status_code}, body: {res.text[:300]}")
    if res.status_code == 200 and res.text.strip():
        data = res.json()
        ceipal_token = data.get('access_token')
        return ceipal_token
    return None

def ceipal_get(endpoint, params=None):
    global ceipal_token
    if not ceipal_token:
        get_ceipal_token()
    url = f"{CEIPAL_BASE}/{endpoint}"
    headers = {
        'Authorization': f'Bearer {ceipal_token}',
        'Content-Type': 'application/json'
    }
    res = requests.get(url, headers=headers, params=params, timeout=15)
    print(f"GET {endpoint} status: {res.status_code}, body: {res.text[:300]}")
    if res.status_code == 401:
        get_ceipal_token()
        headers['Authorization'] = f'Bearer {ceipal_token}'
        res = requests.get(url, headers=headers, params=params, timeout=15)
    if res.text.strip():
        return res.json()
    return {}

@app.route('/')
def index():
    return send_from_directory(BASE_DIR, 'index.html')

@app.route('/api/debug')
def debug():
    try:
        url = f"{CEIPAL_BASE}/createAuthtoken/"
        res = requests.post(url, json={
            'email':    CEIPAL_EMAIL,
            'password': CEIPAL_PASSWORD,
            'apiKey':   CEIPAL_API_KEY
        }, headers={'Content-Type': 'application/json'}, timeout=15)
        return jsonify({
            'status_code': res.status_code,
            'response': res.text[:500],
            'content_type': res.headers.get('Content-Type', '')
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/candidates')
def get_candidates():
    try:
        data = ceipal_get('applicants')
        candidates = data.get('data') or data.get('applicants') or (data if isinstance(data, list) else [])
        return jsonify({'success': True, 'candidates': candidates, 'total': len(candidates), 'raw_keys': list(data.keys()) if isinstance(data, dict) else []})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/requisitions')
def get_requisitions():
    try:
        data = ceipal_get('jobPostings')
        jobs = data.get('data') or data.get('results') or []
        return jsonify({'success': True, 'requisitions': jobs})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'service': 'Inteliblue Approval Dashboard'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
