"""Draws the project cards in cards/ with the current stars, language and release."""
import base64, json, os, re, textwrap, urllib.request
from html import escape
from pathlib import Path

OWNER = "HyperCriSiS"
BROTON = "Broton-Your-bro-for-Proton"
BRO = f"https://raw.githubusercontent.com/{BROTON}/"
RAW = f"https://raw.githubusercontent.com/{OWNER}/"
LOGOS = "https://cdn.jsdelivr.net/npm/simple-icons@13.21.0/icons/"
# file name: (repository or None, title, description, icon URL or emoji)
CARDS = {
    "tsuyu": (OWNER + "/Tsuyu", "Tsuyu", "Shizuku with per-app access control, timed permissions and reliable start on boot", RAW + "Tsuyu/master/docs/icon.svg"),
    "tsuyu-check": (OWNER + "/Tsuyu-Check", "Tsuyu Check", "Tests on your own phone whether Tsuyu or Shizuku works, and writes a report", RAW + "Tsuyu-Check/main/docs/icon.svg"),
    "opennavbar": (OWNER + "/OpenNavBar", "OpenNavBar", "Navigation bar with your own actions for tap, long press and swipe", RAW + "OpenNavBar/main/fastlane/metadata/android/en-US/images/icon.png"),
    "hardware-buddy": (OWNER + "/Hardware-Buddy", "Hardware Buddy", "Hardware monitor with drive health, sensor warnings and a dashboard", RAW + "Hardware-Buddy/master/docs/images/icon.png"),
    "waterfox-portable": (OWNER + "/waterfox-portable", "Waterfox Portable", "Waterfox that runs from any folder or USB drive and updates itself", "🦊"),
    "sprachverstand": (OWNER + "/Sprachverstand", "Sprachverstand", "Entfernt Gendern aus Webseiten und E-Mails, lokal auf deinem Gerät", RAW + "Sprachverstand/main/docs/assets/sprachverstand-logo.png"),
    "broton": (None, "Broton", "Your bro for Proton: Thunderbird add-ons for Proton Mail and SimpleLogin", BRO + ".github/main/profile/images/broton-logo-transparent-512.png"),
    "all-mail-buddy": (BROTON + "/All-Mail-Buddy", "All Mail Buddy", "Shows the real folder of each message in Proton's All Mail and lets you act on it", BRO + "All-Mail-Buddy/main/src/icons/icon.svg"),
    "sieve-buddy": (BROTON + "/Sieve-Buddy", "Sieve Buddy", "Manages Sieve filters for Proton and any ManageSieve server in Thunderbird", BRO + "Sieve-Buddy/main/addon/icons/icon.svg"),
    "alias-buddy": (BROTON + "/Alias-Buddy", "Alias Buddy", "Sends as a SimpleLogin alias without revealing your real address", BRO + "Alias-Buddy/main/src/icons/icon.svg"),
    "home-assistant-apps": (OWNER + "/Home-Assistant-Apps", "Home Assistant Apps", "Self-hosted services, ready to install in Home Assistant", LOGOS + "homeassistant.svg"),
    "bubble-card-modules": (OWNER + "/Bubble-Card-Modules", "Bubble Card Modules", "Modules that extend Bubble Card on your dashboard", "https://raw.githubusercontent.com/Clooos/Bubble-Card-Tools/main/custom_components/bubble_card_tools/brand/icon.png"),
}
APPS = RAW + "Home-Assistant-Apps/main/"
MODULES = RAW + "Bubble-Card-Modules/main/"
# file name: (title, description, icon URL or emoji, backdrop color or None, file that holds the version)
PARTS = {
    "mcphub": ("MCPHub", "Manages local and remote MCP servers in one place and connects them to AI clients", APPS + "MCPHub/icon.png", "#1f2328", APPS + "MCPHub/config.yaml"),
    "trilium-notes": ("Trilium Notes", "Self-hosted hierarchical notes and personal knowledge base", APPS + "TriliumNext%20Notes/icon.png", None, APPS + "TriliumNext%20Notes/config.yaml"),
    "calibre-aio": ("Calibre AIO", "Finds and downloads books with Shelfmark and manages them in Calibre-Web Automated", APPS + "Calibre%20AIO/icon.png", None, APPS + "Calibre%20AIO/config.yaml"),
    "proton-bridge": ("Proton Bridge", "Proton Mail over IMAP and SMTP for email clients and Home Assistant", APPS + "Proton%20Bridge/icon.png", None, APPS + "Proton%20Bridge/config.yaml"),
    "visual-styling-center": ("Visual Styling Center", "Sizes, spacing, colors and gradients for buttons and sub-buttons", "🎨", None, MODULES + "Visual-Styling-Center/Visual-Styling-Center.md"),
    "badgy-condition-helper": ("Badgy Condition Helper", "Badges, colors, icons and animations that react to conditions", "🔔", None, MODULES + "Badgy-Conditions/Badgy-Conditions.md"),
}
# file name: (width, title, text, logo URL, logo color)
TILES = {
    "firefox": (124, "Firefox", "Add-on", LOGOS + "firefoxbrowser.svg", "#ff7139"),
    "chrome": (124, "Chrome", "Erweiterung", LOGOS + "googlechrome.svg", "#4285f4"),
    "thunderbird": (124, "Thunderbird", "Add-on", LOGOS + "thunderbird.svg", "#0a84ff"),
}
UNFINISHED, EXPERIMENTAL = ("Not yet finished", "#4493f8"), ("Experimental, future uncertain", "#d29922")
# file name: (repository, title, text, status)
DRAFTS = {
    "wormhole": (OWNER + "/Firefox-Theme-Wormhole", "Wormhole", "Seamless theme for Firefox and Waterfox", UNFINISHED),
    "reappzuku": (OWNER + "/ReAppzuku", "ReAppzuku", "Manages background apps on Android", EXPERIMENTAL),
    "pi-hole-client": (OWNER + "/pi-hole-client", "Pi-hole Client", "Unofficial mobile client for Pi-hole", EXPERIMENTAL),
    "request-control-evo": (OWNER + "/Request-Control-Evo", "Request Control Evo", "Firefox extension to control HTTP requests", EXPERIMENTAL),
}
HA_BLUE = "#18bcf2"
FRAMELESS = {"sprachverstand", "firefox", "chrome", "thunderbird"}  # the README draws one frame around these
# file name: section title
HEADINGS = {
    "section-android": "🤖 Android",
    "section-windows": "🖥️ Windows",
    "section-add-ons": "🧩 Browser and Thunderbird add-ons",
    "section-home-assistant": "🏠 Home Assistant",
    "section-work-in-progress": "🚧 Work in progress and experiments",
}
STYLE = """<style>
.head{fill:#1f2328}rect{fill:#fff;stroke:#d1d9e0}.title{fill:#0969da}.text{fill:#59636e}
@media(prefers-color-scheme:dark){rect{fill:#0d1117;stroke:#3d444d}.title{fill:#4493f8}.text{fill:#9198a1}.head{fill:#f0f6fc}}
</style>"""
# A phone shrinks the cards, so below 400 px they switch to a layout with larger text.
PHONE = "<style>.phone{display:none}@media(max-width:400px){.desk{display:none}.phone{display:inline}}</style>"
STAR = "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.75.75 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"


def fetch(url, body=None):
    headers = {"Authorization": "Bearer " + os.environ["GH_TOKEN"]} if body else {}
    with urllib.request.urlopen(urllib.request.Request(url, body, headers), timeout=30) as r:
        return r.read()


def icon(source, x=20, color=None):
    if not source.startswith("http"):
        return f'<text x="{x + 24}" y="60" font-size="38" text-anchor="middle">{source}</text>'
    mime = "image/svg+xml" if source.endswith(".svg") else "image/png"
    raw = fetch(source)
    back = ""
    if color and mime == "image/png":
        back = f'<path d="M{x + 5} 22h38l5 5v38l-5 5h-38l-5-5v-38z" fill="{color}" stroke="{color}" stroke-width="3" stroke-linejoin="round"/>'
    elif color:
        raw = raw.replace(b"<svg ", f'<svg fill="{color}" '.encode(), 1)
    data = base64.b64encode(raw).decode()
    return back + f'<image x="{x}" y="22" width="48" height="48" href="data:{mime};base64,{data}"/>'


def version(url):
    return re.search(r'^\W*version:[\s"*]*([\w.-]+)', fetch(url).decode(), re.I | re.M)[1]


def svg(width, height, body, frame, origin="0 0"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="{origin} {width} {height}" '
            f'font-family="-apple-system,BlinkMacSystemFont,\'Segoe UI\',\'Noto Sans\',Helvetica,Arial,sans-serif">{STYLE}'
            f'{frame}{body}</svg>\n')


def spans(text, x, chars, step):
    return "".join(f'<tspan x="{x}" dy="{step if i else 0}">{escape(l)}</tspan>' for i, l in enumerate(textwrap.wrap(text, chars)))


def card(info, title, text, image, frameless=False, tag=None):
    def layout(css, head, top, size, chars, step, small, y, star):
        foot = ""
        if info:
            lang = info["primaryLanguage"]
            foot = (f'<circle cx="90" cy="{y - 5}" r="6" fill="{lang["color"]}"/><text x="102" y="{y}">{escape(lang["name"])}</text>'
                    f'<path transform="translate({star} {y - 13})" d="{STAR}" fill="#e3b341"/><text x="{star + 22}" y="{y}">{info["stargazerCount"]}</text>')
        elif not tag:
            foot = f'<text x="84" y="{y}">Not affiliated with Proton AG</text>'
        if tag:
            foot += f'<text x="395" y="{y}" text-anchor="end">v{escape(tag.removeprefix("v"))}</text>'
        return (f'<g class="{css}"><text x="84" y="{top - 28}" font-size="{head}" font-weight="600" class="title">{escape(title)}</text>'
                f'<text y="{top}" font-size="{size}" class="text">{spans(text, 84, chars, step)}</text><g font-size="{small}" class="text">{foot}</g></g>')
    frame = "" if frameless else '<rect x=".5" y=".5" width="415" height="147"/>'
    body = PHONE + image + layout("desk", 17, 66, 13.5, 46, 20, 12.5, 128, 190) + layout("phone", 21, 62, 17.5, 37, 22, 15.5, 136, 205)
    return svg(438 if frameless else 420, 134 if frameless else 156, body, frame, "13 7" if frameless else "0 0")


def tile(width, title, text, source, color):
    x = width // 2
    return svg(width, 130, f'<g transform="translate(0 -2)">{icon(source, x - 24, color)}</g><g text-anchor="middle"><text x="{x}" y="92" font-size="13" font-weight="600" class="title">{escape(title)}</text>'
        f'<text x="{x}" y="111" font-size="12" class="text">{escape(text)}</text></g>', "")


def draft(title, text, status):
    label, color = status
    def layout(css, head, size, small, y1, y2):
        return (f'<g class="{css}"><text x="20" y="31" font-size="{head}" font-weight="600" class="title">{escape(title)}</text><text x="20" y="{y1}" font-size="{size}" class="text">{escape(text)}</text>'
                f'<circle cx="25" cy="{y2 - 5}" r="5" fill="{color}"/><text x="37" y="{y2}" font-size="{small}" class="text">{escape(label)}</text></g>')
    return svg(420, 104, PHONE + layout("desk", 15, 13, 12, 53, 79) + layout("phone", 21, 18, 16, 57, 82), '<rect x=".5" y=".5" width="415" height="95"/>')


def heading(text):
    emoji, title = text.split(" ", 1)
    return svg(56 + round(len(title) * 10.4), 34, f'<g font-size="20" font-weight="600" class="head"><text x="2" y="25">{emoji}</text><text x="38" y="25">{escape(title)}</text></g>', "")


repos = sorted({c[0] for c in CARDS.values() if c[0]})
query = "{" + "".join(f'r{i}:repository(owner:"{o}",name:"{n}"){{stargazerCount primaryLanguage{{name color}} latestRelease{{tagName}}}}' for i, (o, n) in enumerate(r.split("/") for r in repos)) + "}"
data = json.loads(fetch("https://api.github.com/graphql", json.dumps({"query": query}).encode()))["data"]
info = {r: data[f"r{i}"] for i, r in enumerate(repos)}
Path("cards").mkdir(exist_ok=True)
files = {n: card(info.get(r), title, text, icon(source, color=HA_BLUE if "homeassistant" in source else None), n in FRAMELESS, ((info.get(r) or {}).get("latestRelease") or {}).get("tagName")) for n, (r, title, text, source) in CARDS.items()}
files |= {n: tile(*t) for n, t in TILES.items()}
files |= {n: card(None, title, text, icon(source, color=back), tag=version(url)) for n, (title, text, source, back, url) in PARTS.items()}
files |= {n: draft(*d[1:]) for n, d in DRAFTS.items()}
files |= {n: heading(t) for n, t in HEADINGS.items()}
for name, content in files.items():
    Path(f"cards/{name}.svg").write_text(content, encoding="utf-8", newline="\n")
