import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Blueprint, request, jsonify
import random
import socket
from datetime import datetime
from models.database import log_audit

terminal_bp = Blueprint('terminal', __name__)

# ── Whitelisted command simulators ──────────────────────────────────────────
COMMAND_REGISTRY = {}

def cmd(name):
    def decorator(fn):
        COMMAND_REGISTRY[name] = fn
        return fn
    return decorator


@cmd('help')
def _help(args):
    return """CyberLab Terminal v1.0 — Available Commands
══════════════════════════════════════════════
  nmap      <target> [options]  — Port scan simulation
  ping      <host>              — Ping host
  whois     <domain>            — WHOIS lookup simulation
  dig       <domain> [type]     — DNS record lookup
  curl      <url>               — HTTP request simulation
  traceroute <host>             — Trace network path
  netstat   [-an]               — Show network connections
  ifconfig  / ipconfig          — Show network interfaces
  ls / dir  [path]              — List directory
  pwd / cd                      — Show current directory
  whoami                        — Show current user
  uname     [-a]                — System information
  history                       — Command history
  clear                         — Clear terminal
  exit / quit                   — Exit session
  help                          — Show this help

⚠  This is a SIMULATION. No real network traffic is generated."""


@cmd('nmap')
def _nmap(args):
    if not args:
        return "Usage: nmap <target> [options]\nExample: nmap 127.0.0.1 -p 1-1000"
    target = args[0]
    ports_arg = '-p' in args
    lines = [
        f"Starting Nmap 7.94 ( https://nmap.org ) at {datetime.now().strftime('%Y-%m-%d %H:%M')} IST",
        f"Nmap scan report for {target}",
        f"Host is up ({round(random.uniform(0.001, 0.050), 4)}s latency).",
        f"Not shown: {random.randint(980, 996)} closed tcp ports (reset)",
        "",
        "PORT      STATE  SERVICE       VERSION",
    ]
    open_ports = random.sample([22, 80, 443, 3306, 8080, 21, 25, 53], random.randint(2, 5))
    svc_map = {22:'ssh', 80:'http', 443:'https', 3306:'mysql', 8080:'http-proxy', 21:'ftp', 25:'smtp', 53:'domain'}
    ver_map = {22:'OpenSSH 8.2p1', 80:'Apache httpd 2.4.51', 443:'nginx 1.18.0', 3306:'MySQL 5.7.36', 8080:'Apache Tomcat 9.0', 21:'ProFTPD 1.3.5', 25:'Postfix smtpd', 53:'ISC BIND 9.16.1'}
    for p in sorted(open_ports):
        svc = svc_map.get(p, 'unknown')
        ver = ver_map.get(p, '')
        lines.append(f"{str(p)+'/tcp':<10}open   {svc:<14}{ver}")
    lines += ["", f"Service detection performed. Report at: https://nmap.org/submit/",
              f"Nmap done: 1 IP address (1 host up) scanned in {round(random.uniform(2.1, 12.8), 2)} seconds"]
    return '\n'.join(lines)


@cmd('ping')
def _ping(args):
    if not args:
        return "Usage: ping <host>"
    host = args[0]
    latencies = [round(random.uniform(0.5, 45.0), 3) for _ in range(4)]
    lines = [f"PING {host}: 56 data bytes"]
    for i, lat in enumerate(latencies):
        lines.append(f"64 bytes from {host}: icmp_seq={i} ttl={random.choice([64, 128])} time={lat} ms")
    avg = round(sum(latencies)/len(latencies), 3)
    lines += ["", f"--- {host} ping statistics ---",
              f"4 packets transmitted, 4 received, 0% packet loss, time {random.randint(3001,3100)}ms",
              f"rtt min/avg/max/mdev = {min(latencies)}/{avg}/{max(latencies)}/{round(random.uniform(0.1,2.0),3)} ms"]
    return '\n'.join(lines)


@cmd('whois')
def _whois(args):
    if not args:
        return "Usage: whois <domain>"
    domain = args[0]
    return f"""Domain Name: {domain.upper()}
Registry Domain ID: {random.randint(1000000000, 9999999999)}_DOMAIN_COM-VRSN
Registrar WHOIS Server: whois.registrar.com
Updated Date: {datetime.now().strftime('%Y-%m-%d')}T00:00:00Z
Creation Date: {random.randint(2000, 2020)}-{random.randint(1,12):02d}-{random.randint(1,28):02d}T00:00:00Z
Registry Expiry Date: {random.randint(2025, 2030)}-01-01T00:00:00Z
Registrar: GoDaddy.com, LLC
Registrar IANA ID: 146
Domain Status: clientTransferProhibited
Name Server: NS1.REGISTRAR.COM
Name Server: NS2.REGISTRAR.COM
DNSSEC: unsigned
Registrant Organization: Target Organization Inc.
Registrant Country: US
Admin Email: admin@{domain}"""


@cmd('dig')
def _dig(args):
    if not args:
        return "Usage: dig <domain> [A|MX|NS|TXT|AAAA]"
    domain = args[0]
    rtype = args[1].upper() if len(args) > 1 else 'A'
    ip = f"{random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}"
    lines = [
        f"; <<>> DiG 9.16.1 <<>> {domain} {rtype}",
        ";; global options: +cmd", "",
        ";; Got answer:",
        f";; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: {random.randint(10000,65535)}",
        f";; flags: qr rd ra; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 1", "",
        ";; ANSWER SECTION:",
    ]
    if rtype == 'A':
        lines.append(f"{domain}.\t\t300\tIN\tA\t{ip}")
    elif rtype == 'MX':
        lines.append(f"{domain}.\t\t300\tIN\tMX\t10 mail.{domain}.")
    elif rtype == 'NS':
        lines.append(f"{domain}.\t\t86400\tIN\tNS\tns1.{domain}.")
    elif rtype == 'TXT':
        lines.append(f'{domain}.\t\t300\tIN\tTXT\t"v=spf1 include:_spf.google.com ~all"')
    lines += ["", f";; Query time: {random.randint(1,120)} msec",
              f";; SERVER: 8.8.8.8#53(8.8.8.8)", f";; WHEN: {datetime.now().strftime('%a %b %d %H:%M:%S IST %Y')}",
              f";; MSG SIZE  rcvd: {random.randint(60,200)}"]
    return '\n'.join(lines)


@cmd('curl')
def _curl(args):
    if not args:
        return "Usage: curl <url>"
    url = args[0]
    codes = [200, 200, 200, 301, 403, 404, 500]
    code = random.choice(codes)
    headers = {
        'HTTP/1.1': f'{code} {"OK" if code==200 else "Forbidden" if code==403 else "Not Found" if code==404 else "Redirect" if code==301 else "Error"}',
        'Server': random.choice(['Apache/2.4.51', 'nginx/1.18.0', 'Microsoft-IIS/10.0']),
        'X-Powered-By': random.choice(['PHP/7.4.3', 'Express', 'ASP.NET']),
        'Content-Type': 'text/html; charset=UTF-8',
        'X-Frame-Options': random.choice(['SAMEORIGIN', 'DENY', '']),
        'X-XSS-Protection': random.choice(['1; mode=block', '0', '']),
        'Content-Security-Policy': random.choice(["default-src 'self'", '']),
    }
    lines = [f"* Connected to {url} port 80 (#0)", f"< HTTP/1.1 {headers['HTTP/1.1']}"]
    for k, v in headers.items():
        if k != 'HTTP/1.1' and v:
            lines.append(f"< {k}: {v}")
    lines += ["<", "<!DOCTYPE html>", "<html><head><title>Response</title></head>",
              f"<body><p>Response from {url}</p></body></html>",
              f"* Connection #0 to host {url} left intact"]
    return '\n'.join(lines)


@cmd('netstat')
def _netstat(args):
    connections = [
        f"tcp   0  0  0.0.0.0:{random.choice([80,443,22,3306,5000])}   0.0.0.0:*   LISTEN   {random.randint(1000,9999)}/python3"
        for _ in range(random.randint(4,8))
    ]
    return "Active Internet connections (servers and established)\nProto Recv-Q Send-Q Local Address       Foreign Address     State       PID/Program\n" + '\n'.join(connections)


@cmd('ifconfig')
def _ifconfig(args):
    return f"""eth0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.{random.randint(2,254)}  netmask 255.255.255.0  broadcast 192.168.1.255
        inet6 fe80::1  prefixlen 64  scopeid 0x20<link>
        ether {':'.join([f'{random.randint(0,255):02x}' for _ in range(6)])}  txqueuelen 1000
        RX packets {random.randint(10000,999999)}  bytes {random.randint(1000000,999999999)}
        TX packets {random.randint(10000,999999)}  bytes {random.randint(1000000,999999999)}

lo: flags=73<UP,LOOPBACK,RUNNING>  mtu 65536
        inet 127.0.0.1  netmask 255.0.0.0
        inet6 ::1  prefixlen 128  scopeid 0x10<host>
        loop  txqueuelen 1000"""


@cmd('ipconfig')
def _ifconfig(args):
    return f"""Windows IP Configuration

Ethernet adapter Ethernet:
   Connection-specific DNS Suffix  . :
   IPv4 Address. . . . . . . . . . . : 192.168.1.{random.randint(2,254)}
   Subnet Mask . . . . . . . . . . . : 255.255.255.0
   Default Gateway . . . . . . . . . : 192.168.1.1

Ethernet adapter Loopback Pseudo-Interface 1:
   IPv4 Address. . . . . . . . . . . : 127.0.0.1
   Subnet Mask . . . . . . . . . . . : 255.0.0.0"""


@cmd('whoami')
def _whoami(args):
    return "cyberlab\\operator"


@cmd('pwd')
def _pwd(args):
    return "/opt/cyberlab/workspace"


@cmd('ls')
def _ls(args):
    return """total 48
drwxr-xr-x  8 operator operator 4096 Jan  1 12:00 .
drwxr-xr-x 18 root     root     4096 Jan  1 10:00 ..
-rw-r--r--  1 operator operator  220 Jan  1 10:00 .bash_logout
-rw-r--r--  1 operator operator 3526 Jan  1 10:00 .bashrc
drwxr-xr-x  2 operator operator 4096 Jan  1 12:00 reports
drwxr-xr-x  2 operator operator 4096 Jan  1 12:00 scans
drwxr-xr-x  2 operator operator 4096 Jan  1 12:00 scripts
-rw-r--r--  1 operator operator 1234 Jan  1 12:00 targets.txt
-rw-r--r--  1 operator operator  512 Jan  1 12:00 wordlist.txt"""


@cmd('uname')
def _uname(args):
    return "Linux cyberlab-host 5.15.0-78-generic #85-Ubuntu SMP Fri Jul 7 15:25:09 UTC 2023 x86_64 GNU/Linux"


@cmd('traceroute')
def _traceroute(args):
    host = args[0] if args else 'target'
    lines = [f"traceroute to {host} ({random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}), 30 hops max, 60 byte packets"]
    for i in range(1, random.randint(6, 14)):
        ip = f"{random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}"
        t1, t2, t3 = [round(random.uniform(0.5, 80), 3) for _ in range(3)]
        lines.append(f" {i:2}  {ip}  {t1} ms  {t2} ms  {t3} ms")
    return '\n'.join(lines)


@cmd('history')
def _history(args):
    cmds = ['nmap localhost', 'ping 127.0.0.1', 'whoami', 'ls -la', 'curl http://localhost',
            'dig google.com A', 'netstat -an', 'uname -a', 'whois testphp.vulnweb.com']
    return '\n'.join(f"  {i+1}  {c}" for i, c in enumerate(cmds))


@cmd('clear')
def _clear(args):
    return "__CLEAR__"


@cmd('exit')
def _exit(args):
    return "Session closed. Goodbye, Operator."


@cmd('quit')
def _quit(args):
    return "Session closed. Goodbye, Operator."


# ── Route ────────────────────────────────────────────────────────────────────

@terminal_bp.route('/api/terminal', methods=['POST'])
def run_terminal():
    data = request.get_json()
    raw_input = data.get('command', '').strip()

    if not raw_input:
        return jsonify({"output": "", "error": False})

    parts = raw_input.split()
    cmd_name = parts[0].lower()
    args = parts[1:] if len(parts) > 1 else []

    # Alias handling
    aliases = {'dir': 'ls', 'ipconfig': 'ifconfig', 'cd': 'pwd', 'man': 'help'}
    cmd_name = aliases.get(cmd_name, cmd_name)

    if cmd_name in COMMAND_REGISTRY:
        output = COMMAND_REGISTRY[cmd_name](args)
        log_audit(f"Terminal: {raw_input}", "TERMINAL", f"Command executed: {cmd_name}", "INFO")
        return jsonify({"output": output, "error": False, "command": raw_input})
    else:
        return jsonify({
            "output": f"bash: {cmd_name}: command not found\nType 'help' to see available commands.",
            "error": True,
            "command": raw_input
        })
