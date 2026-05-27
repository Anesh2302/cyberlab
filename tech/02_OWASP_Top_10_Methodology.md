# OWASP Top 10 Assessment Methodology

## Overview
This document serves as the master methodology guide for identifying, verifying, and exploiting (in a controlled manner) the OWASP Top 10 Web Application Security Risks. As a consultant, use this guide to ensure comprehensive coverage during your assessments.

> [!NOTE]
> This methodology maps to the latest iteration of the OWASP Top 10. Always correlate findings to these categories in your final reports to provide industry-standard context to stakeholders.

---

## A01: Broken Access Control

**Description:** Restrictions on what authenticated users are allowed to do are often not properly enforced. Attackers can exploit these flaws to access unauthorized functionality and/or data.

**Testing Methodology:**
1. **Vertical Privilege Escalation:** Attempt to access administrative URLs (e.g., `/admin`, `/config`) as a standard user.
2. **Horizontal Privilege Escalation (IDOR):** Change user IDs in parameters (e.g., `?user_id=123` to `?user_id=124`) to view other users' data.
3. **Bypass Checks:** Modify requests in Burp Suite to change roles (e.g., editing a cookie or JSON body: `{"role":"user"}` to `{"role":"admin"}`).

**Remediation:** Implement role-based access control (RBAC). Enforce authorization checks on the server-side for every request.

---

## A02: Cryptographic Failures (Sensitive Data Exposure)

**Description:** Failures related to cryptography, leading to sensitive data exposure or system compromise.

**Testing Methodology:**
1. **Transport Layer:** Verify that HTTPS is enforced universally. Check for weak cipher suites.
2. **Storage:** Check if passwords are hashed using strong algorithms (e.g., Argon2, bcrypt) and not stored in plaintext or weak hashes (MD5, SHA1).
3. **Cache & Autocomplete:** Ensure sensitive pages have appropriate cache-control directives and password fields have `autocomplete="off"`.

**Remediation:** Encrypt all sensitive data at rest and in transit. Use modern, industry-vetted cryptographic algorithms.

---

## A03: Injection (SQLi, NoSQLi, Command Injection)

**Description:** Untrusted data is sent to an interpreter as part of a command or query. The attacker's hostile data can trick the interpreter into executing unintended commands or accessing data without proper authorization.

**Testing Methodology:**
1. **SQL Injection (SQLi):** Insert characters like `'`, `"`, `;`, `--` into all input fields and URL parameters. Look for database errors.
   - *Payload Example:* `' OR 1=1 --`
2. **Command Injection:** Append OS commands to inputs that might interact with the underlying OS (e.g., ping tools, image processors).
   - *Payload Example:* `; id` or `| whoami`

**Remediation:** Use parameterized queries (Prepared Statements) for all database interactions. Strictly validate and sanitize all user input.

---

## A04: Insecure Design

**Description:** Flaws that are intrinsic to the architecture or design of the application.

**Testing Methodology:**
1. **Business Logic Flaws:** Identify workflows (like checkout or password reset) and attempt to skip steps or manipulate values (e.g., changing the price of an item in the cart).
2. **Threat Modeling:** Review the application's architecture to identify absent security controls.

**Remediation:** Integrate threat modeling into the SDLC. Implement secure design patterns and reference architectures.

---

## A05: Security Misconfiguration

**Description:** Security settings are undefined, implemented incorrectly, or left at default values.

**Testing Methodology:**
1. **Default Credentials:** Attempt logging into administrative interfaces with default credentials (e.g., admin/admin, tomcat/tomcat).
2. **Directory Listing:** Check if web directories allow listing of files.
3. **Verbose Errors:** Look for stack traces or detailed error messages returned to the user.

**Remediation:** Implement a hardening process. Remove unused features, frameworks, and services. Define structured error handling.

---

## A06: Vulnerable and Outdated Components

**Description:** Utilizing components (libraries, frameworks, and other software modules) with known vulnerabilities.

**Testing Methodology:**
1. **Fingerprinting:** Identify versions of frameworks (e.g., jQuery, React, Spring) using tools like Wappalyzer or Burp Suite.
2. **CVE Searching:** Search for identified versions in the National Vulnerability Database (NVD) or exploit-db.

**Remediation:** Maintain a Software Bill of Materials (SBOM). Regularly scan and update all dependencies using tools like Dependabot or OWASP Dependency-Check.

---

## A07: Identification and Authentication Failures

**Description:** Authentication and session management are implemented incorrectly, allowing attackers to compromise passwords, keys, or session tokens.

**Testing Methodology:**
1. **Brute Force/Credential Stuffing:** Test login endpoints against rate limiting using Burp Intruder.
2. **Session Fixation & Hijacking:** Analyze session cookies (are they predictable? Do they change after login? Are `Secure` and `HttpOnly` flags set?).
3. **Password Policies:** Verify if weak passwords are permitted.

**Remediation:** Implement Multi-Factor Authentication (MFA). Enforce strong password policies. Ensure secure, random session generation and management.

---

## A08: Software and Data Integrity Failures

**Description:** Code and infrastructure that does not protect against integrity violations (e.g., insecure CI/CD pipelines, untrusted deserialization).

**Testing Methodology:**
1. **Deserialization:** Look for serialized objects being passed in cookies or parameters (e.g., Java serialized objects, PHP serialization).
2. **Update Mechanisms:** Verify if updates or plugins are downloaded over unencrypted channels without signature verification.

**Remediation:** Use digital signatures or similar mechanisms to verify software/data integrity. Avoid serializing sensitive objects.

---

## A09: Security Logging and Monitoring Failures

**Description:** Without logging and monitoring, breaches cannot be detected.

**Testing Methodology:**
1. **Action Logging:** Perform sensitive actions (login failures, administrative changes) and verify (if access permits) that they are securely logged.
2. **Log Injection:** Attempt to inject malicious characters or fake log entries into fields that are likely logged (e.g., User-Agent headers).

**Remediation:** Ensure all login, access control, and server-side input validation failures are logged with sufficient context. Establish a centralized logging solution (SIEM).

---

## A10: Server-Side Request Forgery (SSRF)

**Description:** A web application fetches a remote resource without validating the user-supplied URL, allowing the attacker to coerce the application to send a crafted request to an unexpected destination.

**Testing Methodology:**
1. **Internal Scanning:** If the application accepts a URL (e.g., importing a profile picture from a URL), supply an internal IP address (e.g., `http://127.0.0.1:22` or `http://169.254.169.254/latest/meta-data/` for AWS).
2. **Port Scanning:** Use the SSRF vector to scan internal ports of the server.

**Remediation:** Enforce network segmentation. Sanitize and validate all user-supplied URLs using a strict allowlist. Disable HTTP redirections if possible.
