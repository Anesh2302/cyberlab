# CyberLab Setup Guide

## Overview
This document outlines the standard operating procedure (SOP) for setting up an isolated, safe, and legal penetration testing laboratory. This environment is designed for ethical hacking practice, specifically focusing on web application vulnerabilities (OWASP Top 10).

> [!WARNING]
> **LEGAL DISCLAIMER:** Only execute attacks against environments you have explicit authorization to test. In this lab, your targets are intentionally vulnerable applications running on your local machine (`localhost`). Never point these tools at external, unauthorized IP addresses or domains.

## Component Architecture

Our professional lab environment consists of three primary components:
1. **The Attacker:** Your machine running Kali Linux (or Windows with specialized tools) and proxy software.
2. **The Proxy:** Intercepts traffic between your browser and the target (Burp Suite Professional/Community or OWASP ZAP).
3. **The Target:** Intentionally vulnerable applications (DVWA, WebGoat, or our custom CyberLab vulnerable instances).

---

## Step 1: Proxy Configuration (Burp Suite)

Burp Suite is the industry standard for web application security testing. It allows us to intercept, inspect, and modify HTTP/HTTPS requests before they reach the server.

### 1.1 Installation & Startup
1. Download and install **Burp Suite Community Edition** (or Professional if licensed).
2. Launch Burp Suite and start a **Temporary Project** with **Use Burp defaults**.
3. Navigate to the **Proxy > Intercept** tab and ensure Intercept is turned **Off** for now.

### 1.2 Browser Configuration (FoxyProxy)
To route traffic through Burp Suite, configure your browser (Firefox is recommended for pen-testing):
1. Install the **FoxyProxy Standard** extension in Firefox.
2. Add a new proxy server in FoxyProxy:
   - **IP Address / Host:** `127.0.0.1`
   - **Port:** `8080` (Burp's default proxy port)
3. Select this proxy profile when you want to intercept traffic.

### 1.3 Certificate Installation (For HTTPS)
To intercept HTTPS traffic without browser errors:
1. Ensure your proxy is active in FoxyProxy and Burp Suite is running.
2. Navigate to `http://burp` in your browser.
3. Click **CA Certificate** in the top right to download `cacert.der`.
4. In Firefox settings, search for **Certificates** -> **View Certificates** -> **Authorities** -> **Import**.
5. Select the downloaded `cacert.der` and check **"Trust this CA to identify websites"**.

---

## Step 2: Target Setup (XAMPP & DVWA)

Damn Vulnerable Web App (DVWA) is a PHP/MySQL web application that is damn vulnerable. Its main goals are to be an aid for security professionals to test their skills and tools in a legal environment.

### 2.1 XAMPP Installation
1. Download and install **XAMPP** for Windows/Linux.
2. Open the XAMPP Control Panel and start **Apache** and **MySQL**.

### 2.2 DVWA Deployment
1. Download the DVWA repository from GitHub.
2. Extract the folder into your XAMPP `htdocs` directory (e.g., `C:\xampp\htdocs\dvwa`).
3. Rename the config file: Navigate to `dvwa/config/`, copy `config.inc.php.dist` and rename the copy to `config.inc.php`.
4. Edit `config.inc.php` and set the database password to blank (or whatever your XAMPP root MySQL password is).
   ```php
   $_DVWA[ 'db_password' ] = '';
   ```
5. Navigate to `http://127.0.0.1/dvwa/setup.php` in your browser.
6. Click **Create / Reset Database**.
7. Login with default credentials: `admin` / `password`.

> [!TIP]
> Go to the **DVWA Security** tab and set the security level to **Low** to begin your assessment. We will progressively increase this to Medium and High as your skills improve.

---

## Step 3: Verification

1. Turn **Intercept On** in Burp Suite.
2. Attempt to log into DVWA.
3. The request should hang in the browser and appear in the Burp Suite **Proxy > Intercept** tab.
4. If you see the request, your lab is successfully configured and ready for the Reconnaissance phase!
