import sqlite3
import os
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'cyberlab.db')

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with all required tables."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target TEXT NOT NULL,
            port_range TEXT,
            status TEXT DEFAULT 'pending',
            risk_score REAL DEFAULT 0.0,
            open_ports TEXT,
            vulnerabilities TEXT,
            os_guess TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            completed_at TEXT
        );

        CREATE TABLE IF NOT EXISTS xss_tests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target_url TEXT NOT NULL,
            payload TEXT NOT NULL,
            vulnerable INTEGER DEFAULT 0,
            severity TEXT,
            response_snippet TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS fuzz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target TEXT NOT NULL,
            discovered_paths TEXT,
            total_requests INTEGER DEFAULT 0,
            found_count INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            module TEXT NOT NULL,
            details TEXT,
            severity TEXT DEFAULT 'INFO',
            user_ip TEXT DEFAULT '127.0.0.1',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS bug_tracker (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            severity TEXT DEFAULT 'Medium',
            status TEXT DEFAULT 'pending',
            cve_ref TEXT,
            reward REAL DEFAULT 0.0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
    ''')

    # Seed sample bug tracker entries
    cursor.execute("SELECT COUNT(*) FROM bug_tracker")
    if cursor.fetchone()[0] == 0:
        sample_bugs = [
            ('testphp.vulnweb.com', 'SQL Injection in search parameter', 'The search parameter is vulnerable to blind SQL injection, allowing database enumeration.', 'Critical', 'reported', 'CVE-2021-44228', 500.0),
            ('demo.testfire.net', 'Reflected XSS in login form', 'Username field reflects unsanitized input in error message response.', 'High', 'found', 'CVE-2019-11358', 200.0),
            ('localhost:8080', 'Directory traversal in file download', 'The file download endpoint allows path traversal using ../ sequences.', 'High', 'found', 'CVE-2021-41773', 300.0),
            ('zero.webappsecurity.com', 'Open redirect vulnerability', 'Redirect parameter not validated, allowing phishing via trusted domain.', 'Medium', 'pending', None, 100.0),
            ('hack.me', 'Sensitive data in HTTP headers', 'Server version disclosed in X-Powered-By header exposing attack surface.', 'Low', 'pending', None, 50.0),
        ]
        cursor.executemany(
            "INSERT INTO bug_tracker (target, title, description, severity, status, cve_ref, reward) VALUES (?, ?, ?, ?, ?, ?, ?)",
            sample_bugs
        )

    conn.commit()
    conn.close()
    print(f"[DB] Initialized at {DB_PATH}")

def log_audit(action, module, details="", severity="INFO"):
    """Helper to log audit entries from anywhere."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO audit_log (action, module, details, severity) VALUES (?, ?, ?, ?)",
        (action, module, details, severity)
    )
    conn.commit()
    conn.close()
