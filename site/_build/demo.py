"""The /demo page: the homepage's menu panel, made interactive with sample data.

Every scenario lives in SCENARIOS. The page renders the default one as plain HTML and ships all of
them as JSON for demo.js, which redraws the panel when a visitor picks another. Nothing here
measures anything: no probes, no tests, no requests.
"""
import html
import json
import math

PROVIDER = "Example Cable"
DEFAULT = "isp"

# GaugeScale.swift: zone edges for each side, in ms, mapped log-piecewise to 1, 0.5, 0.25, 0.
SCALES = {"router": (2, 15, 40, 200), "internet": (5, 60, 120, 500)}
NO_ANSWER = -0.02


def position(ms, side):
    if ms is None:
        return NO_ANSWER
    best, fast, slow, worst = SCALES[side]
    ms = min(max(ms, best), worst)

    def lerp(lo, hi, start, end):
        return start + (end - start) * math.log(ms / lo) / math.log(hi / lo)

    if ms <= fast:
        return lerp(best, fast, 1, 0.5)
    if ms <= slow:
        return lerp(fast, slow, 0.5, 0.25)
    return lerp(slow, worst, 0.25, 0)


def angle(ms, side):
    """Needle angle in degrees from straight up: -42 at the SLOW stop, +42 at the FAST end."""
    return round(-42 + 84 * position(ms, side), 2)


def word(ms, side):
    if ms is None:
        return "No answer"
    fast, slow = (15, 40) if side == "router" else (60, 120)
    return "Fast" if ms <= fast else ("OK" if ms <= slow else "Slow")


def page_step(text, href):
    return {"text": text, "href": href}


def action_step(text, action):
    return {"text": text, "action": action}


SCENARIOS = [
    {
        "key": "all-good",
        "label": "All good",
        "network": "Home-5G",
        "router": 3, "internet": 18,
        "status": "go", "short": "Fine", "menubar": "",
        "headline": "Fine: WiFi and ISP both OK",
        "detail": "Your Wi-Fi signal is excellent, and your router and the internet both answer quickly.",
        "signal": "Excellent",
        "steps": [action_step("Check for lag under load (takes 15 seconds)", "lag")],
        "notice": None,
        "cap": "Signal −48 dBm · noise −93 dBm · Wi-Fi 6 · 5 GHz channel 149 · link rate 1200 Mbps",
        "speed": "412 Mbps down · 38 Mbps up. That's what a 400 Mbps plan should look like.",
        "history": [
            ("7:52 PM", "Fine: WiFi and ISP both OK"),
            ("3:15 PM", "Speed test: 412 Mbps down, 38 up"),
            ("8:02 AM", "Woke from sleep, reconnected to Home-5G (not counted as a drop)"),
            ("Yesterday", "No outages in the last 24 hours"),
        ],
        "report": """Connection report
Period: the last 24 hours (sample data)

- Outages: none.
- Slow because of the ISP's side: 0.4%
- Slow because of my home network: 0.2%
- Typical round trip to my router: 3 ms.
- Typical round trip to the internet: 18 ms.""",
    },
    {
        "key": "wifi",
        "label": "Wi‑Fi is the problem",
        "network": "Home",
        "router": 64, "internet": 71,
        "status": "st", "short": "WiFi", "menubar": "WiFi",
        "headline": "Slow: weak WiFi signal",
        "detail": "Your router takes 64 ms to answer, when it should take a few. Your Wi-Fi signal is weak, "
                  "so move closer to the router or add an access point.",
        "signal": "Weak",
        "steps": [
            page_step("Move closer to the router, or into the same room", None),
            page_step("Join your router's 5 GHz network if it has one", "/how-to-change-wifi-channel"),
            page_step("Raise the router up and out of cabinets", "/wifi-signal-strength"),
            page_step("Still weak here? Add a mesh point", "/routers#large-home"),
        ],
        "notice": None,
        "cap": "Signal −78 dBm · noise −90 dBm · Wi-Fi 6 · 2.4 GHz channel 6 · link rate 72 Mbps",
        "speed": "61 Mbps down · 18 Mbps up. Your Wi-Fi link only carries 72 Mbps from here, "
                 "so a faster plan wouldn't help.",
        "history": [
            ("7:52 PM", "Slow: weak WiFi signal · router 64 ms"),
            ("7:40 PM", "Switched to 2.4 GHz on “Home”"),
            ("7:38 PM", "Roamed to a weaker access point (good to weak)"),
            ("6:10 PM", "Fine: WiFi and ISP both OK"),
        ],
        "report": """Connection report
Period: the last 24 hours (sample data)

- Outages: none.
- Slow because of the ISP's side: 0.5%
- Slow because of my home network: 21.3%
- Typical round trip to my router: 64 ms. The delay is inside my home, not at the ISP.""",
    },
    {
        "key": "isp",
        "label": "ISP is the problem",
        "network": "Home-5G",
        "router": 4, "internet": 186,
        "status": "ca", "short": "ISP", "menubar": "ISP",
        "headline": "Slow: ISP, not WiFi",
        "detail": "Your router answers in 4 ms, but the internet takes 186 ms, missing 17% of checks. "
                  "The delay is past your router: your ISP, or your modem.",
        "signal": "Excellent",
        "steps": [
            page_step(f"Check {PROVIDER}'s outage page", "/slow-internet"),
            page_step("Restart the modem (unplug it for a minute)", "/how-to-restart-router"),
            action_step("Run a speed test to see what you're getting", "speed"),
            action_step(f"Still happening? Send {PROVIDER} your report", "report"),
        ],
        "notice": {
            "title": "You're getting about 39% of your plan",
            "text": f"Your speed tests average 118 Mbps against the 300 you pay for. That's worth raising with "
                    f"{PROVIDER}, and the report shows it. If they can't fix it, compare what else is available.",
            "href": "/internet-providers",
        },
        "cap": "Signal −52 dBm · noise −94 dBm · Wi-Fi 6 · 5 GHz channel 149 · link rate 1200 Mbps",
        "speed": "118 Mbps down · 9 Mbps up, on a 300 Mbps plan.",
        "history": [
            ("7:52 PM", "Slow: ISP, not WiFi · internet 186 ms, router 4 ms"),
            ("7:31 PM", "Internet dropped for 4 min · router kept answering"),
            ("6:58 PM", "Slow: ISP, not WiFi · internet 240 ms"),
            ("2:10 PM", "Fine: WiFi and ISP both OK"),
        ],
        "report": """Connection report
Period: the last 24 hours (sample data)

- Outages: 2, 19 min in total. During 2 of them, my router kept answering while nothing past it did, so the outage was on the ISP's side.
- Slow because of the ISP's side: 14.8%
- Slow because of my home network: 0.3%
- Typical round trip to my router: 4 ms.
- Speed tests average 118 of my 300 Mbps.""",
    },
    {
        "key": "outage",
        "label": "Outage",
        "network": "Home-5G",
        "router": 3, "internet": None,
        "status": "ca", "short": "ISP", "menubar": "ISP",
        "headline": "Offline: ISP is down, WiFi is fine",
        "detail": "Your router answers, but nothing past it does. The outage is on your ISP's side "
                  "(or between your router and modem).",
        "signal": "Excellent",
        "steps": [
            page_step(f"Check {PROVIDER}'s outage page", "/slow-internet"),
            page_step("Restart the modem (unplug it for a minute)", "/how-to-restart-router"),
            action_step(f"Still happening? Send {PROVIDER} your report", "report"),
        ],
        "notice": None,
        "cap": "Signal −50 dBm · noise −93 dBm · Wi-Fi 6 · 5 GHz channel 149 · link rate 1200 Mbps",
        "speed": "No result. The internet isn't answering, so there's nothing to measure until it's back.",
        "history": [
            ("7:41 PM", "Internet dropped · router still answering, so it's the ISP's side"),
            ("7:40 PM", "Slow: ISP, not WiFi · internet 310 ms"),
            ("1:05 PM", "Internet back after 6 min"),
            ("12:59 PM", "Internet dropped · router still answering"),
        ],
        "report": """Connection report
Period: the last 24 hours (sample data)

- Outages: 2, 6 min in total, plus one still going since 7:41 PM. During all of them, my router kept answering while nothing past it did, so the outage was on the ISP's side.
- Typical round trip to my router: 3 ms.""",
    },
]


def esc(text):
    return html.escape(text, quote=True)


def readout(ms):
    return "– –" if ms is None else f"{ms} MS"


def reading(ms, side):
    return word(ms, side) if ms is None else f"{word(ms, side)} · {ms} ms"


def spoken(ms, side):
    return "No answer" if ms is None else f"{word(ms, side)}, {ms} milliseconds"


def prepare(s):
    """Fill in what the page and demo.js both need: needle angles, words, readings."""
    out = dict(s)
    for side in ("router", "internet"):
        ms = s[side]
        out[f"{side}Angle"] = angle(ms, side)
        out[f"{side}Readout"] = readout(ms)
        out[f"{side}Spoken"] = spoken(ms, side)
        out[f"{side}Reading"] = reading(ms, side)
        out[f"{side}Hot"] = ms is None or word(ms, side) == "Slow"
    out["history"] = [list(item) for item in s["history"]]
    return out


PREPARED = [prepare(s) for s in SCENARIOS]

GAUGE_FACE = (
    '<rect x="1.5" y="1.5" width="149" height="89" rx="5.5" fill="url(#chrome)"></rect>'
    '<rect x="3" y="3" width="146" height="86" rx="4" fill="url(#face)"></rect>'
)
GAUGE_DIAL = (
    '<path d="M76 30A57.84 57.84 0 0 1 114.7 44.86" fill="none" stroke="#1d1d1d" stroke-width="3"></path>'
    '<path d="M33.28 40.4A63.84 63.84 0 0 1 118.72 40.4" fill="none" stroke="#1d1d1d" stroke-width="1"></path>'
    '<path d="M31.94 38.91A65.84 65.84 0 0 1 52.41 26.37" fill="none" stroke="#d1381f" stroke-width="3.2"></path>'
    '<line x1="33.28" y1="40.4" x2="28.6" y2="35.2" stroke="#d1381f" stroke-width="1.4"></line>'
    '<line x1="37.8" y1="36.69" x2="35.41" y2="33.48" stroke="#d1381f" stroke-width="0.8"></line>'
    '<line x1="42.64" y1="33.41" x2="40.55" y2="30" stroke="#d1381f" stroke-width="0.8"></line>'
    '<line x1="47.76" y1="30.58" x2="46" y2="27" stroke="#d1381f" stroke-width="0.8"></line>'
    '<line x1="53.12" y1="28.24" x2="50.61" y2="21.71" stroke="#d1381f" stroke-width="1.4"></line>'
    '<line x1="58.67" y1="26.4" x2="57.59" y2="22.55" stroke="#1d1d1d" stroke-width="0.8"></line>'
    '<line x1="64.37" y1="25.07" x2="63.64" y2="21.14" stroke="#1d1d1d" stroke-width="0.8"></line>'
    '<line x1="70.16" y1="24.27" x2="69.79" y2="20.28" stroke="#1d1d1d" stroke-width="0.8"></line>'
    '<line x1="76" y1="24" x2="76" y2="17" stroke="#1d1d1d" stroke-width="1.4"></line>'
    '<line x1="81.84" y1="24.27" x2="82.21" y2="20.28" stroke="#1d1d1d" stroke-width="0.8"></line>'
    '<line x1="87.63" y1="25.07" x2="88.36" y2="21.14" stroke="#1d1d1d" stroke-width="0.8"></line>'
    '<line x1="93.33" y1="26.4" x2="94.41" y2="22.55" stroke="#1d1d1d" stroke-width="0.8"></line>'
    '<line x1="98.88" y1="28.24" x2="101.39" y2="21.71" stroke="#1d1d1d" stroke-width="1.4"></line>'
    '<line x1="104.24" y1="30.58" x2="106" y2="27" stroke="#1d1d1d" stroke-width="0.8"></line>'
    '<line x1="109.36" y1="33.41" x2="111.45" y2="30" stroke="#1d1d1d" stroke-width="0.8"></line>'
    '<line x1="114.2" y1="36.69" x2="116.59" y2="33.48" stroke="#1d1d1d" stroke-width="0.8"></line>'
    '<line x1="118.72" y1="40.4" x2="123.4" y2="35.2" stroke="#1d1d1d" stroke-width="1.4"></line>'
    '<text x="34.81" y="24.02" text-anchor="middle" font-family="Barlow Semi Condensed, sans-serif" '
    'font-weight="600" font-size="9.5" fill="#d1381f">SLOW</text>'
    '<text x="61.63" y="13.72" text-anchor="middle" font-family="Barlow Semi Condensed, sans-serif" '
    'font-weight="600" font-size="9.5" fill="#1d1d1d">OK</text>'
    '<text x="104.25" y="17.64" text-anchor="middle" font-family="Barlow Semi Condensed, sans-serif" '
    'font-weight="600" font-size="9.5" fill="#1d1d1d">FAST</text>'
)
# The gauges' gradients, from the homepage's shared defs.
DEFS = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<linearGradient id="chrome" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbfbfb"></stop><stop offset=".35" stop-color="#8c8e90"></stop><stop offset=".55" stop-color="#eeeff0"></stop><stop offset=".8" stop-color="#6e7072"></stop><stop offset="1" stop-color="#d9dadb"></stop></linearGradient>
<radialGradient id="face" cx=".5" cy="1.1" r="1"><stop offset="0" stop-color="#e2ddcf"></stop><stop offset=".7" stop-color="#f4f2eb"></stop></radialGradient>
<symbol id="g-wifi" viewBox="0 0 18 18"><rect x="0.75" y="4" width="7.5" height="10" rx="1.8" fill="none" stroke="currentColor" stroke-width="1.5"></rect><line x1="4.5" y1="12.4" x2="7.78" y2="6.44" stroke="currentColor" stroke-width="1.1" stroke-linecap="round"></line><circle cx="4.5" cy="12.4" r="0.94" fill="currentColor"></circle><rect x="9.75" y="4" width="7.5" height="10" rx="1.8" fill="none" stroke="currentColor" stroke-width="1.5"></rect><line x1="13.5" y1="12.4" x2="16.27" y2="6.19" stroke="currentColor" stroke-width="1.1" stroke-linecap="round"></line><circle cx="13.5" cy="12.4" r="0.94" fill="currentColor"></circle></symbol>
</defs></svg>'''


def gauge(side, s):
    name = "Router" if side == "router" else "Internet"
    return (
        f'<svg viewBox="0 0 152 92" role="img" aria-label="{name} meter, {esc(s[side + "Spoken"])}" data-gauge="{side}">'
        f'<defs><clipPath id="d-{side}"><rect x="3" y="3" width="146" height="86" rx="4"></rect></clipPath></defs>'
        f'{GAUGE_FACE}<g clip-path="url(#d-{side})">{GAUGE_DIAL}'
        f'<line class="needle" x1="76" y1="87.84" x2="76" y2="15" stroke="#1d1d1d" stroke-width="1.5" '
        f'stroke-linecap="round" style="transform: rotate({s[side + "Angle"]}deg)"></line>'
        '<ellipse cx="76" cy="94" rx="24.32" ry="14" fill="#1b1b1b" opacity="0.8"></ellipse>'
        '<rect x="3" y="3" width="146" height="14" fill="#fff" opacity="0.18"></rect>'
        '<text class="readout" x="76" y="87.6" text-anchor="middle" font-family="Barlow Semi Condensed, sans-serif" '
        f'font-weight="600" font-size="8" fill="#ededed" letter-spacing="1">{esc(s[side + "Readout"])}</text></g>'
        '<circle cx="11" cy="11" r="3" fill="#1b1b1b" opacity=".75"></circle></svg>'
    )


def steps_html(steps):
    items = []
    for step in steps:
        if step.get("action"):
            items.append(f'<li><button type="button" class="acc" data-action="{step["action"]}">{esc(step["text"])}…</button></li>')
        elif step.get("href"):
            items.append(f'<li><a class="acc" href="{step["href"]}">{esc(step["text"])} ↗</a></li>')
        else:
            items.append(f'<li>{esc(step["text"])}</li>')
    return "".join(items)


def notice_html(notice):
    if not notice:
        return ""
    return (f'<b>{esc(notice["title"])}</b><p>{esc(notice["text"])}</p>'
            f'<a class="acc" href="{notice["href"]}">See what fixes this ›</a>')


def readings_html(s):
    def hot(flag):
        return ' class="hotc"' if flag else ""
    return (f'<span>Wi-Fi signal</span><b>{s["signal"]}</b>'
            f'<span>Network</span><b>{esc(s["network"])}</b>'
            f'<span>Router</span><b{hot(s["routerHot"])}>{s["routerReading"]}</b>'
            f'<span>Provider</span><b>{PROVIDER}</b>'
            f'<span>Internet</span><b{hot(s["internetHot"])}>{s["internetReading"]}</b>')


MENU = [
    ("speed", "Run Speed Test…", ""),
    ("lag", "Test Lag Under Load…", ""),
    ("history", "History…", "⌘H"),
    ("report", "Export Report for Your ISP…", "⌘E"),
    None,
    ("settings", "Settings…", "⌘,"),
    ("updates", "Check for Updates…", ""),
    ("help", "WiFi or ISP Help", ""),
    ("about", "About WiFi or ISP", ""),
    ("quit", "Quit WiFi or ISP", "⌘Q"),
]


def menu_html():
    rows = []
    for item in MENU:
        if item is None:
            rows.append("<hr>")
            continue
        action, title, key = item
        rows.append(f'<button type="button" class="ni" data-action="{action}"><span class="nico"></span>'
                    f'<span class="nt">{title}</span><span class="nk">{key}</span></button>')
    return "".join(rows)


def switcher():
    buttons = "".join(
        f'<button type="button" data-scenario="{s["key"]}" aria-pressed="{"true" if s["key"] == DEFAULT else "false"}">'
        f'{s["label"]}</button>'
        for s in PREPARED)
    return f'<div class="demo-keys" role="group" aria-label="Pick a sample scenario">{buttons}</div>'


def panel(s):
    return f'''<div class="bx-mount demo-mount">
          <span class="bx-screw"></span><span class="bx-screw"></span><span class="bx-screw"></span><span class="bx-screw"></span>
          <div class="demo-stack">
          <div class="mbar-mock" aria-hidden="true"><span class="mb-apps"></span><span class="mb-item"><svg viewBox="0 0 18 18"><use href="#g-wifi"/></svg><span data-field="menubar">{s["menubar"]}</span></span><span class="mb-clock">Tue 7:52 PM</span></div>
          <div class="pop light" style="--acc:#0b8fb3"><div class="menuwrap"><div class="mcard"><div class="fas"><div class="fh"><span class="np"><i></i>LINK</span><span class="ts" data-field="network">{esc(s["network"])}</span></div><div class="mw">{gauge("router", s)}{gauge("internet", s)}</div><div class="twinlabs"><div class="labs"><span class="lo">Your side</span><span class="ls">Router</span></div><div class="labs"><span class="lo">Their side</span><span class="ls">Internet</span></div></div></div><div class="verdict" aria-live="polite"><span class="led-l {s["status"]}" data-field="short">{s["short"]}</span><b data-field="headline">{esc(s["headline"])}</b><p data-field="detail">{esc(s["detail"])}</p></div><div class="grid2" data-field="readings">{readings_html(s)}</div><div class="sect"><span>What to do</span><span></span></div><ol class="steps" data-field="steps">{steps_html(s["steps"])}</ol><div class="notice" data-field="notice"{"" if s["notice"] else " hidden"}>{notice_html(s["notice"])}</div><p class="ln cap" data-field="cap">{s["cap"]}</p></div><div class="nmenu">{menu_html()}</div></div></div>
          <div class="demo-sheet" id="demo-sheet" role="status" aria-live="polite" hidden></div>
          </div>
        </div>'''


def data_json():
    keep = ("key", "label", "network", "status", "short", "menubar", "headline", "detail", "signal", "steps",
            "notice", "cap", "speed", "history", "report", "routerAngle", "internetAngle", "routerReadout",
            "internetReadout", "routerSpoken", "internetSpoken", "routerReading", "internetReading",
            "routerHot", "internetHot")
    data = {"provider": PROVIDER, "default": DEFAULT,
            "scenarios": [{k: s[k] for k in keep} for s in PREPARED]}
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def hero(download, brew):
    s = next(p for p in PREPARED if p["key"] == DEFAULT)
    return f'''    {DEFS}
    <section class="hero bx-hero demo-hero">
      <div class="bx-wrap bx-hero-grid">
        <div class="hero-copy">
          <p class="bx-badge"><i></i>Live demo · Sample data</p>
          <h1>Try it before<br><span>you install it.</span></h1>
          <p class="bx-lede">This is the WiFi or ISP menu, running in your browser. Pick what's going wrong and watch the meters, the verdict, and the steps under What to do change, just like they do in your menu bar.</p>
          {switcher()}
          <p class="demo-caption">A web demo with made-up sample data. It doesn't test your connection or send anything anywhere. Want a real reading from this browser? Take the free <a href="/bufferbloat-test">bufferbloat test</a>.</p>
          <div class="bx-cta">
            <a class="bx-btn" href="{download}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11m-5-5 5 5 5-5M5 20h14"/></svg>Download free for Mac</a>
          </div>
          <p class="hero-code"><code class="bx-code">{brew}</code></p>
        </div>
        {panel(s)}
      </div>
      <script type="application/json" id="demo-data">{data_json()}</script>
    </section>
'''


BODY = '''
        <h2>What you're looking at</h2>
        <ul>
          <li><strong>Two meters, read at the same moment.</strong> The left one times your router (your side). The right one times the internet past it (their side). SLOW, OK and FAST are set per side, because a router should answer in a few milliseconds and the internet in tens.</li>
          <li><strong>The verdict.</strong> One plain line that says which side to blame, with the reason under it. The menu bar shows the short version, WiFi or ISP, so you know without opening anything.</li>
          <li><strong>Readings.</strong> Your Wi-Fi signal in words, the network, your provider, and both round trips. The small line at the bottom has the raw numbers for anyone who wants them.</li>
          <li><strong>What to do.</strong> The next things to try, in order. Guides open on this site; tests and the report open in the app.</li>
          <li><strong>The log.</strong> History and Export Report for Your ISP keep every slowdown and drop, with whether your router kept answering. That's the part an ISP can't argue with.</li>
        </ul>

        <h2>What the demo doesn't do</h2>
        <p>It doesn't measure anything. A web page can't time your router, so every number here is sample data: the network, the provider (“Example Cable”), and the log. The app runs the real checks on your Mac, quietly, every few seconds.</p>
        <p>You can test from this browser, though. The <a href="/bufferbloat-test">bufferbloat test</a> measures how much lag builds up while your connection is busy, and the <a href="/ping-test">ping test</a> measures ping and jitter. Neither one can see your router, which is the half WiFi or ISP adds.</p>
'''

PAGE = {
    "title": "Live Demo — WiFi or ISP, the Mac menu bar app",
    "description": "Try WiFi or ISP in your browser. Switch between sample scenarios (all good, Wi-Fi problem, ISP problem, outage) and see the meters, verdict and next steps change.",
    "body": BODY,
    "cta": "Get the real readings on your Mac.",
}
