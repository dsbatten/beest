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
  var SHORT = { "kyc-data-breaches": "kyc-breaches.html", "kyc-breaches": "kyc-breaches.html", "banks-hacked": "banks-hacked.html", "banks-offline": "banks-offline.html" };
  if (SHORT[here]) here = SHORT[here];
  var MAIN = location.hostname === "batcoinz.com", BASE = MAIN ? "/beest/" : "";
  var TOP = { "kyc-breaches.html": "/kyc-data-breaches", "banks-hacked.html": "/banks-hacked", "banks-offline.html": "/banks-offline" };
  // The two daily tables: make sure the visitor is looking at the current version. batcoinz.com/beest/ sits behind
  // a cache that can hand out an old copy of a page for hours. Each built page carries a short fingerprint in
  // <meta name="beest-build">, and builds.json lists the current fingerprint of each page. If they differ (or the
  // page is too old to carry one), load the current page once, at an address the cache has not stored (?v=...).
  if (/^(banks-hacked|banks-offline|kyc-breaches)\.html$/.test(here)) {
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
  // Donation invite, shown on the KYC table only (a trial). The QR code encodes "lightning:" + TIP_ADDRESS,
  // one hex string per row of 33 modules (1 = dark), and the link under it opens the same address.
  var TIP_ADDRESS = "soakedbobcat96@walletofsatoshi.com";
  var QR_ROWS = "1fc44047f 1057c9c41 1752bc15d 175e2015d 174d2415d 104551841 1fd55557f 001a44400 1053ec7ce 17b822632 04cd2584e 17165261d 1df6dfd69 06bfd9665 1fd006cda 09a12221d 0cf28e7b3 11a4bba6d 1245632a1 012e4ebbf 0beb31d13 1a3b95634 1363f9c9e 113bc43fc 18d9fb3f0 001777311 1fc835b56 104b6231d 174b269fa 17435141d 174b5d61f 1048b70cc 1fdf1a742".split(" ");
  var qrPath = QR_ROWS.map(function (row, y) {
    var bits = parseInt(row, 16).toString(2).padStart(33, "0"), d = "";
    for (var x = 0; x < 33; x++) if (bits[x] === "1") d += "M" + x + " " + y + "h1v1h-1z";
    return d;
  }).join("");
  var QR_SVG = '<svg viewBox="-3 -3 39 39" role="img" aria-label="QR code for a Lightning contribution" style="width:132px;height:132px;display:block;margin-top:10px;border-radius:6px;background:#EEF2F5"><path fill="#0A1A2F" d="' + qrPath + '"/></svg>';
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
    // Headings follow the order of charts.json. A chart with a "section" goes under that heading; the rest go under "Bitcoin charts".
    var section = null;
    charts.forEach(function (c) {
      if ((c.section || "") !== section) {
        var sh = document.createElement("h2"); sh.textContent = c.section || "Bitcoin charts";
        if (section !== null) sh.style.marginTop = "22px";
        section = c.section || ""; nav.appendChild(sh);
      }
      var a = document.createElement("a");
      a.className = "nav-link";
      a.href = /^https?:/.test(c.file) ? c.file : (MAIN && TOP[c.file]) || BASE + c.file; a.title = c.description || "";
      a.innerHTML = (ICONS[c.icon] || ICONS.chart) + "<span></span>";
      a.querySelector("span").textContent = c.title;
      if (c.file === here) a.setAttribute("aria-current", "page");
      nav.appendChild(a);
    });
    if (here === "kyc-breaches.html") {
      var tip = document.createElement("div");
      tip.className = "nav-tip";
      tip.style.cssText = "margin:20px 0 6px;";
      tip.innerHTML = '<span style="display:block;font-size:14px;line-height:1.4;color:#F4F6F8;font-weight:600;">This research is all donation funded.</span>' + QR_SVG +
        '<a href="lightning:' + TIP_ADDRESS + '" style="display:inline-block;margin-top:10px;color:#6CB2EA;font-size:14px;font-weight:600;">Make a contribution</a>';
      nav.appendChild(tip);
    }
    // Divider: a rule styled inline so every page gets it without its own CSS.
    var hr = document.createElement("hr");
    hr.style.cssText = "border:0;border-top:1px solid rgba(238,238,238,0.18);margin:12px 0;width:100%;";
    nav.appendChild(hr);
    var h2 = document.createElement("h2"); h2.textContent = "More from Daniel"; nav.appendChild(h2);
    EXTERNAL.forEach(function (e) { nav.appendChild(link(e.href, e.icon, e.title)); });
    // Patron invite: a short line and a button, styled inline like the rest of the panel.
    // Left off the KYC table, which carries the donation invite in its place.
    if (here === "kyc-breaches.html") return;
    var patron = document.createElement("div");
    patron.className = "nav-patron";
    patron.style.cssText = "margin-top:18px;";
    patron.innerHTML = '<span style="display:block;font-size:14px;line-height:1.4;color:#F4F6F8;font-weight:600;">Become a patron of this research</span>' +
      '<a href="' + PATRON_URL + '" target="_blank" rel="noopener" style="display:inline-block;margin-top:10px;padding:8px 16px;border-radius:999px;background:#E4F060;color:#0A1A2F;font-size:14px;font-weight:600;text-decoration:none;">Inquire</a>';
    nav.appendChild(patron);
  }).catch(function () {});
})();
