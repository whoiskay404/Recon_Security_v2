<div align="center">

<img src="assets/hacker.png" alt="KAYSOCIETY Recon Security banner" width="100%">

<br>

<a href="https://github.com/whoiskay404/Recon_Security">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=24&duration=2800&pause=900&color=00D9A6&center=true&vCenter=true&width=760&lines=RECON+SECURITY;ATTACK+SURFACE+RECONNAISSANCE;DISCOVER.+ANALYSE.+PRIORITISE." alt="Animated Recon Security heading">
</a>

**Advanced reconnaissance and attack-surface discovery framework.**
One command. 21 automated stages. Prioritised, report-ready results.

<p>
  <a href="https://github.com/whoiskay404/Recon_Security/stargazers"><img src="https://img.shields.io/github/stars/whoiskay404/Recon_Security?style=for-the-badge&logo=github&label=STARS&color=111827" alt="GitHub stars"></a>
  <a href="https://github.com/whoiskay404/Recon_Security/network/members"><img src="https://img.shields.io/github/forks/whoiskay404/Recon_Security?style=for-the-badge&logo=github&label=FORKS&color=111827" alt="GitHub forks"></a>
  <a href="https://github.com/whoiskay404/Recon_Security/issues"><img src="https://img.shields.io/github/issues/whoiskay404/Recon_Security?style=for-the-badge&label=ISSUES&color=111827" alt="Open issues"></a>
  <a href="https://github.com/whoiskay404/Recon_Security/blob/main/LICENSE"><img src="https://img.shields.io/badge/LICENSE-MIT-00A884?style=for-the-badge" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/PYTHON-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/VERSION-2.0-00D9A6?style=for-the-badge" alt="Version 2.0">
  <img src="https://img.shields.io/badge/PLATFORM-LINUX-111827?style=for-the-badge&logo=linux&logoColor=white" alt="Linux">
</p>

<p>
  <a href="#-quick-start">Quick start</a> ·
  <a href="#-features">Features</a> ·
  <a href="#-usage">Usage</a> ·
  <a href="#-output--reports">Output</a> ·
  <a href="#-responsible-use">Responsible use</a>
</p>

</div>

---

## 📑 Table of contents

- [Overview](#-overview)
- [Features](#-features)
- [How it works](#-how-it-works)
- [Quick start](#-quick-start)
- [Installation](#-installation)
- [Usage](#-usage)
- [Command-line options](#-command-line-options)
- [Optional integrations](#-optional-integrations)
- [Output & reports](#-output--reports)
- [Screenshots](#-screenshots)
- [Troubleshooting](#-troubleshooting)
- [Responsible use](#-responsible-use)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [Author](#-author)

---

## 🎯 Overview

**Recon Security** is a multi-threaded reconnaissance framework for penetration testers, bug bounty researchers and security practitioners. It chains the usual manual recon workflow (find assets, probe them, crawl them, analyse what they expose, rank the results) into a single repeatable run.

Give it a domain and it will:

1. **Discover** subdomains, live hosts and open ports.
2. **Collect** URLs, JavaScript files, endpoints and parameters.
3. **Analyse** them for secrets, reflection points, redirects, CORS issues, missing headers and takeover candidates.
4. **Prioritise** what is worth a human's time first.
5. **Report** everything as HTML, JSON and plain-text files.

It works out of the box with **pure Python**, and gets faster and deeper when the optional ProjectDiscovery tools (Subfinder, httpx, Katana, Nuclei) are installed.

> [!IMPORTANT]
> Automated results are **leads, not proof**. Validate every finding manually, and only against assets you are authorised to test.

---

## ✨ Features

<table>
<tr>
<td width="50%" valign="top">

### 🌐 Asset discovery
- Subdomain enumeration via **Subfinder**, **crt.sh**, brute force and permutations
- DNS resolution with **dnspython**
- Live host detection via **httpx** or native Python probing
- Native scan of **28 common service ports**

### 🕸️ Web & application recon
- URL discovery via **Katana**, **Wayback CDX** and a built-in spider
- JavaScript file discovery and analysis
- Endpoint extraction from JS (absolute and relative paths)
- Parameter discovery, fuzzing and reflection checks
- Interesting-path probing (`/admin`, `/swagger`, `/graphql`, …)

</td>
<td width="50%" valign="top">

### 🛡️ Security checks
- **Secret detection** in JS: 30+ regex patterns plus entropy analysis
- **XSS reflection** indicators using multiple probe payloads
- **Subdomain takeover** candidates against 25+ service fingerprints
- **Open redirect** and **CORS** misconfiguration checks
- **HTTP security-header** auditing
- **Technology and WAF** fingerprinting
- Vulnerability hints for IDOR, LFI and redirect attack surface

### 📊 Prioritisation & reporting
- High-value target detection and risk scoring
- Optional **Nuclei** template scanning
- Styled **HTML**, structured **JSON** and plain-text output
- Live terminal dashboard with per-category counts

</td>
</tr>
</table>

---

## ⚙️ How it works

Recon Security runs as a staged pipeline. Each stage feeds the next, and a failure in one stage is contained so the rest of the scan still completes.

```mermaid
flowchart TD
    A["🎯 Authorised target"] --> B["Subdomain discovery"]
    B --> C["Live host detection"]
    C --> D["Port scanning"]
    D --> E["URL & JavaScript discovery"]
    E --> F["Parameter & endpoint analysis"]
    F --> G["Security checks"]
    G --> H["Risk prioritisation"]
    H --> I["📄 HTML · JSON · TXT results"]
```

| Phase | Stages |
| :--- | :--- |
| **Recon** | Subdomain enumeration · Live host detection · Port scanning |
| **Discovery** | URL discovery · JS extraction · Interesting path probing |
| **Analysis** | Parameter discovery · Parameter fuzzing · JS endpoint extraction · JS secret scanning |
| **Detection** | XSS reflection hints · Open redirect · CORS · Security headers · Tech & WAF fingerprinting · Subdomain takeover · *Nuclei (optional)* |
| **Prioritisation** | High-value target detection · Target prioritisation · Vulnerability hint engine |
| **Reporting** | Risk analysis · Report generation · Final dashboard |

---

## 🚀 Quick start

```bash
git clone https://github.com/whoiskay404/Recon_Security.git
cd Recon_Security
chmod +x install.sh && ./install.sh

python3 recon.py example.com
```

Then open `reports/example.com_report.html` in your browser.

> [!NOTE]
> Replace `example.com` with a domain you own or are **explicitly authorised** to assess.

---

## 📦 Installation

### Requirements

| Requirement | Notes |
| :--- | :--- |
| **Python 3** | Required |
| **Git** | To clone the repository |
| **Linux** | Recommended (the installer targets Debian/Ubuntu via `apt`) |
| **Internet access** | Needed for passive sources and probing |
| **Go** | Optional, only for the external ProjectDiscovery tools |

### Automatic install

```bash
git clone https://github.com/whoiskay404/Recon_Security.git
cd Recon_Security
chmod +x install.sh
./install.sh
```

The installer installs Go, the Python dependencies (`requests`, `colorama`, `tqdm`, `dnspython`), and the Subfinder, httpx, Katana and Nuclei binaries.

### Manual / Python-only install

If you only want the native Python mode, you don't need Go or any external tool:

```bash
pip install requests colorama tqdm dnspython
python3 recon.py example.com --no-external
```

### Make the Go tools available

Go installs binaries to `$(go env GOPATH)/bin`. Add it to your shell profile so the tools are found in future sessions:

```bash
echo 'export PATH=$PATH:$(go env GOPATH)/bin' >> ~/.bashrc
source ~/.bashrc
```

---

## 🧪 Usage

### Basic reconnaissance

```bash
python3 recon.py example.com
```

### Faster scan with Nuclei

```bash
python3 recon.py example.com --threads 20 --nuclei
```

### Native Python mode (no external tools)

```bash
python3 recon.py example.com --no-external
```

### Custom wordlist and output locations

```bash
python3 recon.py example.com \
  --wordlist ~/wordlists/subdomains.txt \
  --output ./results/example \
  --reports ./reports/example
```

### Quiet or verbose

```bash
python3 recon.py example.com --quiet     # reduced terminal output
python3 recon.py example.com --verbose   # full tracebacks for debugging
```

> [!TIP]
> The default is **15 threads per module**. Start conservative and tune it to the target's rules, your network and your machine. Respect programme rate limits and avoid disruptive testing.

---

## 🎛️ Command-line options

```text
usage: recon.py [options] domain
```

| Option | Description | Default |
| :--- | :--- | :---: |
| `domain` | Target domain (e.g. `example.com`) | *required* |
| `--threads N` | Threads used per module (capped at 200) | `15` |
| `--timeout N` | HTTP request timeout in seconds (minimum 2) | `8` |
| `--wordlist FILE` | Extra subdomain wordlist for brute forcing | none |
| `--output DIR` | Directory for raw recon output | `output` |
| `--reports DIR` | Directory for generated reports | `reports` |
| `--nuclei` | Enable Nuclei vulnerability scanning | off |
| `--no-external` | Skip external Go tools and use pure Python | off |
| `--quiet` | Suppress progress output | off |
| `--verbose` | Show full tracebacks | off |
| `--version` | Print the version and exit | n/a |

---

## 🔌 Optional integrations

Recon Security detects installed tools automatically and falls back to native Python when one is missing.

| Tool | Purpose | Fallback without it |
| :--- | :--- | :--- |
| [Subfinder](https://github.com/projectdiscovery/subfinder) | Passive subdomain enumeration | crt.sh, brute force, permutations |
| [httpx](https://github.com/projectdiscovery/httpx) | Fast HTTP probing | Native Python probing |
| [Katana](https://github.com/projectdiscovery/katana) | Web crawling | Wayback CDX and built-in spider |
| [Nuclei](https://github.com/projectdiscovery/nuclei) | Template-based vulnerability scanning | Not available (opt-in via `--nuclei`) |
| [dnspython](https://www.dnspython.org/) | DNS resolution | Required Python dependency |

---

## 📂 Output & reports

Everything is written to disk so you can grep it, diff it between runs and feed it into other tooling.

### `output/` — raw findings

| File | Contents |
| :--- | :--- |
| `subdomains.txt` | Discovered subdomains |
| `live.txt` | Hosts responding to HTTP probing |
| `ports.txt` | Open-port results |
| `urls.txt` | Collected URLs |
| `js.txt` | Discovered JavaScript files |
| `endpoints.txt` | Endpoints extracted from JavaScript |
| `params.txt` | Parameterised URLs |
| `param_fuzz.txt` | Parameter discovery results |
| `xss.txt` | XSS reflection indicators |
| `redirects.txt` | Open redirect candidates |
| `cors.txt` | CORS configuration findings |
| `headers.txt` | HTTP security-header results |
| `takeover.txt` | Potential subdomain takeover candidates |
| `secrets.txt` | Potentially exposed secrets |
| `tech.txt` | Technology fingerprints |
| `waf.txt` | WAF detection results |
| `interesting.txt` | Interesting paths |
| `high_value.txt` | High-value targets |
| `priority.txt` | Prioritised targets |
| `hints.txt` | Vulnerability indicators |
| `risk.txt` | Risk summary |
| `nuclei.txt` | Nuclei findings *(when `--nuclei` is enabled)* |

### `reports/` — generated reports

| File | Description |
| :--- | :--- |
| `<domain>_report.html` | Visual, browsable reconnaissance report |
| `<domain>_report.json` | Structured, machine-readable results and scan metadata |

Open the HTML report (the file name includes your target):

```bash
firefox reports/example.com_report.html
```

### Terminal preview

At the end of every run a summary dashboard is printed (illustrative):

```text
========================================================
     KAYSOCIETY FINAL DASHBOARD
========================================================
  Target: example.com
  Subdomains        ...
  Live Hosts        ...
  Open Ports        ...
  URLs              ...
  JS Files          ...
  Endpoints         ...
  Secrets           ...
  Takeover          ...
  Risk Level        ...
========================================================
  Output:  ./output
  Reports: ./reports
========================================================
```

---

## 🖼️ Screenshots

<details open>
<summary><b>Reconnaissance execution</b></summary>
<br>
<p align="center">
  <img src="https://github.com/user-attachments/assets/53a9f4a9-5a14-454d-b41f-42d5507c0e50" alt="Reconnaissance terminal screenshot 1" width="100%">
  <img src="https://github.com/user-attachments/assets/9257889c-ad7e-4cf8-826a-c71869ddd55b" alt="Reconnaissance terminal screenshot 2" width="100%">
  <img src="https://github.com/user-attachments/assets/041b7503-187a-4993-9f30-4cac1f7ad36d" alt="Reconnaissance terminal screenshot 3" width="100%">
  <img src="https://github.com/user-attachments/assets/e9ceade9-0b7e-420d-8ad5-a08bc8e1b790" alt="Reconnaissance terminal screenshot 4" width="100%">
  <img src="https://github.com/user-attachments/assets/a0687e4c-e994-4767-8849-30f93f66056b" alt="Reconnaissance terminal screenshot 5" width="100%">
  <img src="https://github.com/user-attachments/assets/1a7d7fb7-a7ef-4d4e-9759-3a1b0d9407f6" alt="Reconnaissance terminal screenshot 6" width="100%">
  <img src="https://github.com/user-attachments/assets/4b77a622-8562-4863-96e7-1fa3e6fa0bc0" alt="Reconnaissance terminal screenshot 7" width="100%">
</p>
</details>

<details open>
<summary><b>Generated HTML reports</b></summary>
<br>
<p align="center">
  <img src="https://github.com/user-attachments/assets/d9b44d4a-d199-4f41-8e2e-325cd9a3e28c" alt="Generated HTML report screenshot 1" width="100%">
  <img src="https://github.com/user-attachments/assets/00073c57-f57d-4322-a664-be0d0c551420" alt="Generated HTML report screenshot 2" width="100%">
</p>
</details>

---

## 🩺 Troubleshooting

<details>
<summary><b><code>subfinder</code>, <code>httpx</code>, <code>katana</code> or <code>nuclei</code>: command not found</b></summary>

Add Go's binary directory to your `PATH` (see [Make the Go tools available](#make-the-go-tools-available)), or run with `--no-external` to use the native Python implementations.
</details>

<details>
<summary><b><code>ModuleNotFoundError</code> for <code>requests</code>, <code>colorama</code> or <code>dns</code></b></summary>

Install the Python dependencies: `pip install requests colorama tqdm dnspython`. On newer Debian/Ubuntu releases you may need `pip install --break-system-packages ...` or a virtual environment.
</details>

<details>
<summary><b>The scan is slow or the target is rate limiting me</b></summary>

Lower `--threads`, raise `--timeout`, and check the programme's rate-limit rules. Aggressive scanning can get your IP blocked and may breach the rules of engagement.
</details>

<details>
<summary><b>Something failed and I need details</b></summary>

Re-run with `--verbose` to print full tracebacks.
</details>

---

## ⚖️ Responsible use

Recon Security is intended for **education and authorised security assessments only**.

- ✅ Only scan assets you **own** or have **explicit written permission** to test.
- ✅ Follow the scope and rules of engagement of each penetration test or bug bounty programme.
- ✅ Respect rate limits and testing restrictions.
- ✅ Treat automated detections as **unverified** until manually validated.
- ❌ Never access, modify or disrupt systems outside the authorised scope.

The developer accepts no responsibility for unauthorised or unlawful use of this software.

---

## 🗺️ Roadmap

- [ ] Web-based reconnaissance dashboard
- [ ] PDF report export
- [ ] Expanded asset correlation
- [ ] Additional vulnerability analysis
- [ ] Improved detection and reporting workflows

Have an idea? [Open an issue](https://github.com/whoiskay404/Recon_Security/issues) and let's talk.

---

## 🤝 Contributing

Contributions are welcome.

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-improvement`
3. Commit your changes: `git commit -m "Add my improvement"`
4. Push the branch: `git push origin feature/my-improvement`
5. Open a pull request

If the project is useful to you, a ⭐ star goes a long way. Bug reports and suggestions are just as valuable.

---

## 👤 Author

<div align="center">

**KARABO KOSI**
Cybersecurity Practitioner · Penetration Tester · Bug Bounty Hunter

<a href="https://github.com/whoiskay404"><img src="https://img.shields.io/badge/GitHub-whoiskay404-181717?style=for-the-badge&logo=github" alt="GitHub profile"></a>
<a href="https://whoiskay.vercel.app"><img src="https://img.shields.io/badge/Portfolio-Visit-00A884?style=for-the-badge&logo=vercel&logoColor=white" alt="Portfolio"></a>

<br>

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:071A17,50:075B49,100:00D9A6&height=130&section=footer" alt="KAYSOCIETY footer graphic" width="100%">

**KAYSOCIETY**

*Reconnaissance is the foundation of offensive security.*

<sub>Built with Python. Focused on security engineering.</sub>

</div>
