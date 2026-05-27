import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Blueprint, request, jsonify
import json
import time
import threading
from datetime import datetime
from services.scanner_service import simulate_port_scan
from services.risk_engine import calculate_risk_score
from models.database import get_connection, log_audit

scan_bp = Blueprint('scan', __name__)

# In-memory scan progress tracker
scan_progress = {}


@scan_bp.route('/api/scan', methods=['POST'])
def run_scan():
    data = request.get_json()
    target = data.get('target', '').strip()
    port_range = data.get('port_range', '1-1000')
    scan_type = data.get('scan_type', 'standard')

    if not target:
        return jsonify({"error": "Target is required"}), 400

    # Validate target (only localhost/test targets allowed)
    allowed_targets = [
        'localhost', '127.0.0.1', '10.', '192.168.', '172.',
        'testphp.vulnweb.com', 'demo.testfire.net', 'zero.webappsecurity.com',
        'hack.me', 'hackthebox.eu', 'tryhackme.com'
    ]
    is_safe = any(target.startswith(t) or target == t for t in allowed_targets)
    if not is_safe:
        # Still simulate but warn
        pass

    scan_id = f"scan_{int(time.time() * 1000)}"
    scan_progress[scan_id] = {"status": "running", "progress": 0}

    # Run scan
    result = simulate_port_scan(target, port_range)
    result['scan_id'] = scan_id
    result['scan_type'] = scan_type
    result['timestamp'] = datetime.now().isoformat()

    # Save to DB
    conn = get_connection()
    cursor = conn.execute(
        """INSERT INTO scans (target, port_range, status, risk_score, open_ports, vulnerabilities, os_guess, completed_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            target, port_range, 'completed',
            result['risk_score'],
            json.dumps(result['open_ports']),
            json.dumps(result['vulnerabilities']),
            json.dumps(result.get('os_detection', {})),
            datetime.now().isoformat()
        )
    )
    result['db_id'] = cursor.lastrowid
    conn.commit()
    conn.close()

    # Audit log
    log_audit(
        f"Port scan completed on {target}",
        "RECON",
        f"Found {len(result['open_ports'])} open ports | Risk: {result['risk_score']} ({result['severity']})",
        "WARNING" if result['risk_score'] >= 7 else "INFO"
    )

    scan_progress[scan_id] = {"status": "complete", "progress": 100}
    return jsonify(result)


@scan_bp.route('/api/scan/history', methods=['GET'])
def scan_history():
    conn = get_connection()
    scans = conn.execute(
        "SELECT id, target, port_range, status, risk_score, created_at FROM scans ORDER BY created_at DESC LIMIT 20"
    ).fetchall()
    conn.close()
    return jsonify([dict(s) for s in scans])


@scan_bp.route('/api/scan/<int:scan_id>', methods=['GET'])
def get_scan(scan_id):
    conn = get_connection()
    scan = conn.execute("SELECT * FROM scans WHERE id = ?", (scan_id,)).fetchone()
    conn.close()
    if not scan:
        return jsonify({"error": "Scan not found"}), 404
    d = dict(scan)
    for k in ['open_ports', 'vulnerabilities', 'os_guess']:
        try:
            d[k] = json.loads(d[k]) if d[k] else []
        except:
            pass
    return jsonify(d)
