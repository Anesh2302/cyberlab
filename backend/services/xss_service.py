import re
import html
import requests
from urllib.parse import urlparse, urlencode, parse_qsl, urlunparse

def test_xss(url: str, payload: str, waf_level: str = 'none') -> dict:
    """
    Performs REAL XSS reflection testing against a target URL.
    Injects payload and fetches the response to detect unescaped reflection.
    """
    payload_clean = payload.strip()
    
    # Ensure URL is absolute
    if not url.startswith('http'):
        url = 'http://' + url
        
    try:
        # Inject payload into URL query parameters
        parsed_url = urlparse(url)
        query_params = parse_qsl(parsed_url.query)
        
        injected_params = []
        injected = False
        
        # Inject into existing parameters, or add a new one if none exist
        if query_params:
            for key, value in query_params:
                # Injecting into the first parameter for simplicity
                if not injected:
                    injected_params.append((key, payload_clean))
                    injected = True
                else:
                    injected_params.append((key, value))
        else:
            injected_params.append(('q', payload_clean))
            
        new_query = urlencode(injected_params)
        injected_url = urlunparse((parsed_url.scheme, parsed_url.netloc, parsed_url.path, parsed_url.params, new_query, parsed_url.fragment))
        
        # Send real HTTP request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8'
        }
        res = requests.get(injected_url, headers=headers, timeout=5, verify=False)
        
        body = res.text
        status_code = res.status_code
        
        # Check for EXACT reflection (meaning it wasn't escaped)
        reflected = payload_clean in body
        
        # If it's reflected exactly, it's vulnerable
        vulnerable = reflected
        
        waf_detected = status_code in [403, 406, 501]
        
        # Create a snippet around the reflection for context
        if reflected:
            idx = body.find(payload_clean)
            start = max(0, idx - 60)
            end = min(len(body), idx + len(payload_clean) + 60)
            snippet = body[start:end]
            waf_message = None
        else:
            # Maybe it was escaped?
            escaped_payload = html.escape(payload_clean)
            if escaped_payload in body:
                idx = body.find(escaped_payload)
                start = max(0, idx - 60)
                end = min(len(body), idx + len(escaped_payload) + 60)
                snippet = body[start:end]
                waf_message = "Payload was properly HTML entity encoded by the server."
            else:
                snippet = "Payload was completely stripped, filtered, or WAF blocked."
                waf_message = "Payload filtered."
                
        context = _detect_injection_context(snippet, payload_clean)
        severity = _calculate_xss_severity(payload_clean, vulnerable)
        
        return {
            "url": injected_url,
            "payload": payload_clean,
            "vulnerable": vulnerable,
            "reflected": reflected,
            "context": context,
            "severity": severity,
            "response_code": status_code,
            "response_snippet": snippet[:500],
            "waf_detected": waf_detected,
            "waf_message": waf_message,
            "is_dangerous_payload": True,
            "encoding_detected": not vulnerable and (escaped_payload in body if 'escaped_payload' in locals() else False),
            "recommendations": _get_recommendations(vulnerable, context)
        }

    except requests.exceptions.RequestException as e:
        # Request failed (timeout, bad host)
        return {
            "url": url,
            "payload": payload_clean,
            "vulnerable": False,
            "reflected": False,
            "context": "Connection Failed",
            "severity": "None",
            "response_code": 0,
            "response_snippet": f"Error: {str(e)}",
            "waf_detected": False,
            "waf_message": "Could not connect to target",
            "is_dangerous_payload": True,
            "encoding_detected": False,
            "recommendations": []
        }

def _detect_injection_context(snippet: str, payload: str) -> str:
    if not snippet: return "Unknown"
    snippet_lower = snippet.lower()
    if 'value=' in snippet_lower or 'value="' in snippet_lower:
        return "HTML Attribute"
    elif '<input' in snippet_lower:
        return "Form Input"
    else:
        return "HTML Body"

def _calculate_xss_severity(payload: str, vulnerable: bool) -> str:
    if not vulnerable:
        return "None"
    payload_lower = payload.lower()
    if 'document.cookie' in payload_lower or 'localstorage' in payload_lower:
        return "Critical"
    elif 'alert' in payload_lower or 'script' in payload_lower:
        return "High"
    return "Medium"

def _get_recommendations(vulnerable: bool, context: str) -> list:
    if not vulnerable:
        return ["Input appears to be properly sanitized or blocked.", "Continue monitoring for bypass techniques."]
    recs = [
        "Implement Content Security Policy (CSP) headers",
        "Use HTML entity encoding for all user-controlled output",
    ]
    if context == "HTML Attribute":
        recs.append("Use attribute encoding for values inside HTML tags")
    return recs
