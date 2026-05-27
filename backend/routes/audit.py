import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Blueprint, request, jsonify
from datetime import datetime
from models.database import get_connection

audit_bp = Blueprint('audit', __name__)


@audit_bp.route('/api/audit', methods=['GET'])
def get_audit_log():
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 50))
    module = request.args.get('module')
    severity = request.args.get('severity')
    offset = (page - 1) * per_page

    conn = get_connection()

    # Build query
    conditions = []
    params = []
    if module:
        conditions.append("module = ?")
        params.append(module)
    if severity:
        conditions.append("severity = ?")
        params.append(severity)

    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    query = f"SELECT * FROM audit_log {where} ORDER BY created_at DESC LIMIT ? OFFSET ?"
    params.extend([per_page, offset])

    logs = conn.execute(query, params).fetchall()
    total = conn.execute(f"SELECT COUNT(*) FROM audit_log {where}", params[:-2]).fetchone()[0]
    conn.close()

    return jsonify({
        "logs": [dict(l) for l in logs],
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page
    })


@audit_bp.route('/api/audit', methods=['POST'])
def add_audit_log():
    data = request.get_json()
    action = data.get('action', '')
    module = data.get('module', 'MANUAL')
    details = data.get('details', '')
    severity = data.get('severity', 'INFO')

    if not action:
        return jsonify({"error": "Action is required"}), 400

    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO audit_log (action, module, details, severity) VALUES (?, ?, ?, ?)",
        (action, module, details, severity)
    )
    conn.commit()
    new_id = cursor.lastrowid
    log = conn.execute("SELECT * FROM audit_log WHERE id = ?", (new_id,)).fetchone()
    conn.close()

    return jsonify(dict(log)), 201


@audit_bp.route('/api/audit/clear', methods=['DELETE'])
def clear_audit_log():
    conn = get_connection()
    conn.execute("DELETE FROM audit_log")
    conn.commit()
    conn.close()
    return jsonify({"message": "Audit log cleared"})


@audit_bp.route('/api/audit/stats', methods=['GET'])
def audit_stats():
    conn = get_connection()
    total = conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0]
    by_severity = conn.execute(
        "SELECT severity, COUNT(*) as count FROM audit_log GROUP BY severity"
    ).fetchall()
    by_module = conn.execute(
        "SELECT module, COUNT(*) as count FROM audit_log GROUP BY module ORDER BY count DESC LIMIT 5"
    ).fetchall()
    recent = conn.execute(
        "SELECT * FROM audit_log ORDER BY created_at DESC LIMIT 5"
    ).fetchall()
    conn.close()

    return jsonify({
        "total": total,
        "by_severity": {row['severity']: row['count'] for row in by_severity},
        "by_module": [dict(r) for r in by_module],
        "recent": [dict(r) for r in recent]
    })


# ── Bug Tracker ───────────────────────────────────────────────────────────────

@audit_bp.route('/api/bugs', methods=['GET'])
def get_bugs():
    status = request.args.get('status')
    conn = get_connection()
    if status:
        bugs = conn.execute(
            "SELECT * FROM bug_tracker WHERE status = ? ORDER BY created_at DESC", (status,)
        ).fetchall()
    else:
        bugs = conn.execute(
            "SELECT * FROM bug_tracker ORDER BY created_at DESC"
        ).fetchall()
    conn.close()
    return jsonify([dict(b) for b in bugs])


@audit_bp.route('/api/bugs', methods=['POST'])
def add_bug():
    data = request.get_json()
    required = ['target', 'title']
    for f in required:
        if not data.get(f):
            return jsonify({"error": f"{f} is required"}), 400

    conn = get_connection()
    cursor = conn.execute(
        """INSERT INTO bug_tracker (target, title, description, severity, status, cve_ref, reward)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (data['target'], data['title'], data.get('description', ''),
         data.get('severity', 'Medium'), data.get('status', 'pending'),
         data.get('cve_ref'), data.get('reward', 0.0))
    )
    conn.commit()
    bug_id = cursor.lastrowid
    bug = conn.execute("SELECT * FROM bug_tracker WHERE id = ?", (bug_id,)).fetchone()
    conn.close()

    from models.database import log_audit
    log_audit(f"Bug added: {data['title']}", "TRACKER",
              f"Target: {data['target']} | Severity: {data.get('severity', 'Medium')}",
              "WARNING" if data.get('severity') in ['Critical', 'High'] else "INFO")

    return jsonify(dict(bug)), 201


@audit_bp.route('/api/bugs/<int:bug_id>', methods=['PATCH'])
def update_bug(bug_id):
    data = request.get_json()
    conn = get_connection()
    bug = conn.execute("SELECT * FROM bug_tracker WHERE id = ?", (bug_id,)).fetchone()
    if not bug:
        conn.close()
        return jsonify({"error": "Bug not found"}), 404

    status = data.get('status', bug['status'])
    severity = data.get('severity', bug['severity'])
    conn.execute(
        "UPDATE bug_tracker SET status = ?, severity = ?, updated_at = ? WHERE id = ?",
        (status, severity, datetime.now().isoformat(), bug_id)
    )
    conn.commit()
    updated = conn.execute("SELECT * FROM bug_tracker WHERE id = ?", (bug_id,)).fetchone()
    conn.close()
    return jsonify(dict(updated))


@audit_bp.route('/api/bugs/<int:bug_id>', methods=['DELETE'])
def delete_bug(bug_id):
    conn = get_connection()
    conn.execute("DELETE FROM bug_tracker WHERE id = ?", (bug_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Bug deleted"})
