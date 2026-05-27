import os
import time
import requests
import random
import string
from urllib.parse import urljoin

WORDLIST_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'wordlist.txt')

INTERESTING_PATHS = {
    'admin', 'administrator', 'panel', 'dashboard', 'login',
    'backup', 'config', '.env', 'phpinfo.php', 'shell.php',
    'wp-admin', 'phpmyadmin', '.git', 'api', 'upload'
}

def load_wordlist(wordlist_type: str = 'common') -> list:
    """Load wordlist based on type."""
    with open(WORDLIST_PATH, 'r') as f:
        words = [w.strip() for w in f.readlines() if w.strip()]

    # Limit words for real scanning
    subsets = {
        'common': words[:20],
        'extended': words[:40],
        'full': words[:80],
        'web': [w for w in words if any(x in w for x in ['admin', 'login', 'api', 'upload', 'config'])],
        'backup': [w for w in words if any(x in w for x in ['backup', 'bak', 'old', 'temp', '.zip', '.tar'])],
    }
    return subsets.get(wordlist_type, words[:20])

def _generate_random_string(length=12):
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def simulate_fuzzing(target: str, wordlist_type: str = 'common', extensions: list = None) -> dict:
    """
    Performs REAL directory brute-force fuzzing against a target.
    Includes basic Soft 404 detection.
    """
    wordlist = load_wordlist(wordlist_type)
    extensions = extensions or ['', '.php', '.html', '.txt']

    if not target.startswith('http'):
        target = f"http://{target}"

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8'
    }

    # -- Soft 404 Detection Phase --
    # Send a request to a completely random path that shouldn't exist
    soft_404_size = None
    fake_path = _generate_random_string(16)
    fake_url = urljoin(target + '/', fake_path)
    try:
        # We use GET here to get the real content length of the error page
        res_fake = requests.get(fake_url, headers=headers, timeout=3, verify=False)
        if res_fake.status_code == 200:
            soft_404_size = len(res_fake.content)
    except:
        pass


    paths_to_test = []
    for word in wordlist:
        paths_to_test.append(word)
        for ext in extensions:
            if ext and not word.endswith(ext) and '.' not in word:
                paths_to_test.append(f"{word}{ext}")

    discovered = []
    total_requests = len(paths_to_test)
    start_time = time.time()

    for path in paths_to_test:
        url = urljoin(target + '/', path)
        try:
            # We use GET now because HEAD doesn't always return the full Content-Length accurately for dynamic sites
            res = requests.get(url, headers=headers, timeout=3, allow_redirects=True, verify=False)
            status = res.status_code
            size = len(res.content)
            
            # Is it a Soft 404?
            is_soft_404 = (status == 200 and soft_404_size is not None and abs(size - soft_404_size) < 100)

            if status != 404 and not is_soft_404:
                is_interesting = any(ip in path.lower() for ip in INTERESTING_PATHS)
                content_type = res.headers.get('Content-Type', 'unknown')

                discovered.append({
                    "path": f"/{path}",
                    "url": url,
                    "status": status,
                    "status_text": _status_text(status),
                    "size": size,
                    "content_type": content_type,
                    "interesting": is_interesting,
                    "risk": _path_risk(path, status)
                })
        except requests.exceptions.RequestException:
            pass

    duration = round(time.time() - start_time, 2)
    discovered.sort(key=lambda x: (not x['interesting'], x['status']))

    return {
        "target": target,
        "wordlist_type": wordlist_type,
        "total_requests": total_requests,
        "found_count": len(discovered),
        "interesting_count": sum(1 for d in discovered if d['interesting']),
        "discovered_paths": discovered,
        "duration": duration
    }

def _status_text(code: int) -> str:
    import http.client
    try:
        return http.client.responses[code]
    except KeyError:
        return "Unknown"

def _path_risk(path: str, status: int) -> str:
    if status >= 500:
        return "High"
    path_lower = path.lower()
    if any(x in path_lower for x in ['shell', '.env', 'config', 'backup', 'dump', 'sql']):
        return "Critical" if status == 200 else "High"
    elif any(x in path_lower for x in ['admin', 'panel', 'phpmyadmin', '.git']):
        return "High" if status in [200, 403, 301, 302] else "Medium"
    elif status == 200:
        return "Medium"
    elif status in [401, 403]:
        return "Low"
    return "Info"
