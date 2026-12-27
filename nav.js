// charts.json is requested with a 10-minute time slot, because batcoinz.com/beest/ keeps a plain copy for 7 days.
// Draws the chart list on the right of every page from charts.json. Add a chart by adding a line to charts.json.
(function () {
  // Panel look, shared by every page: a darker column (as on woocharts) at the same 160px width, with slightly larger text.
  var st = document.createElement("style");
  st.textContent =
    ".nav { background: #071932; border-left: 0 !important; padding: 18px 8px 28px 16px !important; align-self: stretch !important; position: relative !important; top: auto !important; }" +
    ".nav .nav-inner { position: sticky; top: 16px; }" +
    "@media (min-width: 901px) { .nav { position: fixed !important; top: 0 !important; right: 0; bottom: 0; width: calc(184px + env(safe-area-inset-right, 0px)); box-sizing: border-box; padding: 26px max(8px, env(safe-area-inset-right, 0px)) 28px 16px !important; overflow-y: auto; z-index: 5; } .nav .nav-inner { position: static; } }" +
    ".nav h2 { font-size: 12px !important; }" +
    ".nav a.nav-link { font-size: 18px !important; } .nav a.nav-link svg { width: 18px !important; height: 18px !important; }" +
        "@media (max-width: 900px) { .nav { padding: 14px 14px 18px !important; } .nav .nav-inner { position: static; } .nav a.nav-link { font-size: 16px !important; } .nav a.nav-link svg { width: 16px !important; height: 16px !important; } }";
  document.head.appendChild(st);
  var here = location.pathname.split("/").pop() || "index.html";
  // On batcoinz.com the two tables sit at the top level (batcoinz.com/kyc-data-breaches, batcoinz.com/banks-hacked), and
  // everything else (the charts, this script, charts.json, builds.json) is in /beest/. On beest.batcoinz.com all of it is in one folder.
  var SHORT = { "kyc-data-breaches": "kyc-breaches.html", "kyc-breaches": "kyc-breaches.html", "banks-hacked": "banks-hacked.html" };
  if (SHORT[here]) here = SHORT[here];
  var MAIN = location.hostname === "batcoinz.com", BASE = MAIN ? "/beest/" : "";
  var TOP = { "kyc-breaches.html": "/kyc-data-breaches", "banks-hacked.html": "/banks-hacked" };
  // The two daily tables: make sure the visitor is looking at the current version. batcoinz.com/beest/ sits behind
  // a cache that can hand out an old copy of a page for hours. Each built page carries a short fingerprint in
  // <meta name="beest-build">, and builds.json lists the current fingerprint of each page. If they differ (or the
  // page is too old to carry one), load the current page once, at an address the cache has not stored (?v=...).
  if (/^(banks-hacked|kyc-breaches)\.html$/.test(here)) {
    fetch(BASE + "builds.json?t=" + Math.floor(Date.now() / 60000)).then(function (r) { return r.json(); }).then(function (b) {
      var want = b[here], meta = document.querySelector('meta[name="beest-build"]');
      var seen = new URLSearchParams(location.search).get("v");
      if (want && (!meta || meta.content !== want) && seen !== want) location.replace(location.pathname + "?v=" + want + location.hash);
    }).catch(function () {});
  }
  // Line icons, drawn in the link colour. "leaf" for emissions charts, "chart" for other series, "doc" for the methodology.
  var ICONS = {
    leaf: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19c0-7 4-12 14-13-1 10-6 14-13 14"/><path d="M5 19c2-4 6-7 10-9"/></svg>',
    chart: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 19h16"/><path d="M5 15l4-5 4 3 6-8"/></svg>',
    doc: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5"/><path d="M9.5 13h5M9.5 17h5"/></svg>',
    articles: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v14H4z"/><path d="M7 9h10M7 12h10M7 15h6"/></svg>',
    mail: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18v12H3z"/><path d="M3 7l9 6 9-6"/></svg>',
    institute: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9l9-5 9 5"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8"/><path d="M3 20h18"/></svg>',
    person: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="3.5"/><path d="M5 20c1-4 4-6 7-6s6 2 7 6"/></svg>'
  };
  // Links to Daniel's other sites. Kept below a divider so they are not read as more charts.
  var EXTERNAL = [
    { title: "Articles", href: "https://batcoinz.com/", icon: "articles" },
    { title: "Newsletter", href: "https://newsletter.batcoinz.com/", icon: "mail" },
    { title: "DARI", href: "https://www.da-ri.org/", icon: "institute" },
    { title: "Advisory", href: "https://www.danielbatten.co", icon: "person" }
  ];
  // Patron invite at the foot of the panel. Opens the short Jotform enquiry form.
  var PATRON_URL = "https://form.jotform.com/263495390550058";
  function link(href, icon, title) {
    var a = document.createElement("a");
    a.className = "nav-link";
    a.href = href;
    a.innerHTML = ICONS[icon] + "<span></span>";
    a.querySelector("span").textContent = title;
    return a;
  }
  fetch(BASE + "charts.json?t=" + Math.floor(Date.now() / 600000), { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (charts) {
    var outer = document.getElementById("nav");
    if (!outer) return;
    var nav = document.createElement("div"); nav.className = "nav-inner"; outer.appendChild(nav);
    var h = document.createElement("h2"); h.textContent = "BEEST 2 charts"; nav.appendChild(h);
    // A chart with a "section" in charts.json goes under its own heading, below the energy charts.
    var section = "";
    charts.forEach(function (c) {
      if ((c.section || "") !== section) {
        section = c.section || "";
        var sh = document.createElement("h2"); sh.textContent = section || "BEEST 2 charts"; sh.style.marginTop = "22px"; nav.appendChild(sh);
      }
      var a = document.createElement("a");
      a.className = "nav-link";
      a.href = /^https?:/.test(c.file) ? c.file : (MAIN && TOP[c.file]) || BASE + c.file; a.title = c.description || "";
      a.innerHTML = (ICONS[c.icon] || ICONS.chart) + "<span></span>";
      a.querySelector("span").textContent = c.title;
      if (c.file === here) a.setAttribute("aria-current", "page");
      nav.appendChild(a);
    });
    // Divider: a rule styled inline so every page gets it without its own CSS.
    var hr = document.createElement("hr");
    hr.style.cssText = "border:0;border-top:1px solid rgba(238,238,238,0.18);margin:12px 0;width:100%;";
    nav.appendChild(hr);
    var h2 = document.createElement("h2"); h2.textContent = "More from Daniel"; nav.appendChild(h2);
    EXTERNAL.forEach(function (e) { nav.appendChild(link(e.href, e.icon, e.title)); });
    // Patron invite: a short line and a button, styled inline like the rest of the panel.
    var patron = document.createElement("div");
    patron.className = "nav-patron";
    patron.style.cssText = "margin-top:18px;";
    patron.innerHTML = '<span style="display:block;font-size:14px;line-height:1.4;color:#F4F6F8;font-weight:600;">Become a patron of this research</span>' +
      '<a href="' + PATRON_URL + '" target="_blank" rel="noopener" style="display:inline-block;margin-top:10px;padding:8px 16px;border-radius:999px;background:#E4F060;color:#0A1A2F;font-size:14px;font-weight:600;text-decoration:none;">Inquire</a>';
    nav.appendChild(patron);
  }).catch(function () {});
})();
