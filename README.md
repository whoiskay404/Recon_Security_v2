::: {align="center"} <img src="assets/hacker.png" alt="KAYSOCIETY Recon Security banner" width="100%">{=html}
<br>{=html}
<a href="https://github.com/whoiskay404/Recon_Security">{=html} <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=24&duration=2800&pause=900&color=00D9A6&center=true&vCenter=true&width=760&lines=RECON+SECURITY;ATTACK+SURFACE+RECONNAISSANCE;DISCOVER.+ANALYSE.+PRIORITISE." alt="Animated Recon Security heading">{=html} </a>{=html}
<p>
<strong>{=html}Advanced Reconnaissance and Attack Surface Discovery Framework</strong>{=html}
</p>
<p>
<a href="https://github.com/whoiskay404/Recon_Security/stargazers">{=html} <img src="https://img.shields.io/github/stars/whoiskay404/Recon_Security?style=for-the-badge&logo=github&label=STARS&color=111827" alt="GitHub stars">{=html} </a>{=html} <a href="https://github.com/whoiskay404/Recon_Security/network/members">{=html} <img src="https://img.shields.io/github/forks/whoiskay404/Recon_Security?style=for-the-badge&logo=github&label=FORKS&color=111827" alt="GitHub forks">{=html} </a>{=html} <a href="https://github.com/whoiskay404/Recon_Security/blob/main/LICENSE">{=html} <img src="https://img.shields.io/badge/LICENSE-MIT-00A884?style=for-the-badge" alt="MIT license">{=html} </a>{=html} <img src="https://img.shields.io/badge/PYTHON-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3">{=html} <img src="https://img.shields.io/badge/SECURITY-RECONNAISSANCE-111827?style=for-the-badge&logo=owasp&logoColor=white" alt="Security reconnaissance">{=html}
</p>
<p>
<a href="https://github.com/whoiskay404">{=html}GitHub</a>{=html}   /   <a href="https://whoiskay.vercel.app">{=html}Developer portfolio</a>{=html}
</p>
:::
Overview
Recon_Security is a multi-threaded reconnaissance framework built for penetration testers, bug bounty researchers and security practitioners.
It brings multiple reconnaissance and analysis stages into one workflow, helping assess an authorised target's external attack surface. Its capabilities cover subdomain discovery, live host detection, port scanning, URL collection, JavaScript analysis, endpoint extraction, parameter discovery and selected security checks.
The framework combines native Python functionality with optional external tools. Results are organised into output files and generated reports to support further manual investigation.
Built for repeatable reconnaissance, practical security workflows and actionable visibility into exposed assets.
Capabilities
Asset discovery
Subdomain enumeration using Subfinder, crt.sh, brute force and permutations.
Live host detection through httpx or native Python HTTP probing.
Native Python scanning of 28 common ports.
Web and application reconnaissance
URL discovery using Katana, Wayback CDX and crawling.
JavaScript file discovery and analysis.
Endpoint extraction from JavaScript, including absolute and relative paths.
Parameter discovery, fuzzing and reflection checks.
Security checks and analysis
JavaScript secret-pattern detection using 30+ regular-expression patterns and entropy analysis.
XSS reflection indicators using multiple test payloads.
Subdomain takeover candidate detection using 30+ fingerprints.
Open redirect checks.
CORS configuration checks.
HTTP security-header auditing.
Technology stack and WAF fingerprinting.
Vulnerability hints for IDOR, LFI and redirect-related attack surfaces.
Prioritisation and reporting
Target prioritisation through risk scoring.
Optional Nuclei integration.
HTML, JSON and text report generation.
Important: Automated results are leads for investigation, not proof that a vulnerability is exploitable. Validate findings manually and within the approved testing scope.
Installation
Requirements
Python 3
Git
Linux environment recommended
Internet connectivity
Optional external reconnaissance tools
1. Clone the repository
git clone https://github.com/whoiskay404/Recon_Security.git
cd Recon_Security
2. Run the installer
chmod +x install.sh
./install.sh
Usage
Replace example.com with a domain you own or are explicitly authorised to assess.
Basic reconnaissance
python3 recon.py example.com
Multi-threaded scan with Nuclei
python3 recon.py example.com --threads 20 --nuclei
Native Python mode
python3 recon.py example.com --no-external
Performance guidance
The default thread count is 15. Start with a conservative value and adjust it according to target rules, network conditions and system resources. Respect programme rate limits and avoid disruptive testing.
Command-line options
Option                  Description             Default
--threads N           Threads used per module 15
--timeout N           HTTP request timeout in 8 seconds
--wordlist FILE       Additional subdomain    --- wordlist
--output DIR          Directory for           output reconnaissance output
--reports DIR         Directory for generated reports reports
--nuclei              Enable Nuclei           Disabled vulnerability scanning
--no-external         Use native Python       Disabled functionality without
external Go tools
--quiet               Reduce terminal output  Disabled
--verbose             Display additional      Disabled execution details
Optional integrations
Recon_Security can use the following external utilities to extend its capabilities:
Tool                                                         Purpose
Subfinder   Subdomain enumeration
httpx           HTTP probing
Katana         Web crawling
Nuclei         Template-based vulnerability scanning
dnspython                      DNS resolution
Availability and behaviour depend on the installed versions and the framework's configuration. The --no-external option is provided for native Python operation.
Output structure
Recon_Security writes its findings to the configured output and reports directories.
output/
File                Description
subdomains.txt    Discovered subdomains live.txt          Hosts responding to HTTP probing ports.txt         Open-port results urls.txt          Collected URLs js.txt            Discovered JavaScript files endpoints.txt     Extracted endpoints params.txt        Parameterised URLs param_fuzz.txt    Parameter discovery results xss.txt           XSS reflection indicators redirects.txt     Open redirect candidates cors.txt          CORS configuration findings headers.txt       HTTP security-header results takeover.txt      Potential subdomain takeover candidates secrets.txt       Potentially exposed secrets tech.txt          Technology fingerprints waf.txt           WAF detection results interesting.txt   Interesting paths hints.txt         Vulnerability indicators priority.txt      Prioritised targets risk.txt          Risk summary nuclei.txt        Nuclei findings, when enabled
reports/
File                   Description
target_report.html   Visual reconnaissance report target_report.json   Structured machine-readable report target_report.txt    Text-based risk summary
Open the HTML report
firefox reports/target_report.html
If your browser or report filename differs, open the generated HTML file from the reports/ directory.
Workflow
The framework organises reconnaissance into a sequence of stages:
flowchart TD
    A["Authorised target"] --> B["Subdomain discovery"]
    B --> C["Live host detection"]
    C --> D["Port scanning"]
    D --> E["URL and JavaScript discovery"]
    E --> F["Endpoint and parameter analysis"]
    F --> G["Security checks"]
    G --> H["Risk prioritisation"]
    H --> I["HTML, JSON and text reports"]
Terminal preview
Illustrative example of the scan stages:
RECON_SECURITY

[+] Subdomain enumeration
[+] Live host detection
[+] Port scanning
[+] URL discovery
[+] JavaScript analysis
[+] Endpoint extraction
[+] Parameter discovery
[+] Security checks
[+] Target prioritisation
[+] Report generation

----------------------------------------
SCAN COMPLETED
Target: example.com
Reports: reports/
----------------------------------------
Screenshots
The following screenshots show reconnaissance output and report examples.
Reconnaissance execution
<p align="center">
<img src="https://github.com/user-attachments/assets/53a9f4a9-5a14-454d-b41f-42d5507c0e50" alt="Reconnaissance terminal screenshot 1" width="100%">{=html} <img src="https://github.com/user-attachments/assets/9257889c-ad7e-4cf8-826a-c71869ddd55b" alt="Reconnaissance terminal screenshot 2" width="100%">{=html} <img src="https://github.com/user-attachments/assets/041b7503-187a-4993-9f30-4cac1f7ad36d" alt="Reconnaissance terminal screenshot 3" width="100%">{=html} <img src="https://github.com/user-attachments/assets/e9ceade9-0b7e-420d-8ad5-a08bc8e1b790" alt="Reconnaissance terminal screenshot 4" width="100%">{=html} <img src="https://github.com/user-attachments/assets/a0687e4c-e994-4767-8849-30f93f66056b" alt="Reconnaissance terminal screenshot 5" width="100%">{=html} <img src="https://github.com/user-attachments/assets/1a7d7fb7-a7ef-4d4e-9759-3a1b0d9407f6" alt="Reconnaissance terminal screenshot 6" width="100%">{=html} <img src="https://github.com/user-attachments/assets/4b77a622-8562-4863-96e7-1fa3e6fa0bc0" alt="Reconnaissance terminal screenshot 7" width="100%">{=html}
</p>
Generated HTML reports
<p align="center">
<img src="https://github.com/user-attachments/assets/d9b44d4a-d199-4f41-8e2e-325cd9a3e28c" alt="Generated HTML report screenshot 1" width="100%">{=html} <img src="https://github.com/user-attachments/assets/00073c57-f57d-4322-a664-be0d0c551420" alt="Generated HTML report screenshot 2" width="100%">{=html}
</p>
Responsible use
Recon_Security is intended for educational use and authorised security assessments.
Only scan assets you own or have explicit permission to test.
Follow the scope and rules of engagement of each penetration test or bug bounty programme.
Respect rate limits and testing restrictions.
Do not attempt to access, modify or disrupt systems outside the authorised scope.
Treat automated detections as unverified until manually validated.
The developer is not responsible for unauthorised or unlawful use of this software.
Development roadmap
Potential areas for future development include:
A web-based reconnaissance dashboard.
PDF report export.
Expanded asset correlation.
Additional vulnerability analysis.
Improved detection and reporting workflows.
Author
::: {align="center"} <strong>{=html}KARABO KOSI</strong>{=html}
Cybersecurity Practitioner · Penetration Tester · Bug Bounty Hunter
<a href="https://github.com/whoiskay404">{=html} <img src="https://img.shields.io/badge/GitHub-whoiskay404-181717?style=for-the-badge&logo=github" alt="GitHub profile">{=html} </a>{=html} <a href="https://whoiskay.vercel.app">{=html} <img src="https://img.shields.io/badge/Portfolio-Visit-00A884?style=for-the-badge&logo=vercel&logoColor=white" alt="Portfolio">{=html} </a>{=html} :::
Support and contributions
If you find the project useful, consider:
Starring the repository.
Forking the project.
Opening an issue to report a bug.
Suggesting an improvement.
Contributing through a pull request.
::: {align="center"} <img src="https://capsule-render.vercel.app/api?type=waving&color=0:071A17,50:075B49,100:00D9A6&height=130&section=footer" alt="KAYSOCIETY footer graphic" width="100%">{=html}
<strong>{=html}KAYSOCIETY</strong>{=html}
<p>
Reconnaissance is the foundation of offensive security.
</p>
<sub>{=html}Built with Python. Focused on security engineering.</sub>{=html} :::
