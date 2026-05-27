import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Blueprint, Response, jsonify
import psutil
import json
import time
from datetime import datetime, timedelta

sysinfo_bp = Blueprint('sysinfo', __name__)

START_TIME = datetime.now()


def get_system_stats():
    cpu = psutil.cpu_percent(interval=0.1)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    uptime_seconds = (datetime.now() - START_TIME).seconds
    hours, rem = divmod(uptime_seconds, 3600)
    minutes, seconds = divmod(rem, 60)

    net_io = psutil.net_io_counters()

    return {
        "cpu_percent": round(cpu, 1),
        "ram_percent": round(mem.percent, 1),
        "ram_used_gb": round(mem.used / (1024**3), 2),
        "ram_total_gb": round(mem.total / (1024**3), 2),
        "disk_percent": round(disk.percent, 1),
        "disk_used_gb": round(disk.used / (1024**3), 1),
        "disk_total_gb": round(disk.total / (1024**3), 1),
        "uptime": f"{hours:02d}:{minutes:02d}:{seconds:02d}",
        "net_sent_mb": round(net_io.bytes_sent / (1024**2), 1),
        "net_recv_mb": round(net_io.bytes_recv / (1024**2), 1),
        "timestamp": datetime.now().isoformat(),
        "cpu_count": psutil.cpu_count(),
        "platform": "CyberLab Security OS v1.0"
    }


@sysinfo_bp.route('/api/stream/sysinfo')
def stream_sysinfo():
    """Server-Sent Events endpoint for live system stats."""
    def generate():
        while True:
            try:
                stats = get_system_stats()
                yield f"data: {json.dumps(stats)}\n\n"
                time.sleep(2)
            except GeneratorExit:
                break
            except Exception as e:
                yield f"data: {json.dumps({'error': str(e)})}\n\n"
                time.sleep(2)

    return Response(generate(), mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache',
                             'X-Accel-Buffering': 'no',
                             'Access-Control-Allow-Origin': '*'})


@sysinfo_bp.route('/api/sysinfo')
def sysinfo_snapshot():
    """One-shot system stats snapshot."""
    return jsonify(get_system_stats())
