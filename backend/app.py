import os
import sys
import json
from datetime import datetime

# ── Path setup ───────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from flask import Flask, jsonify, request, send_from_directory, send_file
from flask_cors import CORS

from models.database import init_db, log_audit
from routes.scan import scan_bp
from routes.xss import xss_bp
from routes.fuzzer import fuzzer_bp
from routes.terminal import terminal_bp
from routes.sysinfo import sysinfo_bp
from routes.audit import audit_bp
from services.report_service import export_json, generate_pdf_report

# ── App setup ─────────────────────────────────────────────────────────────────
app = Flask(
    __name__,
    static_folder=os.path.join(BASE_DIR, '..', 'frontend'),
    static_url_path=''
)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# ── Register blueprints ───────────────────────────────────────────────────────
app.register_blueprint(scan_bp)
app.register_blueprint(xss_bp)
app.register_blueprint(fuzzer_bp)
app.register_blueprint(terminal_bp)
app.register_blueprint(sysinfo_bp)
app.register_blueprint(audit_bp)

# ── Serve frontend ────────────────────────────────────────────────────────────
@app.route('/')
@app.route('/index.html')
def serve_frontend():
    return send_from_directory(app.static_folder, 'index.html')


# ── Export endpoints ──────────────────────────────────────────────────────────
@app.route('/api/export/json')
def export_json_route():
    scan_id = request.args.get('scan_id', type=int)
    data = export_json(scan_id)
    log_audit("Report exported as JSON", "EXPORT", f"Scan ID: {scan_id or 'ALL'}", "INFO")
    return jsonify(data)


@app.route('/api/export/pdf')
def export_pdf_route():
    scan_id = request.args.get('scan_id', type=int)
    pdf_path = generate_pdf_report(scan_id)
    if pdf_path and os.path.exists(pdf_path):
        log_audit("Report exported as PDF", "EXPORT", f"File: {os.path.basename(pdf_path)}", "INFO")
        return send_file(pdf_path, as_attachment=True,
                         download_name=f"cyberlab_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
    return jsonify({"error": "PDF generation failed. Install: pip install reportlab"}), 500


# ── Dashboard stats ───────────────────────────────────────────────────────────
@app.route('/api/dashboard/stats')
def dashboard_stats():
    from models.database import get_connection
    conn = get_connection()

    total_scans = conn.execute("SELECT COUNT(*) FROM scans").fetchone()[0]
    total_vulns = conn.execute("SELECT COUNT(*) FROM xss_tests WHERE vulnerable = 1").fetchone()[0]
    total_paths = conn.execute("SELECT SUM(found_count) FROM fuzz_results").fetchone()[0] or 0
    total_bugs = conn.execute("SELECT COUNT(*) FROM bug_tracker").fetchone()[0]
    critical_count = conn.execute(
        "SELECT COUNT(*) FROM bug_tracker WHERE severity = 'Critical'"
    ).fetchone()[0]
    high_count = conn.execute(
        "SELECT COUNT(*) FROM bug_tracker WHERE severity = 'High'"
    ).fetchone()[0]

    recent_scans = conn.execute(
        "SELECT target, risk_score, created_at FROM scans ORDER BY created_at DESC LIMIT 5"
    ).fetchall()

    audit_by_day = conn.execute(
        """SELECT date(created_at) as day, COUNT(*) as count 
           FROM audit_log 
           GROUP BY day 
           ORDER BY day DESC LIMIT 7"""
    ).fetchall()

    conn.close()

    return jsonify({
        "total_scans": total_scans,
        "total_vulnerabilities": total_vulns,
        "total_paths_found": int(total_paths),
        "total_bugs": total_bugs,
        "critical_count": critical_count,
        "high_count": high_count,
        "recent_scans": [dict(s) for s in recent_scans],
        "activity_by_day": [dict(d) for d in audit_by_day],
        "risk_distribution": {
            "Critical": critical_count,
            "High": high_count,
            "Medium": max(0, total_bugs - critical_count - high_count - 1),
            "Low": 1
        }
    })


# ── Health check ──────────────────────────────────────────────────────────────
@app.route('/api/health')
def health():
    return jsonify({
        "status": "operational",
        "version": "1.0.0",
        "platform": "CyberLab Bug Hunting Platform",
        "timestamp": datetime.now().isoformat()
    })


# ── Error handlers ────────────────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error", "detail": str(e)}), 500


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == '__main__':
    if os.environ.get('WERKZEUG_RUN_MAIN') != 'true':
        print("""
  ██████╗██╗   ██╗██████╗ ███████╗██████╗ ██╗      █████╗ ██████╗ 
 ██╔════╝╚██╗ ██╔╝██╔══██╗██╔════╝██╔══██╗██║     ██╔══██╗██╔══██╗
 ██║      ╚████╔╝ ██████╔╝█████╗  ██████╔╝██║     ███████║██████╔╝
 ██║       ╚██╔╝  ██╔══██╗██╔══╝  ██╔══██╗██║     ██╔══██║██╔══██╗
 ╚██████╗   ██║   ██████╔╝███████╗██║  ██║███████╗██║  ██║██████╔╝
  ╚═════╝   ╚═╝   ╚═════╝ ╚══════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═════╝ 
  Bug Hunting & Vulnerability Analysis Platform v1.0
  ─────────────────────────────────────────────────
        """)

        init_db()
        log_audit("CyberLab server started", "SYSTEM", "Platform initialized successfully", "INFO")

        print(f"  [*] Server running at: http://localhost:5000")
        print(f"  [*] Dashboard:         http://localhost:5000/")
        print(f"  [*] API Health:        http://localhost:5000/api/health")
        print(f"  [*] Press Ctrl+C to stop\\n")

    app.run(debug=True, port=5000, host='0.0.0.0', threaded=True)
