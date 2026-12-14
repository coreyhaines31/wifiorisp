// The /demo panel: redraws the homepage menu from sample scenarios in #demo-data.
// It never measures anything and makes no requests.
(() => {
  const data = JSON.parse(document.getElementById("demo-data").textContent);
  const byKey = Object.fromEntries(data.scenarios.map((s) => [s.key, s]));
  const field = (name) => document.querySelector(`[data-field="${name}"]`);
  const sheet = document.getElementById("demo-sheet");
  let current = byKey[data.default];

  const el = (tag, attrs = {}, text) => {
    const node = document.createElement(tag);
    Object.entries(attrs).forEach(([k, v]) => node.setAttribute(k, v));
    if (text !== undefined) node.textContent = text;
    return node;
  };

  function setGauge(side, s) {
    const svg = document.querySelector(`[data-gauge="${side}"]`);
    const name = side === "router" ? "Router" : "Internet";
    svg.setAttribute("aria-label", `${name} meter, ${s[side + "Spoken"]}`);
    svg.querySelector(".needle").style.transform = `rotate(${s[side + "Angle"]}deg)`;
    svg.querySelector(".readout").textContent = s[side + "Readout"];
    field(side + "Time").textContent = s[side + "Readout"].toLowerCase();
    const word = field(side + "Word");
    word.dataset.speed = word.textContent = s[side + "Word"];
  }

  function readings(s) {
    const rows = [
      ["Wi-Fi signal", s.signal],
      ["Network", s.network],
      ["Provider", data.provider],
    ];
    return rows.flatMap(([label, value]) => [el("span", {}, label), el("b", {}, value)]);
  }

  function step(item) {
    const li = el("li");
    if (item.action) {
      li.append(el("button", { type: "button", class: "acc", "data-action": item.action }, `${item.text}…`));
    } else if (item.href) {
      li.append(el("a", { class: "acc", href: item.href }, `${item.text} ↗`));
    } else {
      li.textContent = item.text;
    }
    return li;
  }

  function render(s) {
    current = s;
    setGauge("router", s);
    setGauge("internet", s);
    field("network").textContent = s.network;
    field("menubar").textContent = s.menubar;
    const short = field("short");
    short.className = `led-l ${s.status}`;
    short.textContent = s.short;
    field("headline").textContent = s.headline;
    field("detail").textContent = s.detail;
    field("readings").replaceChildren(...readings(s));
    field("steps").replaceChildren(...s.steps.map(step));
    const notice = field("notice");
    notice.hidden = !s.notice;
    notice.replaceChildren(...(s.notice
      ? [el("b", {}, s.notice.title), el("p", {}, s.notice.text), el("a", { class: "acc", href: s.notice.href }, "See what fixes this ›")]
      : []));
    field("cap").textContent = s.cap;
    document.querySelectorAll("[data-scenario]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.scenario === s.key)));
    sheet.hidden = true;
  }

  const motion = () => (matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth");
  const link = (href, text) => el("a", { href }, text);
  const para = (...kids) => {
    const p = el("p");
    p.append(...kids);
    return p;
  };

  // What each menu item and step would do in the app, shown in the sheet under the panel.
  const actions = {
    speed: () => ["Run Speed Test", [
      el("p", {}, "In the app, this opens the Tests window and measures against the nearest Measurement Lab server, only when you click it. This demo doesn't test your connection. A sample result:"),
      el("p", { class: "demo-result" }, current.speed),
    ]],
    lag: () => ["Test Lag Under Load", [
      el("p", {}, "In the app, this fills your connection both ways for about 15 seconds while timing your router and the internet, so it can say whether the lag is on your side or past it. This demo doesn't run it."),
      para(link("/bufferbloat-test", "Take the free bufferbloat test in your browser ›")),
    ]],
    history: () => ["History (sample, last 24 hours)", [
      el("ul", { class: "demo-log" }),
    ]],
    report: () => ["Report for your ISP (sample)", [
      el("p", {}, `In the app, this saves a plain-text report you can paste into a chat with ${data.provider}.`),
      el("pre", {}, current.report),
    ]],
    settings: () => ["Settings", [
      el("p", {}, "General, Your Plan, Alerts, Privacy and Advanced: open at login, what the menu bar shows, your plan's speeds, which alerts you get, and how long to keep history."),
      para(link("/#settings", "See the settings ›")),
    ]],
    updates: () => ["Check for Updates", [
      el("p", {}, "The app checks for new versions with Sparkle and installs them when you say so. There's nothing to update in a web demo."),
    ]],
    help: () => ["WiFi or ISP Help", [
      para(link("/help", "Open the help page ›")),
    ]],
    about: () => ["About WiFi or ISP", [
      el("p", {}, "A free, source-available Mac menu bar app by Corey Haines. No account, no tracking."),
      para(link("https://github.com/coreyhaines31/wifiorisp", "View the source on GitHub ›")),
    ]],
    quit: () => ["Quit WiFi or ISP", [
      el("p", {}, "In the app, this quits it. In this demo there's nothing running to quit."),
    ]],
  };

  function show(trigger) {
    const action = trigger.dataset.action;
    const make = actions[action];
    if (!make) return;
    const [title, nodes] = make();
    const close = el("button", { type: "button", class: "demo-close", "aria-label": "Close" }, "×");
    close.addEventListener("click", () => {
      sheet.hidden = true;
      trigger.focus();
    });
    sheet.replaceChildren(el("b", {}, title), close, ...nodes);
    const log = sheet.querySelector(".demo-log");
    if (log) {
      current.history.forEach(([time, text]) => {
        const li = el("li");
        li.append(el("span", {}, time), el("b", {}, text));
        log.append(li);
      });
    }
    sheet.hidden = false;
    close.focus({ preventScroll: true });
    sheet.scrollIntoView({ block: "nearest", behavior: motion() });
  }

  document.addEventListener("click", (event) => {
    const pick = event.target.closest("[data-scenario]");
    if (pick) {
      render(byKey[pick.dataset.scenario]);
      history.replaceState(null, "", `#${pick.dataset.scenario}`);
      // Keep the scenario keys in reach when the panel stacks below them.
      const verdict = document.querySelector(".demo-mount .verdict");
      if (verdict.getBoundingClientRect().bottom > innerHeight) {
        document.querySelector(".demo-keys").scrollIntoView({ block: "start", behavior: motion() });
      }
      return;
    }
    const action = event.target.closest("[data-action]");
    if (action) show(action);
  });

  const fromHash = () => {
    const s = byKey[location.hash.slice(1)];
    if (s && s !== current) render(s);
  };
  window.addEventListener("hashchange", fromHash);
  fromHash();
})();
