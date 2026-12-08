#!/usr/bin/env python3
"""Draws the README panels into assets/*.svg (dark, dot-grid, yellow accent).
Run: python3 assets/build.py   (needs the gh CLI; a nightly GitHub Action runs it too)."""
import datetime as dt
import glob
import hashlib
import json
import os
import re
import subprocess
import textwrap
from xml.sax.saxutils import escape

LOGIN = "ihusnainalii"
W, M = 1200, 48
BG, CARD, LINE, FG, BODY, DIM, ACC, INK = "#0e0e11", "#15151a", "#26262d", "#f1f1ec", "#b9b9c0", "#8d8d96", "#fff500", "#0e0e11"
SANS = "'Schibsted Grotesk',-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# ---------------- CONTENT ----------------
TERMINAL = [  # (kind, text): cmd = prompt line, out = bold, txt = plain, arrow = bullet
    ("cmd", "whoami"),
    ("out", "husnain  ·  principal software engineer  ·  9+ years"),
    ("txt", "I work where mobile engineering meets cloud and DevOps."),
    ("cmd", "cat expertise.txt"),
    ("arrow", "mobile    30+ native and hybrid apps: FinTech, Healthcare, Aviation, AR/VR"),
    ("arrow", "devops    CI/CD and Infrastructure as Code on AWS and Azure"),
    ("arrow", "arch      MVVM-C, Clean, VIPER, TDD. 100K+ users, under 2% crash rate"),
    ("arrow", "security  PCI-DSS and HIPAA infrastructure, shift-left scanning"),
    ("cmd", "cat now.txt"),
    ("arrow", "going deeper on Kubernetes and Platform Engineering"),
    ("arrow", "writing about iOS, cloud and DevOps on Medium"),
]

STEPS = [("Plan", "clean architecture"), ("Build", "Swift · Node · IaC"), ("Test", "TDD and reviews"),
         ("Secure", "Trivy · Gitleaks"), ("Deploy", "GitOps · Blue/Green"), ("Observe", "Prometheus · Grafana")]

IMPACT = [
    ("90%", "Faster releases", "end-to-end CI/CD"),
    ("35%", "Lower infra cost", "serverless migration"),
    ("60%", "Faster provisioning", "infrastructure as code"),
    ("3x", "Deploy frequency", "via GitOps"),
    ("40%", "Less downtime", "proactive observability"),
    ("11", "Microservices", "from one monolith"),
    ("100K+", "Users served", "under 2% crash rate"),
    ("96%", "Stability gain", "Obj-C to Swift"),
    ("30+", "Apps shipped", "native and hybrid"),
    ("4.5+", "App Store rating", "across client apps"),
    ("75%", "Higher code quality", "reviews and TDD"),
    ("3", "Regions served", "Europe · ME · Asia"),
]

PROJECT_GROUPS = [
    ("Cloud & DevOps", [
        ("MongoDB on Kubernetes", "Auto-scaling, highly available production database architecture on EKS.", "EKS · MongoDB · Helm"),
        ("Siemens CIAM", "Enterprise customer identity and access management platform.", "EKS · Keycloak"),
        ("EC2 to Serverless", "Lambda and Fargate modernization that cut infrastructure costs by 35%.", "AWS · Lambda · Fargate"),
        ("StayX Microservices", "Decomposed a monolith into 11 scalable microservices.", "AWS · Docker"),
    ]),
    ("Mobile", [
        ("FinPay", "FinTech payments app.", "Swift · iOS"),
        ("Healthcare Suite", "MediCare+, HealthTrack 360 and PharmaLink: booking, e-commerce and supply chain.", "Swift · iOS"),
        ("Volocopter Pilot", "Aviation and mobility platform.", "Swift · iOS"),
        ("KSC App / KSC TV", "Live sports app and live-stream video platform.", "iOS · tvOS"),
    ]),
]

OSS = [
    ("SwiftNetworkKit", "Composable, protocol-oriented networking layer for Swift. Zero dependencies and Swift 6 strict concurrency. iOS 16+, macOS 13+, tvOS 16+, watchOS 9+, visionOS 1+.", "Swift 6 · Networking · SwiftUI"),
    ("SwiftLocalStorage", "Type-safe local persistence and caching for Swift. Store existing Codable DTOs with SwiftData, no @Model needed. Cache expiry, queries, live observation, migrations.", "SwiftData · Caching · Offline-first"),
    ("LocalConsoleSwift", "On-device debug console for iOS: a draggable, resizable PiP overlay that mirrors print() output and inspects view frames, right inside your live app.", "Swift 6 · Debugging · SwiftUI"),
]

STACK = [
    ("LANGUAGES", "Swift · Objective-C · Python · Bash · Node.js · Dart"),
    ("MOBILE", "SwiftUI · UIKit · Combine · RxSwift · React Native · Flutter · ARKit · CoreML"),
    ("CLOUD", "AWS · Azure · Lambda · Fargate · EKS · S3 · RDS · DynamoDB · Bedrock · SageMaker"),
    ("PLATFORM", "Kubernetes · Docker · Helm · Terraform · Terragrunt · Pulumi · ArgoCD · FluxCD"),
    ("CI/CD", "Jenkins · GitHub Actions · GitLab CI · Xcode Cloud · Fastlane"),
    ("SECURITY", "Vault · Keycloak · SonarQube · Trivy · Gitleaks · OWASP · PCI-DSS · HIPAA"),
    ("DATA & OBS", "PostgreSQL · MongoDB · MySQL · Realm · Firebase · Prometheus · Grafana · Datadog"),
]

CERTS = [
    ("2026", "Claude Certified Architect, Foundations", "Anthropic"),
    ("2025", "AWS Certified DevOps Engineer, Professional", "Amazon Web Services"),
    ("2024", "DevOps with AWS · Composable SwiftUI Architecture Using Redux", "LinkedIn Learning"),
    ("2023", "Software Architecture: From Developer to Architect", "LinkedIn Learning"),
    ("2022", "Scalable App Development & Modular Architecture", "Udemy"),
    ("2017", "Certified iOS Mobile Developer", "eVenture Solutions"),
]

# -----------------------------------------

CSS = """.up{animation:up .7s cubic-bezier(.2,.8,.2,1) both}
@keyframes up{from{opacity:0;transform:translateY(12px)}}
.pop{transform-box:fill-box;transform-origin:center;animation:pop .6s cubic-bezier(.34,1.56,.64,1) .7s both}
@keyframes pop{from{opacity:0;transform:scale(.6)}}
.ty{animation:ty .5s steps(24) both}@keyframes ty{from{clip-path:inset(0 100% 0 0)}}
.bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}
.gr{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}
@keyframes gr{from{transform:scaleY(0)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}"""


def t(x, y, s, size=20, fill=BODY, w=400, mono=False, anchor="start", extra=""):
    return (f'<text x="{x:.0f}" y="{y:.0f}" font-family="{MONO if mono else SANS}" font-size="{size}" font-weight="{w}" '
            f'fill="{fill}" text-anchor="{anchor}" xml:space="preserve" {extra}>{escape(s)}</text>')


def box(x, y, w, h, fill=CARD, stroke=LINE, rx=16, extra=""):
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{rx}" fill="{fill}" stroke="{stroke}" {extra}/>'


def up(i, *parts, step=0.08):
    return f'<g class="up" style="animation-delay:{i * step:.2f}s">' + "".join(parts) + "</g>"


def title(text, note=""):
    out = [up(0, t(M, 72, text, 38, FG, 800, extra='letter-spacing="-1"'))]
    if note:
        out.append(up(1, t(W - M, 70, note, 17, DIM, mono=True, anchor="end")))
    return out


def panel(parts, h, label, w=W):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">\n'
            f'<style>{CSS}</style>\n'
            '<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#1e1e25"/></pattern></defs>\n'
            f'<rect width="{w}" height="{h}" rx="22" fill="{BG}"/><rect width="{w}" height="{h}" rx="22" fill="url(#g)"/>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="21.5" fill="none" stroke="{LINE}"/>\n'
            + "\n".join(parts) + "\n</svg>\n")


def pills(x, y, items, maxw, size=17, first_accent=False):
    """Wrapping mono pills. Returns (parts, bottom y)."""
    out, cx = [], x
    for i, it in enumerate(items):
        w = len(it) * size * 0.6 + 30
        if cx + w > x + maxw:
            cx, y = x, y + size + 32
        out.append(box(cx, y, w, size + 22, CARD, ACC if first_accent and i == 0 else "#2c2c34", rx=(size + 22) // 2))
        out.append(t(cx + w / 2, y + size + 6, it, size, FG, mono=True, anchor="middle"))
        cx += w + 12
    return out, y + size + 22


def hero():
    p = [up(0, box(M, 56, 120, 128, "none", FG, 28, 'stroke-width="7"'),
            t(M + 60, 142, "HA", 62, FG, 800, anchor="middle"), box(M + 28, 76, 64, 8, ACC, ACC, 2))]
    p.append(up(1, t(206, 118, "Hi, I'm", 68, FG, 800, extra='textLength="236" lengthAdjust="spacingAndGlyphs"')))
    p.append(up(2, box(462, 56, 296, 82, ACC, ACC, 12),
                t(476, 118, "Husnain", 68, INK, 800, extra='textLength="268" lengthAdjust="spacingAndGlyphs"')))
    p.append(up(3, t(208, 180, "Principal Software Engineer. I build cloud-native platforms and iOS apps.", 25)))
    pp, _ = pills(208, 214, ["principal software engineer", "devops & platform", "ios architect", "9+ years"], 940, 17, True)
    p.append(up(5, *pp))
    p.append('<g transform="rotate(-5 1015 62)"><g class="pop">' + box(880, 40, 270, 46, ACC, ACC, 8)
             + t(1015, 70, "ihusnainalii.github.io", 18, INK, 700, True, "middle") + "</g></g>")
    return p, 300


def button(text, primary=False):
    w = int(len(text) * 12 + 56)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 56" width="{w}" height="56" role="img" aria-label="{escape(text)}">'
           + box(1, 1, w - 2, 54, ACC if primary else CARD, ACC if primary else "#3a3a42", 14)
           + t(w / 2, 36, text, 20, INK if primary else FG, 700, True, "middle") + "</svg>\n")
    return svg


def follow(kicker, headline, sub, cta):
    return [up(0, t(40, 56, kicker, 18, DIM, 700, True)), up(1, t(40, 118, headline, 44, FG, 800)),
            up(2, t(40, 160, sub, 19, DIM, mono=True)),
            up(3, box(436, 32, 128, 44, ACC, ACC, 10), t(500, 61, cta, 18, INK, 700, True, "middle"))], 196


# ---------------- GitHub numbers ----------------
def fetch():
    today = dt.datetime.now(dt.timezone.utc).date()
    first = today.replace(day=1)
    for _ in range(11):
        first = (first - dt.timedelta(days=1)).replace(day=1)
    cal = "contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}"
    q = ('query{user(login:"%s"){year:contributionsCollection{%s} '
         'months:contributionsCollection(from:"%sT00:00:00Z",to:"%sT23:59:59Z"){%s}}}') % (LOGIN, cal, first, today, cal)
    # check=True: a failed query must stop the build, never redraw the panels with zeros
    u = json.loads(subprocess.run(["gh", "api", "graphql", "-f", f"query={q}"], check=True, capture_output=True, text=True).stdout)["data"]["user"]

    def days(c):
        return {dt.date.fromisoformat(d["date"]): d["contributionCount"]
                for w in c["contributionCalendar"]["weeks"] for d in w["contributionDays"]}
    return u["year"]["contributionCalendar"]["totalContributions"], days(u["year"]), days(u["months"]), first, today


def by_month(days):
    out = {}
    for d, n in days.items():
        out[d.replace(day=1)] = out.get(d.replace(day=1), 0) + n
    return out


def stats(total, year, months, today):
    per_month = by_month(months)
    best_m = max(per_month, key=per_month.get)
    best_d = max(year, key=year.get)
    cards = [(f"{total:,}", "contributions in", "the last year"),
             (f"{per_month[best_m]:,}", "my most productive month,", f"{best_m:%B %Y}"),
             (f"{year[best_d]:,}", "my record for a single day,", f"{best_d.day} {best_d:%b %Y}")]
    p = title("On GitHub", f"redrawn every night · {today.day} {today:%b %Y}")
    for i, (n, a, b) in enumerate(cards):
        x, hot = M + i * 376, i == 0
        p.append(up(i + 2, box(x, 108, 352, 168, ACC if hot else CARD, ACC if hot else LINE),
                    t(x + 24, 182, n, 66, INK if hot else FG, 800, extra='letter-spacing="-2"'),
                    t(x + 24, 224, a, 17, "#3d3b12" if hot else DIM, mono=True),
                    t(x + 24, 250, b, 17, "#3d3b12" if hot else DIM, mono=True)))
    return p, 316


def heatmap(year, today):
    start = today - dt.timedelta(days=(today.weekday() + 1) % 7 + 25 * 7)  # Sunday, 26 weeks back
    span = {d: n for d, n in year.items() if start <= d <= today}
    top = max(span.values(), default=0) or 1
    shades = [CARD, "#3a380f", "#6e6a10", "#b5ad0a", ACC]
    p = [up(0, f'<text x="{M}" y="68" font-family="{SANS}" font-weight="800" fill="{FG}" font-size="38">'
              f'<tspan fill="{ACC}">{sum(span.values()):,}</tspan><tspan font-size="24"> contributions in the last 6 months</tspan></text>')]
    seen = None
    for i in range((today - start).days + 1):
        d = start + dt.timedelta(days=i)
        col, row = divmod(i, 7)
        x, y, n = M + col * 42.5, 128 + row * 42.5, span.get(d, 0)
        if row == 0 and d.month != seen:
            if seen is not None or d.day <= 14:
                p.append(t(x, 112, f"{d:%b}", 16, DIM, mono=True))
            seen = d.month
        level = 0 if n == 0 else min(4, 1 + int(3.999 * (n / top) ** 0.5))
        cell = box(x, y, 38, 38, shades[level], shades[level], 8)
        if n:
            cell += t(x + 19, y + 24, str(n), 12 if n > 99 else 14, INK if level > 2 else FG, 700, True, "middle")
        p.append(up(col, cell, step=0.03))
    p.append(t(M, 460, "contributions per day", 16, DIM, mono=True))
    p.append(t(W - M, 460, "more", 16, DIM, mono=True, anchor="end"))
    for k, c in enumerate(shades):
        p.append(box(990 + k * 22, 446, 17, 17, c, c, 4))
    p.append(t(980, 460, "less", 16, DIM, mono=True, anchor="end"))
    return p, 492


def monthly(months, first, today):
    keys, m = [], first
    while m <= today:
        keys.append(m)
        m = (m + dt.timedelta(days=32)).replace(day=1)
    per_month = by_month(months)
    sums = {k: per_month.get(k, 0) for k in keys}
    top = max(sums.values()) or 1
    p = title("Contributions per month", "last 12 months")
    for i, k in enumerate(keys):
        x, h = M + i * 92 + 8, max(3, 170 * sums[k] / top)
        hot = sums[k] == top
        p.append(f'<g class="gr" style="animation-delay:{0.2 + i * 0.06:.2f}s">{box(x, 304 - h, 76, h, ACC if hot else "#2c2c34", "none", 7)}</g>')
        p.append(up(i, t(x + 38, 292 - h, f"{sums[k]:,}", 17, ACC if hot else FG, 700, True, "middle"),
                    t(x + 38, 334, f"{k:%b}", 17, DIM, mono=True, anchor="middle")))
    return p, 362


# ---------------- content panels ----------------
def terminal():
    rows, y = [], 118
    for i, (kind, text) in enumerate(TERMINAL):
        if kind == "cmd":
            y += 14 if i else 0
            line = t(64, y, "$", 20, ACC, 700, True) + t(92, y, text, 20, FG, 700, True)
        elif kind == "arrow":
            line = t(64, y, "→", 20, DIM, 700, True) + t(92, y, text, 20, "#d9d9d4", mono=True)
        else:
            line = t(64, y, text, 20, FG if kind == "out" else BODY, 700 if kind == "out" else 400, True)
        rows.append(f'<g class="ty" style="animation-delay:{0.3 + i * 0.3:.2f}s">{line}</g>')
        y += 36
    y += 14
    rows.append(t(64, y, "$", 20, ACC, 700, True) + f'<rect class="bl" x="92" y="{y - 18}" width="11" height="22" fill="{ACC}"/>')
    h = y + 62
    frame = [box(24, 24, W - 48, h - 48, "#121217", LINE, 14)]
    frame += [f'<circle cx="{50 + k * 22}" cy="52" r="7" fill="{c}"/>' for k, c in enumerate(["#ff6b6b", "#3a3a42", ACC])]
    frame += [t(600, 58, "husnain@cloud: ~", 16, DIM, mono=True, anchor="middle"),
              f'<line x1="24" y1="78" x2="{W - 24}" y2="78" stroke="{LINE}"/>']
    return frame + rows, h


def now():
    p = [up(0, t(M, 66, "NOW AT ILI DIGITAL GMBH", 17, ACC, 700, True)),
         up(1, t(M, 130, "Principal Software Engineer", 52, FG, 800, extra='letter-spacing="-1.5"')),
         up(2, t(M, 178, "Mobile engineering meets cloud and DevOps: cloud-native platforms, iOS apps,", 22, DIM),
            t(M, 210, "clean testable architecture and automated, secure delivery.", 22, DIM)),
         up(3, t(M, 260, "how I ship", 16, DIM, mono=True))]
    for i, (name, desc) in enumerate(STEPS):
        x = M + i * 186
        p.append(up(4 + i, box(x, 276, 174, 100, CARD, LINE, 12), t(x + 14, 312, f"{i + 1:02d}", 15, DIM, mono=True),
                    t(x + 44, 312, name, 19, FG, 700, True),
                    t(x + 87, 352, desc, 13, DIM, mono=True, anchor="middle")))
    return p, 412


def impact():
    p = title("Impact", "numbers from shipped work")
    for i, (big, label, sub) in enumerate(IMPACT):
        x, y, hot = M + (i % 4) * 280, 108 + (i // 4) * 180, i == 0
        p.append(up(2 + i, box(x, y, 264, 164, ACC if hot else CARD, ACC if hot else LINE),
                    t(x + 22, y + 70, big, 56, INK if hot else FG, 800, extra='letter-spacing="-1.5"'),
                    t(x + 22, y + 110, label, 22, INK if hot else FG, 700),
                    t(x + 22, y + 142, sub, 15, "#3d3b12" if hot else DIM, mono=True), step=0.05))
    return p, 108 + ((len(IMPACT) + 3) // 4) * 180 + 16


def projects():
    p, y, n = title("Selected work", "cloud · mobile"), 118, 0
    for group, items in PROJECT_GROUPS:
        p.append(up(1, t(M, y + 8, group.upper(), 17, ACC, 700, True)))
        y += 26
        for i, (name, desc, tags) in enumerate(items):
            x, cy = M + (i % 2) * 564, y + (i // 2) * 204
            parts = [box(x, cy, 540, 188), t(x + 24, cy + 46, name, 28, FG, 800)]
            parts += [t(x + 24, cy + 82 + j * 28, line, 20) for j, line in enumerate(textwrap.wrap(desc, 48)[:2])]
            parts += pills(x + 24, cy + 132, tags.split(" · "), 500, 15)[0]
            n += 1
            p.append(up(n, *parts))
        y += ((len(items) + 1) // 2) * 204 + 20
    return p, y + 4


def oss_card(name, desc, tags):
    p = [up(0, t(M, 58, name, 32, FG, 800), t(W - M, 56, "view repo →", 18, ACC, 700, True, "end"))]
    lines = textwrap.wrap(desc, 100)[:2]
    p.append(up(1, *[t(M, 96 + j * 28, line, 21) for j, line in enumerate(lines)]))
    p.append(up(2, *pills(M, 146, tags.split(" · "), W - 2 * M, 15)[0]))
    return p, 206


def stack():
    p, y = title("Stack"), 108
    for i, (label, items) in enumerate(STACK):
        pp, bottom = pills(260, y, items.split(" · "), W - M - 260, 17)
        p.append(up(i + 1, t(M, y + 25, label, 17, ACC, 700, True), *pp))
        y = bottom + 20
    return p, y + 24


def certs():
    p, y = title("Credentials"), 108
    for i, (yr, name, org) in enumerate(CERTS):
        p.append(up(i + 1, box(M, y, W - 2 * M, 84, CARD, ACC if i < 2 else LINE, 14),
                    t(M + 26, y + 51, yr, 22, ACC, 700, True), t(M + 130, y + 38, name, 24, FG, 700),
                    t(M + 130, y + 66, org, 16, DIM, mono=True)))
        y += 96
    return p, y + 24


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    total, year, months, first, today = fetch()
    out = {}

    def add(name, built, label, w=W):
        out[name] = panel(built[0], built[1], label, w)

    add("hero", hero(), "Hi, I'm Husnain. Principal Software Engineer building cloud-native platforms and iOS apps.")
    for key, text in [("site", "Portfolio"), ("linkedin", "LinkedIn"), ("medium", "Medium"), ("x", "X"), ("email", "Email"),
                      ("verify-claude", "Verify Claude cert"), ("verify-aws", "Verify AWS cert")]:
        out[f"btn-{key}"] = button(text, key == "site")
    add("follow-li", follow("LINKEDIN", "Let's connect", "Husnain Ali · Riyadh", "follow →"), "Follow on LinkedIn", 600)
    add("follow-medium", follow("MEDIUM", "I write it down", "iOS · cloud · DevOps", "read →"), "Read on Medium", 600)
    add("stats", stats(total, year, months, today), f"{total:,} contributions in the last year")
    add("heatmap", heatmap(year, today), "Contributions per day, last 6 months")
    add("months", monthly(months, first, today), "Contributions per month, last 12 months")
    add("terminal", terminal(), ". ".join(x for _, x in TERMINAL))
    add("now", now(), "Now at ILI DIGITAL GmbH: Principal Software Engineer")
    add("impact", impact(), "Impact: " + ", ".join(f"{a} {b}" for a, b, _ in IMPACT))
    add("projects", projects(), "Selected work: " + ", ".join(n for _, items in PROJECT_GROUPS for n, _, _ in items))
    add("oss-title", (title("Open source", "Swift packages"), 108), "Open source")
    for name, desc, tags in OSS:
        add(f"oss-{name.lower()}", oss_card(name, desc, tags), f"{name}: {desc}")
    add("stack", stack(), "Stack: " + ", ".join(v for _, v in STACK))
    add("certs", certs(), "Credentials: " + ", ".join(n for _, n, _ in CERTS))
    add("writing", (title("Writing", "latest on Medium"), 108), "Latest writing")

    for name, svg in out.items():
        with open(os.path.join(here, f"{name}.svg"), "w") as f:
            f.write(svg)
    # cache-bust: GitHub and browsers cache raw SVGs, so version README references by content hash
    h = hashlib.md5("".join(out[k] for k in sorted(out)).encode()).hexdigest()[:8]
    readme = os.path.join(here, "..", "README.md")
    txt = open(readme).read()
    txt = re.sub(r"(assets/[\w-]+\.svg)(\?v=\w+)?", rf"\1?v={h}", txt)
    open(readme, "w").write(txt)
    print("ok", len(out), "svgs, version", h)


if __name__ == "__main__":
    main()
