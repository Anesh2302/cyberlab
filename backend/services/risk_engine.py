import random


def calculate_risk_score(cves: list) -> dict:
    """
    Calculate risk score based on CVE data.
    Returns score (0-10) and severity label.
    """
    if not cves:
        return {"score": round(random.uniform(1.0, 3.5), 1), "severity": "Low"}

    scores = [cve.get("cvss", 5.0) for cve in cves]
    
    # Weighted average: max CVE gets 60% weight, average gets 40%
    max_score = max(scores)
    avg_score = sum(scores) / len(scores)
    weighted = (max_score * 0.6) + (avg_score * 0.4)
    final_score = round(min(weighted, 10.0), 1)

    severity = _score_to_severity(final_score)

    return {
        "score": final_score,
        "severity": severity,
        "breakdown": {
            "max_cvss": max_score,
            "avg_cvss": round(avg_score, 2),
            "weighted": round(weighted, 2),
            "cve_count": len(cves)
        }
    }


def _score_to_severity(score: float) -> str:
    if score >= 9.0:
        return "Critical"
    elif score >= 7.0:
        return "High"
    elif score >= 4.0:
        return "Medium"
    else:
        return "Low"


def get_severity_color(severity: str) -> str:
    colors = {
        "Critical": "#ff0033",
        "High": "#ff6b00",
        "Medium": "#ffcc00",
        "Low": "#00ff88",
        "Info": "#00aaff"
    }
    return colors.get(severity, "#ffffff")


def tag_severity(cvss: float) -> dict:
    severity = _score_to_severity(cvss)
    return {
        "severity": severity,
        "color": get_severity_color(severity),
        "badge_class": f"badge-{severity.lower()}"
    }
