# Technical Vulnerability Report

## Assessment Details
- **Target:** [URL or IP Address]
- **Date:** [Date of Assessment]
- **Tester:** [Your Name]
- **Scope:** [List in-scope domains, IPs, or features]

---

## 1. Methodology Summary
This assessment was conducted using a combination of automated scanning and manual penetration testing techniques, following the OWASP Top 10 methodology. Traffic was intercepted and analyzed using Burp Suite Professional.

---

## 2. Detailed Findings

*(Copy the `Vulnerability_Finding_Template.md` structure here for each vulnerability discovered. Start with the highest severity first.)*

### 2.1 [Finding Name - e.g., SQL Injection in Login Page]

**Severity:** [Critical / High / Medium / Low]  
**CVSS v3.1 Score:** [e.g., 9.8 Critical]  
**CVSS Vector:** `[e.g., CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H]`  
**OWASP Category:** [e.g., A03:2021-Injection]

#### Description
A brief description of what the vulnerability is and where it was found. E.g., The `username` parameter on the `/login.php` endpoint is susceptible to error-based SQL Injection.

#### Business Impact
Explain the consequences if exploited. E.g., An attacker can dump the entire backend MySQL database, leading to a complete compromise of all user data.

#### Proof of Concept (PoC)
1. Navigate to the login page: `http://target/login.php`
2. Intercept the POST request using Burp Suite.
3. Modify the `username` parameter to include the payload: `' OR 1=1 -- -`
4. Forward the request.
5. *Observation:* The application bypasses the authentication check and logs the attacker in as the first user in the database (usually 'admin').

*(Insert Screenshot here)*

#### Remediation & Secure Coding Advice
Provide actionable steps for developers. E.g., Use prepared statements (parameterized queries) instead of concatenating strings to build SQL queries. 

**Vulnerable PHP Code Example:**
```php
$query = "SELECT * FROM users WHERE username = '" . $_POST['user'] . "'";
```

**Secure PHP Code Example (PDO):**
```php
$stmt = $pdo->prepare('SELECT * FROM users WHERE username = :username');
$stmt->execute(['username' => $_POST['user']]);
$user = $stmt->fetch();
```

---

## 3. Appendix & Tool Output
*(Include raw tool outputs here if necessary, such as Nmap scans or SQLMap dumps, ensuring sensitive data is redacted).*
