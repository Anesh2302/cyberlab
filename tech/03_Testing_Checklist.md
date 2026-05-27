# Web Application Penetration Testing Checklist

This checklist tracks the progress of our Vulnerability Assessment. Ensure every phase is completed and documented.

## Phase 1: Reconnaissance & Mapping
- [ ] Map the application architecture (Frontend frameworks, Backend technologies, Web Servers).
- [ ] Identify all input vectors (URL parameters, POST bodies, Headers, Cookies).
- [ ] Spider the application to discover all endpoints (using Burp Suite Spider/Discover).
- [ ] Identify administrative interfaces and hidden directories (using DirBuster or ffuf).
- [ ] Document all user roles and permission levels.

## Phase 2: Configuration & Identity Management Testing
- [ ] Test for default credentials.
- [ ] Review password policy (length, complexity, dictionary checks).
- [ ] Test Account Lockout mechanisms (brute-force protection).
- [ ] Analyze session token generation (randomness, length).
- [ ] Verify cookie security attributes (`HttpOnly`, `Secure`, `SameSite`).
- [ ] Test for Session Fixation.
- [ ] Test session timeout and logout functionality.

## Phase 3: Authorization Testing (Access Control)
- [ ] Test for Insecure Direct Object References (IDOR) - modify IDs to access other users' data.
- [ ] Test for Privilege Escalation (Vertical and Horizontal).
- [ ] Attempt to bypass authorization checks using parameter tampering.
- [ ] Verify CORS configurations (are sensitive endpoints exposed to `*`?).

## Phase 4: Input Validation & Injection Testing
- [ ] Test for Reflected Cross-Site Scripting (XSS).
- [ ] Test for Stored Cross-Site Scripting (XSS).
- [ ] Test for DOM-based XSS.
- [ ] Test for SQL Injection (Error-based, Boolean-based, Time-based).
- [ ] Test for OS Command Injection.
- [ ] Test for Server-Side Request Forgery (SSRF).
- [ ] Test for XML External Entity (XXE) injection.
- [ ] Test File Upload functionalities (bypass extension checks, upload web shells).

## Phase 5: Business Logic & Cryptography Testing
- [ ] Test business logic workflows (e.g., skipping checkout steps, applying negative discounts).
- [ ] Verify sensitive data is encrypted at rest and in transit.
- [ ] Check for sensitive data exposure in URLs, caching, or logs.
- [ ] Test for CSRF (Cross-Site Request Forgery) on state-changing actions.

## Phase 6: Reporting & Remediation
- [ ] Assign CVSS v3.1 scores to all identified vulnerabilities.
- [ ] Write detailed Executive Summary.
- [ ] Write Technical Report with Proof of Concept (PoC) steps.
- [ ] Provide specific, developer-friendly remediation advice for each finding.
- [ ] Conduct debriefing/presentation.
