#!/usr/bin/env python3

import argparse
import html as _html
import json
import math
import os
import random
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import traceback
import urllib.parse
import urllib3
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import requests
from colorama import Fore, Style, init
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
init(autoreset=True)

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

VERSION = "2.0"
START = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"


class C:
    target = ""
    threads = 15
    timeout = 8
    output = "output"
    reports = "reports"
    wordlist = None
    external = True
    nuclei = False
    verbose = False
    quiet = False


SESSION = None
LIVE = {}
RESULTS = {}


def ok(msg):
    if not C.quiet:
        print(Fore.GREEN + "[+] " + msg)


def info(msg):
    if not C.quiet:
        print(Fore.CYAN + "[*] " + msg)


def warn(msg):
    if not C.quiet:
        print(Fore.YELLOW + "[!] " + msg)


def err(msg):
    if not C.quiet:
        print(Fore.RED + "[-] " + msg)


def norm_domain(d):
    d = (d or "").strip().lower().rstrip(".").rstrip("/")
    d = re.sub(r"^[a-z][a-z0-9+\-.]*://", "", d)
    d = d.split("/")[0]
    d = d.split("@")[-1]
    if ":" in d:
        d = d.split(":")[0]
    d = d[4:] if d.startswith("www.") else d
    if not re.fullmatch(r"[a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?)+", d):
        raise ValueError(f"Invalid target domain: {d}")
    return d


def in_scope(host):
    host = (host or "").lower().split(":")[0]
    return host == C.target or host.endswith("." + C.target)


def url_host(url):
    try:
        return (urllib.parse.urlsplit(url).hostname or "").lower()
    except Exception:
        return ""


def uniq(items):
    seen = set()
    out = []
    for it in items:
        if it and it not in seen:
            seen.add(it)
            out.append(it)
    return out


def read_lines(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return [l.strip() for l in f if l.strip()]
    except Exception:
        return []


def write_lines(path, lines):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", errors="ignore") as f:
        for l in uniq(lines):
            f.write(l.rstrip("\n") + "\n")


def store(key, lines, ext=".txt"):
    lines = uniq([str(l) for l in lines])
    RESULTS[key] = lines
    write_lines(os.path.join(C.output, key + ext), lines)


def wpath(name):
    return os.path.join(C.output, name)


def tool(name):
    return shutil.which(name)


def run_tool(cmd, timeout=900):
    if not C.external:
        return None
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return p.stdout or ""
    except Exception:
        return None


def entropy(s):
    if not s:
        return 0.0
    freq = {}
    for ch in s:
        freq[ch] = freq.get(ch, 0) + 1
    return -sum((c / len(s)) * math.log2(c / len(s)) for c in freq.values())


def build_session():
    s = requests.Session()
    retry = Retry(
        total=2,
        backoff_factor=0.3,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "HEAD", "POST"],
    )
    adapter = HTTPAdapter(max_retries=retry, pool_connections=50, pool_maxsize=50)
    s.mount("http://", adapter)
    s.mount("https://", adapter)
    s.headers.update({"User-Agent": USER_AGENT, "Accept": "*/*", "Accept-Language": "en-US,en;q=0.9"})
    return s


def run_pool(fn, items, threads=None):
    threads = threads or C.threads
    lock = threading.Lock()
    results = []

    def worker(item):
        try:
            res = fn(item)
        except Exception:
            res = None
        if res:
            with lock:
                results.append(res)

    with ThreadPoolExecutor(max_workers=threads) as ex:
        for _ in ex.map(worker, items):
            pass
    return results


def title_of(text):
    m = re.search(r"<title[^>]*>(.*?)</title>", text or "", re.I | re.S)
    if not m:
        return ""
    t = re.sub(r"\s+", " ", _html.unescape(m.group(1))).strip()
    return t[:90]


def run_step(name, func):
    info(f"{name} ...")
    start = time.time()
    ok_flag = True
    try:
        func()
    except KeyboardInterrupt:
        raise
    except Exception as e:
        ok_flag = False
        err(f"{name} failed: {e}")
        if C.verbose:
            traceback.print_exc()
    dur = time.time() - start
    mark = (Fore.GREEN + "SUCCESS") if ok_flag else (Fore.RED + "FAILED")
    print(Fore.WHITE + f"    [{mark}] {dur:.1f}s\n")
    return ok_flag


def section(title):
    print(Fore.MAGENTA + "\n" + "=" * 56)
    print(Fore.MAGENTA + "   " + title)
    print(Fore.MAGENTA + "=" * 56)


def show_banner():
    print(Fore.CYAN + r"""
██╗  ██╗ █████╗ ██╗   ██╗███████╗ ██████╗  ██████╗██╗███████╗████████╗██╗   ██╗
██║ ██╔╝██╔══██╗╚██╗ ██╔╝██╔════╝██╔═══██╗██╔════╝██║██╔════╝╚══██╔══╝╚██╗ ██╔╝
█████╔╝ ███████║ ╚████╔╝ ███████╗██║   ██║██║     ██║█████╗     ██║    ╚████╔╝
██╔═██╗ ██╔══██║  ╚██╔╝  ╚════██║██║   ██║██║     ██║██╔══╝     ██║     ╚██╔╝
██║  ██╗██║  ██║   ██║   ███████║╚██████╔╝╚██████╗██║███████╗   ██║      ██║
╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝   ╚══════╝ ╚═════╝  ╚═════╝╚═╝╚══════╝   ╚═╝      ╚═╝
""")
    print(Fore.GREEN + "        KAYSOCIETY | Advanced Recon Framework v" + VERSION)
    print(Fore.YELLOW + "        Author: Karabo Kosi")
    print(Fore.CYAN + "        Fast | Passive+Active | Multi-Engine")
    print(Fore.CYAN + "=" * 56 + "\n")


def tools_available():
    info("External tool availability:")
    for t in ("subfinder", "httpx", "katana", "nuclei", "dnsx"):
        p = tool(t)
        state = Fore.GREEN + "installed" if p else Fore.RED + "missing (fallback: pure python)"
        print(Fore.WHITE + f"    {t:<10} {state}")
    print()


COMMON_SUBS = (
    "www mail remote blog webmail server ns1 ns2 ns3 smtp secure admin portal gateway intranet vpn test dev "
    "staging stg stage api web wap m mx cpanel autodiscover autoconfig ftp sftp git github gitlab jira "
    "confluence dns pop imap mysql db dbsrv owa exchange sharepoint helpdesk support cdn static assets img "
    "images media download downloads shop store cart checkout billing pay payment app apps prod production "
    "qa uat beta alpha demo sandbox training wiki docs status health monitor logs grafana kibana jenkins "
    "nexus docker registry harbor k8s kubernetes rancher ldap radius ntp time news video files file cloud "
    "s3 backups backup old new preview edge origin auth sso idp oauth login signup register members "
    "community forum chat teams calendar mail2 web2 gate vpn1 vpn2 vpn3 vpn4 vpn5 mailhost mx1 mx2 "
    "webmail2 mailserver mailgw relay spf dmarc autodiscover autoconfig securemail ssl tls vpn gateway "
    "internal extranet partner hr erp crm cms blog2 test2 dev2 stage2 demo2 sandbox2 staging2 admin2 "
    "panel cp control plesk cloudflare proxmox unraid nas synology vmware esxi kvm hyperv"
).split()

PERMS = (
    "dev stage staging test qa prod admin api beta internal uat demo sandbox pre old new backup cdn www m "
    "mobile web app secure shop preview edge origin auth sso panel"
).split()

PARAMS = (
    "id page p q query search term keyword category type sort order limit offset user user_id userid name "
    "email phone token key api_key apikey api-key redirect url next return return_to file path view action "
    "mode lang callback data page_size per_page dir f"
).split()

INTERESTING_PATHS = (
    "/admin /login /dashboard /config /backup /uploads /images /static /assets /swagger /api-docs /graphql "
    "/health /healthz /status /.env /.git/config /robots.txt /sitemap.xml /wp-admin /wp-login.php "
    "/server-status /console /debug /actuator /v2/api-docs /v3/api-docs /server-info /test /dev /debug/pprof "
    "/actuator/env /actuator/health /metrics /prometheus /api /api/v1 /api/v2 /auth /oauth/token "
    "/.well-known/security.txt /manifest.json /service-worker.js /phpinfo.php /info.php /test.php"
).split()

COMMON_PORTS = [
    (21, "ftp"), (22, "ssh"), (23, "telnet"), (25, "smtp"), (53, "dns"), (80, "http"),
    (110, "pop3"), (143, "imap"), (443, "https"), (445, "smb"), (993, "imaps"), (995, "pop3s"),
    (1433, "mssql"), (1521, "oracle"), (2049, "nfs"), (2375, "docker"), (3306, "mysql"),
    (3389, "rdp"), (5432, "postgres"), (5900, "vnc"), (5985, "winrm"), (6379, "redis"),
    (8080, "http-proxy"), (8443, "https-alt"), (8888, "http"), (9200, "elasticsearch"),
    (11211, "memcached"), (27017, "mongodb"),
]

XSS_PAYLOADS = [
    "<script>zreconprobe_alert()</script>",
    "<svg/onload=zreconprobe()>",
    "\"><img src=x onerror=zreconprobe()>",
    "';alert(zreconprobe)//",
    "<img src=x onerror=zreconprobe()>",
]

REDIRECT_PAYLOADS = ["//evil.com", "https://evil.com", "//evil.com/", "/\\/evil.com", "///evil.com", "%2F%2Fevil.com"]

SECRET_PATTERNS = {
    "AWS Access Key": r"\b((?:AKIA|ASIA)[0-9A-Z]{16})\b",
    "AWS Secret Key": r"(?i)(?:aws[_-]?secret[_-]?access[_-]?key|AWS_SECRET_ACCESS_KEY|SecretKey|secret[_-]?key)\s*[:=]\s*[\"']?([A-Za-z0-9+/]{40})[\"']?",
    "Google API Key": r"\b(AIza[0-9A-Za-z\-_]{35})\b",
    "GCP OAuth Client": r"\b([0-9]+-[0-9A-Za-z_]{32}\.apps\.googleusercontent\.com)\b",
    "Stripe Live Secret": r"\b((?:sk|rk)_live_[0-9a-zA-Z]{16,})\b",
    "Stripe Publishable": r"\b(pk_live_[0-9a-zA-Z]{16,})\b",
    "GitHub Token": r"\b((?:ghp|gho|ghu|ghs|ghr)_[0-9a-zA-Z]{36,})\b",
    "GitHub PAT": r"\b(github_pat_[0-9a-zA-Z_]{22,})\b",
    "Slack Token": r"\b(xox[baprs]-[0-9]+-[0-9a-zA-Z\-]{10,})\b",
    "Slack Webhook": r"https://hooks\.slack\.com/services/T[0-9A-Za-z_]{8,}/B[0-9A-Za-z_]{8,}/[0-9A-Za-z_]{24,}",
    "Twilio API Key": r"\b(SK[0-9a-fA-F]{32})\b",
    "Twilio SID": r"\b(AC[0-9a-fA-F]{32})\b",
    "SendGrid Key": r"\b(SG\.[0-9A-Za-z\-_]{22}\.[0-9A-Za-z\-_]{43})\b",
    "Mailgun Key": r"\b(key-[0-9a-zA-Z]{32})\b",
    "Mailchimp Key": r"\b([0-9a-f]{32}-us[0-9]{1,2})\b",
    "Shopify Access": r"\b(shpat_[0-9a-fA-F]{32})\b",
    "DigitalOcean Token": r"\b(dop_v1_[0-9a-f]{64})\b",
    "npm Token": r"\b(npm_[0-9a-zA-Z]{36})\b",
    "PyPI Token": r"\b(pypi-AgEIcHlwaS5vcmc[0-9A-Za-z\-_]{50})\b",
    "OpenAI Key": r"\b(sk-(?:proj-)?[0-9a-zA-Z]{20,})\b",
    "Facebook Token": r"\b(EAACEdEose0cBA[0-9A-Za-z]+)\b",
    "Twitter Key": r"\b([1-9][0-9]+-[0-9a-zA-Z]{40})\b",
    "Telegram Bot Token": r"\b([0-9]{8,10}:AA[0-9a-zA-Z\-_]{33})\b",
    "Google OAuth Token": r"\b(ya29\.[0-9A-Za-z\-_]+)\b",
    "Square Access": r"\b(sq0atp-[0-9A-Za-z\-_]{22,})\b",
    "Private Key": r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----",
    "JWT": r"\b(eyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,})\b",
    "Bearer Token": r"(?i)\bbearer\s+([A-Za-z0-9._~+/=-]{20,})\b",
    "Basic Auth": r"(?i)\bbasic\s+([A-Za-z0-9+/]{16,}={0,2})\b",
    "Firebase URL": r"\b([0-9a-zA-Z-]+\.firebaseio\.com)\b",
    "Azure Storage": r"(?i)AccountKey=([A-Za-z0-9+/=]{80,})",
    "Generic API Key": r"(?i)\b(?:api[_-]?key|apikey|api[_-]?secret|client[_-]?secret|access[_-]?token|auth[_-]?token|private[_-]?token)\s*[:=]\s*[\"']?([A-Za-z0-9_\-./+=]{16,})[\"']?",
}

TAKEOVER_FP = [
    (r"There isn't a GitHub Pages site here", "GitHub Pages"),
    (r"NoSuchBucket", "AWS S3"),
    (r"The specified bucket does not exist", "AWS S3"),
    (r"Bucket not found", "AWS S3"),
    (r"No such bucket", "GCS"),
    (r"No such app", "Heroku"),
    (r"There's nothing here, yet", "Heroku"),
    (r"herokucdn.com/error-pages/no-such-app", "Heroku"),
    (r"The specified resource does not exist", "Azure"),
    (r"No website hosting configured", "Azure"),
    (r"This domain is not connected", "Cargo"),
    (r"project not found", "Surge.sh"),
    (r"The thing you were looking for is no longer here", "Ghost"),
    (r"Domain not configured", "Squarespace"),
    (r"No Such Account", "Squarespace"),
    (r"Help Center Closed", "Zendesk"),
    (r"Whatever you were looking for doesn't currently exist at this address", "Tumblr"),
    (r"The repository you are looking for could not be found", "Bitbucket"),
    (r"404 error unknown site!", "Pantheon"),
    (r"Do you want to register", "Wordpress.com"),
    (r"Sorry, this shop is currently unavailable", "Shopify"),
    (r"Fastly error: unknown domain", "Fastly"),
    (r"cannot GET /", "Fastly"),
    (r"This domain is not pointing to an existing project", "Vercel"),
    (r"No applications found for this hostname", "DigitalOcean"),
    (r"Domain not found", "DigitalOcean"),
    (r"Site not found - this domain is not configured", "Cloudflare"),
    (r"Domain not found on this server", "Cloudflare"),
]

WAF_SIGS = {
    "Cloudflare": ["cf-ray", "cloudflare", "cf-chl", "__cfduid"],
    "Akamai": ["akamai", "x-akamai", "akamai-grh"],
    "AWS WAF": ["awswaf", "request blocked", "x-amzn-waf"],
    "Sucuri": ["sucuri", "x-sucuri"],
    "F5 BIG-IP": ["bigipserver", "x-wa-info", "f5"],
    "Imperva": ["imperva", "incapsula", "x-cdn: imperva"],
    "ModSecurity": ["mod_security", "mod security", "owasp"],
    "Barracuda": ["barracuda"],
    "Radware": ["radware", "x-rdwr"],
    "StackPath": ["stackpath"],
    "Fastly": ["fastly"],
    "Varnish": ["x-varnish", "varnish"],
    "Wordfence": ["wordfence"],
    "Comodo": ["comodo", "x-cfw"],
}

SEC_HEADERS = {
    "Content-Security-Policy": "CSP missing",
    "Strict-Transport-Security": "HSTS missing",
    "X-Frame-Options": "Clickjacking protection missing",
    "X-Content-Type-Options": "MIME sniffing protection missing",
    "Referrer-Policy": "Referrer policy missing",
    "Permissions-Policy": "Permissions policy missing",
}


def subdomain_set():
    base = [C.target]
    for key in ("subdomains",):
        base += RESULTS.get(key, []) + read_lines(wpath("subdomains.txt"))
    return uniq([s.lower() for s in base])


def resolve_many(hosts):
    try:
        import dns.resolver
        resolver = dns.resolver.Resolver()
        resolver.lifetime = C.timeout
        have_dns = True
    except ImportError:
        resolver = None
        have_dns = False

    def resolve(h):
        try:
            if have_dns:
                resolver.resolve(h, "A")
            else:
                socket.getaddrinfo(h, 80, socket.AF_INET)
            return h
        except Exception:
            return None

    return run_pool(resolve, hosts, threads=min(C.threads * 4, 128))


def enum_subdomains():
    info("Enumerating subdomains (passive + active)...")
    found = []

    if tool("subfinder"):
        tmp = wpath("_subfinder.txt")
        run_tool(f"subfinder -d {C.target} -silent -all -o {tmp}", 600)
        found += read_lines(tmp)
        if os.path.exists(tmp):
            os.remove(tmp)

    found += crtsh()

    brute = brute_force_subs()
    info(f"    resolving {len(brute)} candidates")
    found += resolve_many(brute)

    base = uniq([s for s in found if in_scope(s)])
    perms = permute_subs(base)
    if perms:
        info(f"    permutation resolving ({len(perms)} candidates)")
        found += resolve_many(perms)

    subs = uniq(sorted(s for s in found if in_scope(s)))
    store("subdomains", subs)
    ok(f"Subdomains discovered: {len(subs)}")


def crtsh():
    out = []
    for q in (f"%.{C.target}", f"*.{C.target}"):
        try:
            r = SESSION.get("https://crt.sh/?q=" + urllib.parse.quote(q) + "&output=json", timeout=C.timeout * 3)
            if r.status_code != 200:
                continue
            data = r.json()
            if not isinstance(data, list):
                continue
            for row in data:
                for field in (row.get("name_value") or "", row.get("common_name") or ""):
                    for n in str(field).split("\n"):
                        n = n.strip().strip("*.").lower()
                        if n and in_scope(n):
                            out.append(n)
        except Exception:
            continue
    return out


def brute_force_subs():
    words = list(COMMON_SUBS)
    if C.wordlist:
        words += read_lines(C.wordlist)
    words = uniq(w.strip().lower().strip(".").split(" ")[0] for w in words if w.strip())
    cands = [f"{w}.{C.target}" for w in words]
    cands += [f"{w}.{C.target}" for w in PERMS if f"{w}.{C.target}" not in cands]
    return cands[:4000]


def permute_subs(subs):
    out = []
    for s in subs:
        if s == C.target:
            continue
        for p in PERMS:
            out.append(f"{p}.{s}")
            out.append(f"{p}-{s}")
    return list(dict.fromkeys(out))[:2500]


def probe(host):
    for scheme in ("https", "http"):
        url = f"{scheme}://{host}"
        try:
            r = SESSION.get(url, timeout=C.timeout, verify=False, allow_redirects=True)
            cookies = [c.split("=")[0] for c in r.headers.get("Set-Cookie", "").split(";") if "=" in c]
            body = r.text[:6000]
            gen = re.search(r'<meta[^>]+name=["\']generator["\'][^>]+content=["\']([^"\']+)', body, re.I)
            LIVE[host] = {
                "host": host,
                "url": r.url or url,
                "status": r.status_code,
                "title": title_of(body),
                "server": r.headers.get("Server", ""),
                "powered": r.headers.get("X-Powered-By", ""),
                "cookies": cookies,
                "generator": gen.group(1).strip() if gen else "",
                "headers": dict(r.headers),
                "body": body,
            }
            return host
        except requests.RequestException:
            continue
    return None


def live_check():
    hosts = uniq(subdomain_set())
    info(f"Checking {len(hosts)} hosts...")
    found = run_pool(probe, hosts, threads=min(C.threads * 2, 60))
    for h in list(LIVE.keys()):
        if h not in found:
            LIVE.pop(h, None)
    urls = [LIVE[h]["url"] for h in found]
    store("live", urls)
    ok(f"Live hosts: {len(found)}")


def port_scan():
    hosts = list(LIVE.keys())[:30]
    if not hosts:
        info("No live hosts to port scan")
        return
    jobs = [(h, p, s) for h in hosts for (p, s) in COMMON_PORTS]
    info(f"Scanning {len(hosts)} hosts x {len(COMMON_PORTS)} ports...")

    def check(item):
        h, p, _ = item
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        try:
            if s.connect_ex((h, p)) == 0:
                return f"{h}:{p}"
            return None
        finally:
            s.close()

    res = run_pool(check, jobs, threads=min(C.threads * 3, 100))
    store("ports", sorted(res))
    ok(f"Open ports: {len(res)}")


def wayback_urls():
    out = []
    hosts = subdomain_set()[:100]
    api = "https://web.archive.org/cdx/search/cdx"
    for host in hosts:
        try:
            r = SESSION.get(api, params={
                "url": f"{host}/*", "output": "json", "fl": "original",
                "filter": "statuscode:200", "collapse": "urlkey", "limit": "2000",
            }, timeout=C.timeout * 3)
            if r.status_code != 200:
                continue
            data = r.json()
            for row in data[1:]:
                u = row[0]
                if u.startswith("http") and in_scope(url_host(u)):
                    out.append(u)
        except Exception:
            continue
    return out


def katana_urls():
    tmp_in = wpath("live.txt")
    tmp_out = wpath("_katana.txt")
    if not tool("katana") or not read_lines(tmp_in):
        return []
    run_tool(f"katana -list {tmp_in} -silent -jc -kf all -o {tmp_out}", 900)
    urls = read_lines(tmp_out)
    if os.path.exists(tmp_out):
        os.remove(tmp_out)
    return urls


def spider():
    seeds = [LIVE[h]["url"] for h in list(LIVE.keys())[:40]]
    found = []
    lock = threading.Lock()
    cap = [1200]

    def visit(url):
        if len(found) >= cap[0]:
            return
        try:
            r = SESSION.get(url, timeout=C.timeout, verify=False, allow_redirects=True)
        except requests.RequestException:
            return
        for m in re.finditer(r'href=["\']([^"\'#]+)', r.text or "", re.I):
            link = urllib.parse.urljoin(url, m.group(1)).split("#")[0]
            if len(link) > 500 or link.startswith(("mailto:", "tel:", "javascript:", "data:")):
                continue
            if url_host(link) and not in_scope(url_host(link)):
                continue
            if url_host(link) and link.startswith("http"):
                with lock:
                    if len(found) < cap[0]:
                        found.append(link)
        rp = urljoin_robots(r.text)
        if rp:
            with lock:
                if len(found) < cap[0]:
                    found.extend(rp)

    run_pool(visit, seeds, threads=min(C.threads * 2, 40))
    return uniq(found)


def urljoin_robots(text):
    dis = re.findall(r"(?m)^Disallow:\s*(.*)$", text or "")
    out = []
    for d in dis:
        d = d.strip()
        if d and not d.startswith(("/", "*")):
            continue
        if d.startswith("/") and d != "/":
            out.append(d)
    return out[:60]


def discover_urls():
    urls = []
    if tool("katana"):
        urls += katana_urls()
    urls += wayback_urls()
    urls += spider()
    urls = uniq(u for u in urls if u.startswith("http") and in_scope(url_host(u)))
    store("urls", urls)
    ok(f"URLs discovered: {len(urls)}")


def extract_js():
    js = []
    for u in RESULTS.get("urls", []) + read_lines(wpath("urls.txt")):
        if re.search(r"\.js(?:\?|$)", u, re.I) and in_scope(url_host(u)):
            js.append(u)
    for host in list(LIVE.keys())[:40]:
        body = LIVE[host].get("body") or ""
        for m in re.finditer(r'<script[^>]+src=["\']([^"\']+)', body, re.I):
            src = urllib.parse.urljoin(LIVE[host]["url"], m.group(1))
            if src.startswith("http") and in_scope(url_host(src)):
                js.append(src)
    js = uniq(js)
    store("js", js)
    ok(f"JS files found: {len(js)}")


def interesting_paths():
    hosts = list(LIVE.keys())[:25]
    jobs = [(h, p) for h in hosts for p in INTERESTING_PATHS]
    info(f"Probing {len(hosts)} hosts x {len(INTERESTING_PATHS)} paths...")

    def check(item):
        host, path = item
        url = LIVE[host]["url"].rstrip("/") + path
        try:
            r = SESSION.get(url, timeout=C.timeout, verify=False, allow_redirects=True)
        except requests.RequestException:
            return None
        size = len(r.content)
        if r.status_code in (200, 301, 302) and size > 0 and r.status_code != 404:
            kind = ""
            if path in ("/.env", "/.git/config", "/actuator", "/actuator/env", "/debug", "/swagger", "/api-docs"):
                kind = " [SENSITIVE]"
            return f"{r.status_code} {size}B {url}{kind}"
        return None

    res = run_pool(check, jobs, threads=min(C.threads * 2, 50))
    store("interesting", sorted(res))
    ok(f"Interesting paths found: {len(res)}")


def param_discovery():
    param_urls = [u for u in RESULTS.get("urls", []) + read_lines(wpath("urls.txt")) if "?" in u and "=" in u]
    params = []
    for u in param_urls:
        qs = u.split("?", 1)[1]
        for kv in qs.split("&"):
            k = kv.split("=", 1)[0].strip()
            if k and k not in params:
                params.append(k)
    store("params", uniq(param_urls))
    store("param_names", params)
    ok(f"Parameterized URLs: {len(param_urls)} | Unique params: {len(params)}")


def param_fuzz():
    bases = list(LIVE.keys())[:40]
    info(f"Fuzzing {len(bases)} hosts with {len(PARAMS)} params...")
    found = []
    lock = threading.Lock()

    def fuzz(host):
        base = LIVE[host]["url"]
        for p in PARAMS:
            url = f"{base}?{p}=zreconprobeval"
            try:
                r = SESSION.get(url, timeout=C.timeout, verify=False)
                if r.status_code in (403, 404):
                    continue
                if "zreconprobeval" in r.text:
                    with lock:
                        found.append(f"{url}  [REFLECTED]")
                else:
                    with lock:
                        found.append(url)
            except requests.RequestException:
                continue

    run_pool(fuzz, bases, threads=min(C.threads * 2, 40))
    store("param_fuzz", uniq(found))
    ok(f"Param fuzz findings: {len(found)}")


def extract_endpoints():
    js = (RESULTS.get("js", []) or read_lines(wpath("js.txt")))[:50]
    endpoints = []
    abs_re = re.compile(r"https?://[^\s\"'`<>\\]+", re.I)
    rel_re = re.compile(r"[\"'`]((?:/|\./|\.\./)[^\s\"'`<>\\]{2,}?)[\"'`]", re.I)
    interesting = re.compile(r"(api|v\d|graphql|upload|download|auth|login|token|search|user|admin|debug|config|swagger|hook|webhook|proxy|redirect)", re.I)

    def fetch(js_url):
        out = []
        try:
            r = SESSION.get(js_url, timeout=C.timeout, verify=False)
        except requests.RequestException:
            return out
        for m in abs_re.findall(r.text):
            if in_scope(url_host(m)):
                out.append(m)
        for m in rel_re.findall(r.text):
            p = urllib.parse.urljoin(js_url, m)
            if p.startswith("http") and in_scope(url_host(p)) and interesting.search(p):
                out.append(p)
        return out

    for res in run_pool(fetch, js, threads=min(C.threads * 2, 30)):
        endpoints.extend(res)
    endpoints = uniq(endpoints)
    store("endpoints", endpoints)
    ok(f"Endpoints extracted from JS: {len(endpoints)}")


def scan_secrets():
    js = (RESULTS.get("js", []) or read_lines(wpath("js.txt")))[:50]
    content_parts = []
    for js_url in js:
        try:
            r = SESSION.get(js_url, timeout=C.timeout, verify=False)
            content_parts.append(r.text[:200000])
        except requests.RequestException:
            continue
    content = "\n".join(content_parts)
    secrets = []
    for name, pattern in SECRET_PATTERNS.items():
        for m in re.findall(pattern, content):
            val = m if isinstance(m, str) else m[0]
            if not val:
                continue
            if name == "Generic API Key":
                if entropy(val) < 3.2 or val.lower() in ("api_key", "secret", "token", "your_api_key", "xxx"):
                    continue
            secrets.append(f"{name}: {val}")
    store("secrets", uniq(secrets))
    ok(f"Secrets found: {len(secrets)}")


def inject_payload(url, payload):
    if "?" in url and "=" in url:
        base, qs = url.split("?", 1)
        parts = qs.split("&")
        k, _, _ = parts[-1].partition("=")
        parts[-1] = f"{k}={payload}"
        return base + "?" + "&".join(parts)
    sep = "&" if "?" in url else "?"
    return url + f"{sep}url={payload}"


def xss_hints():
    targets = []
    for src in ("params", "param_fuzz"):
        for u in RESULTS.get(src, []):
            t = u.split("  [")[0]
            if "=" in t:
                targets.append(t)
    targets = uniq(targets)[:250]
    info(f"Testing {len(targets)} endpoints for reflection...")
    found = []

    def test(url):
        out = []
        for payload in XSS_PAYLOADS:
            try:
                r = SESSION.get(url + payload, timeout=C.timeout, verify=False)
            except requests.RequestException:
                continue
            text = r.text or ""
            if "zreconprobe" in text:
                quoted = urllib.parse.quote(payload[:20])
                ctx = "STRONG" if payload in text else "encoded"
                out.append(f"{url}  [reflected-{ctx}]")
                break
        return out

    for res in run_pool(test, targets, threads=min(C.threads * 2, 40)):
        found.extend(res)
    store("xss", uniq(found))
    ok(f"XSS reflection hints: {len(found)}")


def open_redirect():
    targets = list(LIVE.keys())[:60]
    for u in (RESULTS.get("params", []) or read_lines(wpath("params.txt")))[:150]:
        if "=" in u:
            targets.append(url_host(u))
    targets = uniq(targets)
    found = []

    def test(item):
        out = []
        if in_scope(item):
            url = LIVE.get(item, {}).get("url", "http://" + item)
        else:
            url = item
        for payload in REDIRECT_PAYLOADS[:4]:
            u = inject_payload(url, payload)
            try:
                r = SESSION.get(u, timeout=C.timeout, verify=False, allow_redirects=False)
            except requests.RequestException:
                continue
            loc = r.headers.get("Location", "")
            if r.status_code in (301, 302, 303, 307, 308) and "evil.com" in loc:
                out.append(f"{url}  ->  {loc}")
        return out

    for res in run_pool(test, targets, threads=min(C.threads * 2, 30)):
        found.extend(res)
    store("redirects", uniq(found))
    ok(f"Open redirects: {len(found)}")


def cors_check():
    hosts = list(LIVE.keys())[:60]
    found = []

    def check(host):
        url = LIVE[host]["url"]
        try:
            r = SESSION.get(url, headers={"Origin": "https://evil.com"}, timeout=C.timeout, verify=False, allow_redirects=False)
        except requests.RequestException:
            return None
        acao = r.headers.get("Access-Control-Allow-Origin", "")
        acac = r.headers.get("Access-Control-Allow-Credentials", "")
        if acao == "https://evil.com":
            return f"{url}  [reflective origin + credentials={acac}]"
        if acao and acao != "null" and acao != "http://" + host:
            return f"{url}  [dynamic ACAO={acao}]"
        return None

    res = run_pool(check, hosts, threads=min(C.threads * 2, 30))
    store("cors", [r for r in res if r])
    ok(f"CORS issues: {len([r for r in res if r])}")


def headers_check():
    hosts = list(LIVE.keys())[:60]
    issues = []
    for host in hosts:
        hdrs = LIVE[host].get("headers", {})
        for name, why in SEC_HEADERS.items():
            if name.lower() not in {k.lower() for k in hdrs}:
                issues.append(f"{host}: {name} ({why})")
        for cookie in LIVE[host].get("cookies", []):
            if "session" in cookie.lower() and not hdrs.get("Set-Cookie", "").count("Secure"):
                issues.append(f"{host}: cookie {cookie} missing Secure/HttpOnly check")
    store("headers", uniq(issues))
    ok(f"Security header issues: {len(issues)}")


def fingerprint():
    hosts = list(LIVE.keys())[:60]
    tech = []
    wafs = []
    tech_rules = {
        "PHP": ["PHPSESSID", "X-Powered-By: PHP"],
        "ASP.NET": ["ASP.NET_SessionId", "X-AspNet-Version", "ASPSESSIONID"],
        "Java": ["JSESSIONID", "X-Powered-By: Servlet"],
        "Ruby on Rails": ["_session_id", "X-Powered-By: Phusion"],
        "Node.js/Express": ["connect.sid", "X-Powered-By: Express"],
        "Django": ["csrftoken", "X-Powered-By: Django"],
        "Laravel": ["laravel_session", "X-Powered-By: Laravel"],
        "WordPress": ["wordpress_", "wp-content", "wp-includes"],
        "Drupal": ["Drupal", "SESS"],
        "Joomla": ["joomla", "X-Content-Encoded-By"],
        "NGINX": ["nginx"],
        "Apache": ["Apache"],
        "IIS": ["Microsoft-IIS"],
        "Cloudflare": ["cloudflare"],
        "Fastly": ["fastly"],
        "Varnish": ["varnish"],
        "Go": ["X-Powered-By: Golang", "Go-http"],
    }

    for host in hosts:
        meta = LIVE[host]
        blob = " ".join(str(v) for v in [
            meta.get("server"), meta.get("powered"), meta.get("generator"),
            " ".join(meta.get("cookies", [])), meta.get("headers", {}).get("Via", ""),
        ]).lower()
        body = (meta.get("body") or "").lower()
        for name, needles in tech_rules.items():
            for n in needles:
                if n.lower() in blob or (body and n.lower() in body):
                    tech.append(f"{host}: {name}")
                    break
        for waf, sigs in WAF_SIGS.items():
            for s in sigs:
                if s.lower() in blob or (body and s.lower() in body):
                    wafs.append(f"{host}: {waf}")
                    break

    store("tech", uniq(tech))
    store("waf", uniq(wafs))
    ok(f"Tech fingerprints: {len(set(tech))} | WAF detected: {len(set(wafs))}")


def takeover_check():
    subs = subdomain_set()[:300]
    found = []

    def check(sub):
        for scheme in ("https", "http"):
            try:
                r = SESSION.get(f"{scheme}://{sub}", timeout=C.timeout, verify=False, allow_redirects=True)
                body = r.text or ""
                for pat, service in TAKEOVER_FP:
                    if re.search(pat, body, re.I):
                        return f"{sub}  [takeover-{service}]"
                return None
            except requests.RequestException:
                continue
        return None

    res = run_pool(check, subs, threads=min(C.threads * 2, 40))
    store("takeover", [r for r in res if r])
    ok(f"Takeover candidates: {len([r for r in res if r])}")


def nuclei_scan():
    if not tool("nuclei"):
        warn("nuclei not installed, skipping")
        return
    inp = wpath("live.txt")
    outp = wpath("_nuclei.txt")
    info("Running nuclei (low-high severity)...")
    run_tool(f"nuclei -l {inp} -silent -severity low,medium,high,critical -o {outp}", 1800)
    res = read_lines(outp)
    if os.path.exists(outp):
        os.remove(outp)
    store("nuclei", res)
    ok(f"Nuclei findings: {len(res)}")


def high_value():
    urls = RESULTS.get("urls", []) + read_lines(wpath("urls.txt"))
    urls += RESULTS.get("endpoints", []) + read_lines(wpath("endpoints.txt"))
    urls = uniq(urls)
    keywords = ["admin", "login", "dashboard", "portal", "api", "auth", "oauth", "token", "upload", "graphql", "swagger", "actuator", "config", "backup", "debug", "console", "sso", "idp", "dev", "staging", "test"]
    found = [u for u in urls if any(k in u.lower() for k in keywords)]
    store("high_value", uniq(found))
    ok(f"High-value targets: {len(found)}")


def prioritize():
    urls = RESULTS.get("urls", []) + read_lines(wpath("urls.txt"))
    urls = uniq(urls)
    scored = {}
    for u in urls:
        s = 0
        l = u.lower()
        if any(k in l for k in ("admin", "login", "dashboard", "api", "auth", "oauth")):
            s += 30
        if any(k in l for k in ("user", "account", "profile", "upload", "download")):
            s += 15
        if "=" in u:
            s += 10
        if "?" in u:
            s += 5
        if re.search(r"\.(json|xml|yaml|yml|conf|env|ini|sql|log|bak|old|zip|tar|gz)$", u, re.I):
            s += 20
        if any(k in l for k in ("dev", "staging", "test", "beta", "sandbox")):
            s += 8
        scored[u] = s
    ranked = sorted(scored.items(), key=lambda x: x[1], reverse=True)
    store("priority", [f"[{s}pts] {u}" for u, s in ranked])
    ok(f"Prioritized targets: {len(ranked)}")


def vuln_hints():
    urls = RESULTS.get("urls", []) + read_lines(wpath("urls.txt"))
    urls = uniq(urls)
    hints = []
    for u in urls:
        l = u.lower()
        if "=" in u:
            hints.append(f"Possible parameter injection: {u}")
        if "admin" in l:
            hints.append(f"Admin panel hint: {u}")
        if re.search(r"\.php(?:\?|$)", l):
            hints.append(f"PHP surface: {u}")
        if "id=" in l:
            hints.append(f"IDOR candidate: {u}")
        if re.search(r"\.(asp|aspx)(?:\?|$)", l):
            hints.append(f"ASP.NET surface: {u}")
        if "file=" in l or "path=" in l:
            hints.append(f"LFI/Path traversal candidate: {u}")
        if "redirect=" in l or "return=" in l or "next=" in l:
            hints.append(f"Open redirect candidate: {u}")
        if re.search(r"\.(zip|tar|gz|bak|old|env|sql|log)$", l):
            hints.append(f"Exposed file: {u}")
    store("hints", uniq(hints))
    ok(f"Vulnerability hints: {len(hints)}")


def risk_summary():
    s = len(RESULTS.get("subdomains", []))
    l = len(RESULTS.get("live", []))
    p = len(RESULTS.get("params", []))
    pf = len(RESULTS.get("param_fuzz", []))
    sec = len(RESULTS.get("secrets", []))
    tk = len(RESULTS.get("takeover", []))
    rd = len(RESULTS.get("redirects", []))
    cors = len(RESULTS.get("cors", []))
    hdr = len(RESULTS.get("headers", []))
    intp = len(RESULTS.get("interesting", []))
    nuc = len(RESULTS.get("nuclei", []))

    score = int(s * 0.3 + l * 1 + p * 1.5 + pf * 0.5 + sec * 8 + tk * 12 + rd * 9 + cors * 6 + hdr * 0.3 + intp * 2 + nuc * 10)
    if score < 25:
        risk = "LOW"
    elif score < 60:
        risk = "MEDIUM"
    elif score < 120:
        risk = "HIGH"
    else:
        risk = "CRITICAL"

    lines = [
        f"Target: {C.target}",
        f"Scan date: {START}",
        f"Subdomains: {s}",
        f"Live hosts: {l}",
        f"Parameter URLs: {p}",
        f"Param fuzz findings: {pf}",
        f"Secrets found: {sec}",
        f"Takeover candidates: {tk}",
        f"Open redirects: {rd}",
        f"CORS issues: {cors}",
        f"Header issues: {hdr}",
        f"Interesting paths: {intp}",
        f"Nuclei findings: {nuc}",
        f"Risk Score: {score}",
        f"Risk Level: {risk}",
    ]
    store("risk", lines)
    print()
    print(Fore.MAGENTA + "=" * 56)
    print(Fore.MAGENTA + "   RISK SUMMARY")
    print(Fore.MAGENTA + "=" * 56)
    for line in lines:
        print(Fore.WHITE + "   " + line)
    print(Fore.MAGENTA + "=" * 56 + "\n")


def count(name):
    return len(RESULTS.get(name, []))


def generate_report():
    data = {}
    for k, v in RESULTS.items():
        data[k] = v
    data["_meta"] = {
        "tool": "recon.py",
        "version": VERSION,
        "target": C.target,
        "start": START,
        "finish": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "threads": C.threads,
    }
    write_html(data)
    write_json(data)
    ok("Reports written")


def write_json(data):
    path = os.path.join(C.reports, f"{C.target}_report.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    ok(f"JSON report: {path}")


def html_section(title, items, color="#38bdf8", cap=0):
    if not items:
        return ""
    items = items[:cap] if cap else items
    rows = "".join(f"<li>{_html.escape(str(x))}</li>" for x in items)
    return f'''
    <div class="card">
      <h2 style="border-left:4px solid {color};"><span class="cnt">{len(items)}</span> {_html.escape(title)}</h2>
      <ul>{rows}</ul>
    </div>'''


def write_html(data):
    meta = data.get("_meta", {})
    risk_lines = data.get("risk", [])
    risk = "UNKNOWN"
    for rl in risk_lines:
        if rl.startswith("Risk Level"):
            risk = rl.split(":")[-1].strip()
    risk_color = "#22c55e" if risk == "LOW" else "#eab308" if risk == "MEDIUM" else "#ef4444" if risk == "HIGH" else "#7f1d1d"

    counts = []
    for k in ("subdomains", "live", "ports", "urls", "js", "endpoints", "params", "param_fuzz", "xss", "redirects", "cors", "headers", "secrets", "takeover", "tech", "waf", "interesting", "nuclei", "high_value", "priority", "hints"):
        v = data.get(k, [])
        if v:
            counts.append(f'<div class="stat"><b>{len(v)}</b><span>{k}</span></div>')

    live_rows = ""
    for k, v in LIVE.items():
        live_rows += f"<li><b>{v.get('status')}</b> {_html.escape(v.get('url',''))} <em>{_html.escape(v.get('title',''))}</em></li>"

    body = ""
    body += html_section("Live Hosts (with status/title)", live_rows.split("</li>")[:-1] or [], "#22c55e")
    for k in ("subdomains", "ports", "urls", "js", "endpoints", "params", "param_fuzz"):
        body += html_section(k, data.get(k, []), "#38bdf8", 200)
    for k in ("xss", "redirects", "cors", "headers", "interesting", "takeover", "secrets"):
        body += html_section(k, data.get(k, []), "#eab308", 200)
    for k in ("tech", "waf", "nuclei"):
        body += html_section(k, data.get(k, []), "#a855f7", 200)
    for k in ("high_value", "priority", "hints"):
        body += html_section(k, data.get(k, []), "#f97316", 200)

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Recon Report - {_html.escape(meta.get('target',''))}</title>
<style>
body {{ font-family: 'Segoe UI', Arial, sans-serif; background:#0b1220; color:#e2e8f0; margin:0; padding:24px; }}
h1 {{ color:#38bdf8; }}
a {{ color:#38bdf8; }}
.wrap {{ max-width:1100px; margin:0 auto; }}
.risk {{ background:{risk_color}; color:#fff; display:inline-block; padding:6px 18px; border-radius:6px; font-weight:700; }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(160px,1fr)); gap:10px; margin:20px 0; }}
.stat {{ background:#1e293b; border:1px solid #334155; border-radius:10px; padding:14px; text-align:center; }}
.stat b {{ display:block; font-size:28px; color:#38bdf8; }}
.stat span {{ color:#94a3b8; font-size:12px; text-transform:uppercase; }}
.card {{ background:#111c30; border:1px solid #1e2d48; border-radius:10px; padding:14px 18px; margin:14px 0; }}
.card h2 {{ margin:4px 0 10px; font-size:18px; color:#e2e8f0; padding-left:8px; }}
.cnt {{ color:#38bdf8; }}
ul {{ list-style:none; padding:0; margin:0; column-count:2; column-gap:24px; }}
li {{ padding:4px 2px; border-bottom:1px dashed #1e2d48; font-size:13px; word-break:break-all; color:#cbd5e1; }}
li em {{ color:#94a3b8; font-style:normal; font-size:12px; }}
.meta {{ color:#94a3b8; font-size:13px; }}
h3 {{ color:#22c55e; }}
</style></head>
<body><div class="wrap">
<h1>KAYSOCIETY Recon Report</h1>
<p class="meta"><b>Target:</b> {_html.escape(meta.get('target',''))} &nbsp; <b>Started:</b> {meta.get('start','')} &nbsp; <b>Finished:</b> {meta.get('finish','')} &nbsp; <b>Tool:</b> recon.py v{meta.get('version','')}</p>
<span class="risk">RISK: {_html.escape(risk)}</span>
<div class="grid">{''.join(counts)}</div>
{body}
<p class="meta">Generated by recon.py v{meta.get('version','')} - KAYSOCIETY</p>
</div></body></html>"""

    path = os.path.join(C.reports, f"{C.target}_report.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    ok(f"HTML report: {path}")


def dashboard():
    print(Fore.GREEN + "\n" + "=" * 56)
    print(Fore.GREEN + "     KAYSOCIETY FINAL DASHBOARD")
    print(Fore.GREEN + "=" * 56)
    print(Fore.CYAN + f"  Target: {C.target}")
    rows = [
        ("Subdomains", "subdomains"), ("Live Hosts", "live"), ("Open Ports", "ports"),
        ("URLs", "urls"), ("JS Files", "js"), ("Endpoints", "endpoints"),
        ("Param URLs", "params"), ("Param Fuzz", "param_fuzz"), ("XSS Hints", "xss"),
        ("Open Redirects", "redirects"), ("CORS Issues", "cors"), ("Header Issues", "headers"),
        ("Secrets", "secrets"), ("Takeover", "takeover"), ("Interesting Paths", "interesting"),
        ("Nuclei", "nuclei"), ("High Value", "high_value"), ("Priority", "priority"),
        ("Hints", "hints"),
    ]
    for label, key in rows:
        n = count(key)
        color = Fore.YELLOW if n else Fore.WHITE
        print(f"  {color}{label:<18}{n}")
    risk_lines = RESULTS.get("risk", [])
    for rl in risk_lines:
        if rl.startswith("Risk"):
            print(Fore.MAGENTA + f"  {rl}")
    print(Fore.GREEN + "=" * 56 + "\n")
    print(Fore.CYAN + f"  Output: {os.path.abspath(C.output)}")
    print(Fore.CYAN + f"  Reports: {os.path.abspath(C.reports)}")
    print(Fore.RED + "  Tip: Open the HTML report for full analysis")
    print(Fore.GREEN + "=" * 56 + "\n")


def main():
    global SESSION
    parser = argparse.ArgumentParser(description="KAYSOCIETY recon - Advanced Bug Bounty Reconnaissance Framework")
    parser.add_argument("domain", help="Target domain (example.com)")
    parser.add_argument("--threads", type=int, default=15, help="Threads per module (default 15)")
    parser.add_argument("--timeout", type=int, default=8, help="HTTP request timeout in seconds")
    parser.add_argument("--wordlist", help="Extra subdomain wordlist file")
    parser.add_argument("--output", default="output", help="Output directory (default: output)")
    parser.add_argument("--reports", default="reports", help="Reports directory (default: reports)")
    parser.add_argument("--no-external", action="store_true", help="Skip external tools, pure python only")
    parser.add_argument("--nuclei", action="store_true", help="Run nuclei vulnerability scan")
    parser.add_argument("--verbose", action="store_true", help="Show full tracebacks")
    parser.add_argument("--quiet", action="store_true", help="Suppress progress output")
    parser.add_argument("--version", action="version", version=f"recon.py {VERSION}")
    args = parser.parse_args()

    try:
        C.target = norm_domain(args.domain)
    except ValueError as e:
        err(str(e))
        sys.exit(1)

    C.threads = max(1, min(args.threads, 200))
    C.timeout = max(2, args.timeout)
    C.wordlist = args.wordlist
    C.output = args.output
    C.reports = args.reports
    C.external = not args.no_external
    C.nuclei = args.nuclei
    C.verbose = args.verbose
    C.quiet = args.quiet

    os.makedirs(C.output, exist_ok=True)
    os.makedirs(C.reports, exist_ok=True)
    SESSION = build_session()

    show_banner()
    print(Fore.CYAN + f"[TARGET] -> {C.target}")
    print(Fore.WHITE + f"[MODE]   {'External tools + Python fallbacks' if C.external else 'Pure Python only'}")
    print(Fore.WHITE + f"[THREADS] {C.threads}  [TIMEOUT] {C.timeout}s\n")
    tools_available()

    section("RECON PHASE")
    run_step("Subdomain Enumeration", enum_subdomains)
    run_step("Live Host Detection", live_check)
    run_step("Port Scanning", port_scan)

    section("DISCOVERY")
    run_step("URL Discovery", discover_urls)
    run_step("JS Extraction", extract_js)
    run_step("Interesting Path Probing", interesting_paths)

    section("ANALYSIS")
    run_step("Parameter Discovery", param_discovery)
    run_step("Parameter Fuzzing", param_fuzz)
    run_step("JS Endpoint Extraction", extract_endpoints)
    run_step("JS Secret Scanning", scan_secrets)

    section("DETECTION")
    run_step("XSS Reflection Hints", xss_hints)
    run_step("Open Redirect Detection", open_redirect)
    run_step("CORS Misconfiguration Check", cors_check)
    run_step("Security Headers Audit", headers_check)
    run_step("Tech & WAF Fingerprinting", fingerprint)
    run_step("Subdomain Takeover Check", takeover_check)
    if C.nuclei:
        run_step("Nuclei Scan", nuclei_scan)

    section("PRIORITIZATION")
    run_step("High Value Target Detection", high_value)
    run_step("Target Prioritization", prioritize)
    run_step("Vulnerability Hint Engine", vuln_hints)

    section("REPORTING")
    run_step("Risk Analysis", risk_summary)
    run_step("Report Generation", generate_report)

    dashboard()
    ok("Scan completed successfully")


if __name__ == "__main__":
    main()
