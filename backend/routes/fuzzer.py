import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Blueprint, request, jsonify
import json
from datetime import datetime
from services.fuzzer_service import simulate_fuzzing
from models.database import get_connection, log_audit

fuzzer_bp = Blueprint('fuzzer', __name__)


@fuzzer_bp.route('/api/fuzzer', methods=['POST'])
def run_fuzzer():
    data = request.get_json()
    target = data.get('target', '').strip()
    wordlist_type = data.get('wordlist_type', 'common')
    extensions = data.get('extensions', ['.php', '.html', '.txt'])

    if not target:
        return jsonify({"error": "Target URL is required"}), 400

    result = simulate_fuzzing(target, wordlist_type, extensions)
    result['timestamp'] = datetime.now().isoformat()

    # Save to DB
    conn = get_connection()
    conn.execute(
        "INSERT INTO fuzz_results (target, discovered_paths, total_requests, found_count) VALUES (?, ?, ?, ?)",
        (target, json.dumps(result['discovered_paths']),
         result['total_requests'], result['found_count'])
    )
    conn.commit()
    conn.close()

    # Audit
    critical_finds = [p for p in result['discovered_paths'] if p['risk'] in ['Critical', 'High']]
    log_audit(
        f"Directory fuzzing on {target}",
        "FUZZER",
        f"{result['found_count']} paths found | {len(critical_finds)} high-risk | {result['total_requests']} requests",
        "WARNING" if critical_finds else "INFO"
    )

    return jsonify(result)


@fuzzer_bp.route('/api/fuzzer/wordlists', methods=['GET'])
def get_wordlists():
    return jsonify([
        {"id": "common", "name": "Common (30 words)", "count": 30, "description": "Most common web paths"},
        {"id": "extended", "name": "Extended (60 words)", "count": 60, "description": "Extended path dictionary"},
        {"id": "full", "name": "Full Dictionary", "count": 120, "description": "Complete wordlist"},
        {"id": "web", "name": "Web App Focused", "count": 15, "description": "Web app specific paths"},
        {"id": "backup", "name": "Backup Files", "count": 10, "description": "Backup and temp files only"},
    ])
