"""Fetch international remote jobs that people in the Philippines can apply for, from free public
job feeds, and write data/jobs.json (with exchange rates so the site can show pay in pesos).

Sources (each asks for attribution and a link back, which the site gives):
  - We Work Remotely public RSS feeds  https://weworkremotely.com/remote-job-rss-feed
  - Remote OK public API              https://remoteok.com/api
  - Jobicy public API                 https://jobicy.com/api/jobs

Runs with plain Python 3 (no packages to install). GitHub Actions runs it every hour.
"""
import json
import os
import re
import sys
import html
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

UA = "PinoyRemoteJobs/1.0 (+https://github.com) job feed reader"
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "jobs.json")
MAX_AGE_DAYS = 14

WWR_FEEDS = [
    "https://weworkremotely.com/remote-jobs.rss",
    "https://weworkremotely.com/categories/remote-programming-jobs.rss",
    "https://weworkremotely.com/categories/remote-full-stack-programming-jobs.rss",
    "https://weworkremotely.com/categories/remote-back-end-programming-jobs.rss",
    "https://weworkremotely.com/categories/remote-front-end-programming-jobs.rss",
    "https://weworkremotely.com/categories/remote-devops-sysadmin-jobs.rss",
    "https://weworkremotely.com/categories/remote-design-jobs.rss",
    "https://weworkremotely.com/categories/remote-customer-support-jobs.rss",
    "https://weworkremotely.com/categories/remote-sales-and-marketing-jobs.rss",
    "https://weworkremotely.com/categories/remote-management-and-finance-jobs.rss",
    "https://weworkremotely.com/categories/remote-product-jobs.rss",
    "https://weworkremotely.com/categories/all-other-remote-jobs.rss",
]
REMOTEOK_URL = "https://remoteok.com/api"
JOBICY_URL = "https://jobicy.com/api/jobs?count=100"
# Free daily exchange rates (attribution shown on the site): https://www.exchangerate-api.com/docs/free
FX_URL = "https://open.er-api.com/v6/latest/USD"

# Order matters: the first category whose words match the title wins. Anything else is "Other".
CATEGORIES = [
    ("Virtual assistant & admin", r"virtual assistant|\bva\b|executive assistant|personal assistant|admin|administrative|office manager|receptionist|scheduler|dispatcher|data entry|transcri"),
    ("Customer support", r"customer|support|success|help ?desk|service rep|chat agent|call center|community"),
    ("Software & engineering", r"engineer|developer|devops|\bsre\b|architect|programmer|software|full[- ]?stack|front[- ]?end|back[- ]?end|mobile|ios|android|qa\b|quality assurance|test|security|cloud|infrastructure|platform|blockchain|web3"),
    ("Data & AI", r"data|analyst|analytics|machine learning|\bml\b|\bai\b|scientist|statistic|research"),
    ("Design & creative", r"design|graphic|ux|ui\b|illustrat|creative|art director|animator|motion|video|editor|photo"),
    ("Marketing & content", r"marketing|seo|content|copywrit|writer|social media|brand|growth|communications|\bpr\b|editorial|email"),
    ("Sales & business", r"sales|account executive|business development|\bsdr\b|\bbdr\b|lead gen|appointment setter|partnership|outbound|revenue"),
    ("Product & project", r"product|project|program|scrum|agile|operations|ops\b|coordinator"),
    ("Finance & accounting", r"financ|accountant|accounting|bookkeep|payroll|controller|tax|audit|billing|\bcpa\b"),
    ("HR & recruiting", r"recruit|talent|\bhr\b|human resources|people ops|people partner"),
    ("Healthcare", r"medical|health|clinical|nurse|nursing|dental|pharma|patient|therap|physician"),
    ("Teaching & education", r"teach|tutor|instructor|education|curriculum|trainer|course"),
    ("Legal", r"legal|lawyer|attorney|paralegal|counsel|compliance"),
]

# Which parts of the world a job hires from, read from its location text.
REGIONS = [
    ("Worldwide", r"anywhere|world|global|^remote$|^$"),
    ("North America", r"north america|usa|\bus\b|united states|canada|\bca\b"),
    ("Latin America", r"latin|latam|south america|brazil|mexico|argentina|colombia|chile|peru"),
    ("UK & Ireland", r"\buk\b|united kingdom|england|scotland|ireland|britain"),
    ("Europe", r"europe|\beu\b|emea|germany|france|spain|portugal|netherlands|poland|italy|sweden|nordic|dach|cet\b"),
    ("Asia", r"asia|apac|philippines|india|singapore|malaysia|indonesia|vietnam|thailand|japan|korea|pakistan|bangladesh|china|hong kong|taiwan"),
    ("Oceania", r"oceania|australia|new zealand|\banz\b"),
    ("Africa", r"africa|emea|nigeria|kenya|ghana|egypt|morocco"),
    ("Middle East", r"middle east|mena|uae|dubai|saudi|israel|turkey|qatar|emea"),
]


def regions(where):
    w = (where or "").strip()
    found = [name for name, pat in REGIONS if re.search(pat, w, re.I)]
    return found or ["Other"]


# A country or region other than the Philippines/Asia in the title usually means you must live there.
PLACE_IN_TITLE = re.compile(
    r"\b(usa|united states|canada|uk|united kingdom|emea|latam|europe|benelux|belux|dach|nordics|"
    r"boston|nyc|new york|toronto|bay area|california|texas|london|berlin|paris|"
    r"poland|france|germany|spain|brazil|mexico|australia|us/ca)\b(?!\s*(hours|time|shift|timezone|clients?))",
    re.I,
)
# Jobs that need a language most Filipino applicants don't speak.
OTHER_LANGUAGE = re.compile(
    r"german|french|spanish|dutch|italian|portuguese|japanese|korean|mandarin|cantonese|"
    r"polish|swedish|norwegian|danish|finnish|turkish|arabic|hebrew|russian|czech|greek",
    re.I,
)


def open_to_ph(j):
    """True when a job hires worldwide or in Asia (which includes the Philippines)."""
    reg = regions(j.get("where"))
    return "Worldwide" in reg or "Asia" in reg


def keep(j):
    title = j.get("t", "").strip()
    return bool(title and j.get("u", "").startswith("https://") and open_to_ph(j)
                and not PLACE_IN_TITLE.search(title) and not OTHER_LANGUAGE.search(title))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def clean(text, limit=240):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def category(title):
    for name, pattern in CATEGORIES:
        if re.search(pattern, title, re.I):
            return name
    return "Other"


def iso(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def pay_numbers(lo, hi, cur="USD", per=""):
    """Raw pay for peso conversion on the site: [low, high, currency, period]."""
    try:
        lo, hi = float(lo or 0), float(hi or 0)
    except (TypeError, ValueError):
        return None
    if not lo and not hi:
        return None
    per = (per or "").lower().replace("ly", "").replace("annual", "year").replace("dai", "day")
    return [lo, hi or lo, (cur or "USD").upper(), per or "year"]


def money(lo, hi, cur="USD", per=""):
    try:
        lo, hi = int(float(lo or 0)), int(float(hi or 0))
    except (TypeError, ValueError):
        return ""
    if not lo and not hi:
        return ""
    sym = "$" if cur in ("USD", "", None) else cur + " "
    rng = f"{sym}{lo:,}" if lo == hi or not hi else (f"{sym}{lo:,}-{hi:,}" if lo else f"up to {sym}{hi:,}")
    return rng + (f"/{per}" if per else "")


def from_wwr():
    jobs = []
    for feed in WWR_FEEDS:
        try:
            root = ET.fromstring(get(feed))
        except Exception as e:  # keep going if one feed fails
            print("WWR feed failed:", feed, e, file=sys.stderr)
            continue
        for item in root.iter("item"):
            raw = (item.findtext("title") or "").strip()
            company, _, title = raw.partition(": ")
            if not title:
                company, title = "", raw
            link = (item.findtext("link") or "").strip().split("?")[0]
            when = item.findtext("pubDate") or ""
            try:
                posted = datetime.strptime(when[:25], "%a, %d %b %Y %H:%M:%S").replace(tzinfo=timezone.utc)
            except ValueError:
                posted = datetime.now(timezone.utc)
            region = (item.findtext("region") or "").strip()
            jobs.append({
                "id": "wwr-" + link.rstrip("/").rsplit("/", 1)[-1][:80],
                "t": title, "c": company or "Not named", "p": "",
                "s": "We Work Remotely", "u": link, "posted": iso(posted),
                "where": region or "Remote", "d": clean(item.findtext("description")),
            })
    return jobs


def from_remoteok():
    jobs = []
    try:
        data = json.loads(get(REMOTEOK_URL))
    except Exception as e:
        print("Remote OK failed:", e, file=sys.stderr)
        return jobs
    for j in data[1:] if isinstance(data, list) else []:
        if not isinstance(j, dict) or not j.get("position"):
            continue
        try:
            posted = datetime.fromtimestamp(int(j.get("epoch")), timezone.utc)
        except (TypeError, ValueError):
            posted = datetime.now(timezone.utc)
        jobs.append({
            "id": f"rok-{j.get('id')}",
            "t": j.get("position", ""), "c": j.get("company") or "Not named",
            "p": money(j.get("salary_min"), j.get("salary_max"), "USD", "year"),
            "pn": pay_numbers(j.get("salary_min"), j.get("salary_max"), "USD", "year"),
            "s": "Remote OK", "u": j.get("url") or f"https://remoteok.com/remote-jobs/{j.get('slug', '')}",
            "posted": iso(posted), "where": j.get("location") or "Remote",
            "d": clean(j.get("description")),
        })
    return jobs


def from_jobicy():
    jobs = []
    try:
        data = json.loads(get(JOBICY_URL))
    except Exception as e:
        print("Jobicy failed:", e, file=sys.stderr)
        return jobs
    for j in data.get("jobs", []):
        try:
            posted = datetime.fromisoformat(str(j.get("pubDate")).replace("Z", "+00:00"))
            if posted.tzinfo is None:
                posted = posted.replace(tzinfo=timezone.utc)
        except ValueError:
            posted = datetime.now(timezone.utc)
        jobs.append({
            "id": f"jobicy-{j.get('id')}",
            "t": j.get("jobTitle", ""), "c": j.get("companyName") or "Not named",
            "p": money(j.get("salaryMin"), j.get("salaryMax"), j.get("salaryCurrency") or "USD",
                       (j.get("salaryPeriod") or "").replace("ly", "") if j.get("salaryPeriod") else ""),
            "pn": pay_numbers(j.get("salaryMin"), j.get("salaryMax"), j.get("salaryCurrency") or "USD",
                              j.get("salaryPeriod") or ""),
            "s": "Jobicy", "u": j.get("url", ""), "posted": iso(posted),
            "where": j.get("jobGeo") or "Remote", "d": clean(j.get("jobExcerpt")),
        })
    return jobs


def exchange_rates(old_fx):
    """US dollar rates for pesos and other currencies; refreshed at most every 12 hours."""
    now = datetime.now(timezone.utc)
    if old_fx and old_fx.get("at", "") >= iso(now - timedelta(hours=12)):
        return old_fx
    try:
        data = json.loads(get(FX_URL))
        rates = data.get("rates", {})
        if rates.get("PHP"):
            keepc = ["PHP", "USD", "EUR", "GBP", "AUD", "CAD", "SGD", "NZD", "INR", "CHF", "SEK", "PLN", "BRL", "MXN", "JPY"]
            return {"at": iso(now), "rates": {c: rates[c] for c in keepc if c in rates}}
    except Exception as e:
        print("Exchange rates failed:", e, file=sys.stderr)
    return old_fx or {}


def main():
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=MAX_AGE_DAYS)
    try:
        with open(OUT, encoding="utf-8") as f:
            saved = json.load(f)
        old = {j["id"]: j for j in saved.get("jobs", [])}
        old_fx = saved.get("fx", {})
    except (OSError, ValueError):
        old, old_fx = {}, {}

    fresh = from_wwr() + from_remoteok() + from_jobicy()
    jobs, seen = {}, set()
    for j in fresh:
        title = j["t"].strip()
        if not keep(j):
            continue
        cat = category(title)
        key = (title.lower(), j["c"].lower())
        if key in seen:
            continue
        seen.add(key)
        j["cat"] = cat
        j["reg"] = regions(j.get("where"))
        j["found"] = old.get(j["id"], {}).get("found") or iso(now)
        jobs[j["id"]] = j

    # keep older jobs that dropped out of the feeds but are still under 14 days old
    for jid, j in old.items():
        key = (j.get("t", "").lower(), j.get("c", "").lower())
        if jid not in jobs and key not in seen and j.get("posted", "") >= iso(cutoff) and keep(j):
            seen.add(key)
            j["cat"] = category(j.get("t", ""))
            j["reg"] = regions(j.get("where"))
            jobs[jid] = j

    out = sorted((j for j in jobs.values() if j.get("posted", "") >= iso(cutoff)),
                 key=lambda j: j.get("posted", ""), reverse=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"updated": iso(now), "count": len(out), "fx": exchange_rates(old_fx), "jobs": out}, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Wrote {len(out)} jobs ({len(fresh)} read from the feeds)")
    if not fresh and not old:
        sys.exit(1)


if __name__ == "__main__":
    main()
