/* Portfolio behaviour: theme toggle, mobile nav, case-study TOC highlight,
   and accessible SVG charts drawn from JSON embedded in the page.
   No dependencies. Every chart also has an HTML data table, so nothing is lost without JS. */
(function () {
  "use strict";
  var root = document.documentElement;

  /* ---------- theme ---------- */
  var toggle = document.querySelector("[data-theme-toggle]");
  function applyTheme(t) {
    root.dataset.theme = t;
    if (toggle) toggle.setAttribute("aria-label", t === "dark" ? "Switch to light theme" : "Switch to dark theme");
    document.querySelectorAll(".chart-canvas[data-chart]").forEach(drawChart); // recolour
  }
  // Follow OS theme changes unless the visitor picked a theme explicitly.
  if (window.matchMedia) {
    var mq = matchMedia("(prefers-color-scheme: dark)");
    var onChange = function (e) {
      var saved = null; try { saved = localStorage.getItem("theme"); } catch (err) { /* ignore */ }
      if (!saved) applyTheme(e.matches ? "dark" : "light");
    };
    if (mq.addEventListener) mq.addEventListener("change", onChange);
  }
  if (toggle) {
    toggle.setAttribute("aria-label", root.dataset.theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
    toggle.addEventListener("click", function () {
      var next = root.dataset.theme === "dark" ? "light" : "dark";
      try { localStorage.setItem("theme", next); } catch (e) { /* private mode */ }
      applyTheme(next);
    });
  }

  /* ---------- mobile nav ---------- */
  var navToggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  if (navToggle && nav) {
    navToggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(open));
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) { nav.classList.remove("open"); navToggle.setAttribute("aria-expanded", "false"); }
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) {
        nav.classList.remove("open"); navToggle.setAttribute("aria-expanded", "false"); navToggle.focus();
      }
    });
  }

  /* ---------- TOC active section ---------- */
  var tocLinks = document.querySelectorAll(".cs-toc a");
  if (tocLinks.length && "IntersectionObserver" in window) {
    var map = {};
    tocLinks.forEach(function (a) { map[decodeURIComponent(a.hash.slice(1))] = a; });
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && map[en.target.id]) {
          tocLinks.forEach(function (a) { a.classList.remove("active"); a.removeAttribute("aria-current"); });
          map[en.target.id].classList.add("active");
          map[en.target.id].setAttribute("aria-current", "location");
        }
      });
    }, { rootMargin: "-80px 0px -70% 0px" });
    Object.keys(map).forEach(function (id) { var el = document.getElementById(id); if (el) obs.observe(el); });
  }

  /* ---------- charts ---------- */
  var NS = "http://www.w3.org/2000/svg";
  function css(name) { return getComputedStyle(root).getPropertyValue(name).trim(); }
  function el(tag, attrs, parent) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  var signed = false;
  function fmt(v, f, short) {
    if (v === null || v === undefined) return "—";
    var neg = v < 0, a = Math.abs(v), s;
    if (f === "usd_m") {
      if (a < 0.5) return "$0";
      if (a < 1e3) return (neg ? "−" : "") + "$" + Math.round(a);
      s = a >= 1e6 ? "$" + (a / 1e6).toFixed(short ? 1 : 2) + "M" : "$" + Math.round(a / 1e3).toLocaleString("en-US") + "K";
    } else if (f === "pct") {
      s = (a * 100).toFixed(1) + "%";
    } else {
      s = a.toLocaleString("en-US", { maximumFractionDigits: 2 });
    }
    return (neg ? "−" : (signed && v > 0 ? "+" : "")) + s;
  }
  function niceMax(v) {
    if (v <= 0) return 1;
    var p = Math.pow(10, Math.floor(Math.log10(v))), n = v / p;
    return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 2.5 ? 2.5 : n <= 5 ? 5 : 10) * p;
  }
  function niceStep(range, target) {
    var raw = range / target, p = Math.pow(10, Math.floor(Math.log10(raw))), n = raw / p;
    return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 2.5 ? 2.5 : n <= 5 ? 5 : 10) * p;
  }
  var tip;
  function showTip(e, text) {
    if (!tip) { tip = document.createElement("div"); tip.className = "chart-tip"; tip.setAttribute("aria-hidden", "true"); document.body.appendChild(tip); }
    tip.textContent = text; tip.style.display = "block";
    tip.style.left = Math.min(e.clientX + 12, window.innerWidth - tip.offsetWidth - 8) + "px";
    tip.style.top = (e.clientY - 34) + "px";
  }
  function hideTip() { if (tip) tip.style.display = "none"; }

  function drawChart(host) {
    var spec;
    try { spec = JSON.parse(host.getAttribute("data-chart")); } catch (e) { return; }
    host.innerHTML = "";
    var colors = [css("--chart-1"), css("--chart-2")], neg = css("--chart-neg");
    var series = spec.series, labels = spec.labels, f = spec.format;
    signed = !!spec.signed;
    var all = [];
    series.forEach(function (s) { s.values.forEach(function (v) { if (v !== null) all.push(v); }); });
    var lo = Math.min(0, Math.min.apply(null, all)), hi = Math.max(0, Math.max.apply(null, all));

    if (series.length > 1) {
      var lg = document.createElement("ul"); lg.className = "chart-legend"; lg.setAttribute("aria-hidden", "true");
      series.forEach(function (s, i) { var li = document.createElement("li"); li.innerHTML = '<span style="background:' + colors[i % 2] + '"></span>'; li.appendChild(document.createTextNode(s.name)); lg.appendChild(li); });
      host.appendChild(lg);
    }

    if (spec.type === "hbar") {
      var W = Math.max(300, Math.min(760, host.clientWidth || 720));
      var rowH = 30, padL = Math.min(190, Math.round(W * 0.4)), padR = 64, H = labels.length * rowH + 10;
      var maxChars = Math.floor((padL - 12) / 6.6);
      var svg = el("svg", { viewBox: "0 0 " + W + " " + H, "aria-hidden": "true", focusable: "false" }, host);
      var max = niceMax(Math.max(hi, -lo)), x = function (v) { return padL + (Math.abs(v) / max) * (W - padL - padR); };
      labels.forEach(function (lab, i) {
        var v = series[0].values[i], y = i * rowH + 4;
        var t = el("text", { x: padL - 10, y: y + rowH / 2 + 1, "text-anchor": "end", "dominant-baseline": "middle" }, svg);
        t.textContent = lab.length > maxChars ? lab.slice(0, maxChars - 1) + "…" : lab;
        if (lab.length > maxChars) { var tt = el("title", {}, t); tt.textContent = lab; }
        var r = el("rect", { x: padL, y: y + 4, width: Math.max(1, x(v) - padL), height: rowH - 10, rx: 3, fill: v < 0 ? neg : colors[0] }, svg);
        var vt = el("text", { x: x(v) + 6, y: y + rowH / 2 + 1, "dominant-baseline": "middle", class: "val" }, svg);
        vt.textContent = fmt(v, f);
        r.addEventListener("mousemove", function (e) { showTip(e, lab + ": " + fmt(v, f)); });
        r.addEventListener("mouseleave", hideTip);
      });
      return;
    }

    // vertical (grouped) bars
    var W2 = Math.max(300, Math.min(760, host.clientWidth || 720)), narrow = W2 < 520;
    var H2 = narrow ? 260 : 300, pl = 58, pr = 10, pt = 18, pb = 46;
    var svg2 = el("svg", { viewBox: "0 0 " + W2 + " " + H2, "aria-hidden": "true", focusable: "false" }, host);
    var step = niceStep(hi - lo || 1, 4);
    var top = Math.ceil(hi / step) * step, bot = Math.floor(lo / step) * step;
    if (top === hi && hi > 0) top += step * 0.25;   // headroom for value labels
    if (bot === lo && lo < 0) bot -= step * 0.25;
    if (top === bot) top = bot + 1;                  // all-zero data
    var y = function (v) { return pt + (top - v) / (top - bot) * (H2 - pt - pb); };
    var g = el("g", { class: "grid" }, svg2);
    for (var gv = bot; gv <= top + step * 1e-9; gv += step) {
      el("line", { x1: pl, x2: W2 - pr, y1: y(gv), y2: y(gv) }, g);
      var tl = el("text", { x: pl - 8, y: y(gv), "text-anchor": "end", "dominant-baseline": "middle" }, svg2);
      tl.textContent = fmt(gv, f, true);
    }
    el("line", { x1: pl, x2: W2 - pr, y1: y(Math.max(bot, 0)), y2: y(Math.max(bot, 0)), class: "axis", "stroke-width": 1.5 }, svg2);
    var band = (W2 - pl - pr) / labels.length, gap = band * 0.22, bw = (band - gap) / series.length;
    var showVals = labels.length * series.length <= (narrow ? 6 : 10);
    labels.forEach(function (lab, i) {
      var x0 = pl + i * band + gap / 2;
      series.forEach(function (s, j) {
        var v = s.values[i]; if (v === null) return;
        var base = Math.max(bot, 0), y1 = y(Math.max(v, base)), y2 = y(Math.min(v, base));
        var fill = (series.length === 1 && v < 0) ? neg : colors[j % 2];
        var r = el("rect", { x: x0 + j * bw, y: y1, width: Math.max(1, bw - 2), height: Math.max(1, y2 - y1), rx: 2, fill: fill }, svg2);
        r.addEventListener("mousemove", function (e) { showTip(e, lab + " · " + s.name + ": " + fmt(v, f)); });
        r.addEventListener("mouseleave", hideTip);
        if (showVals) {
          var vt = el("text", { x: x0 + j * bw + (bw - 2) / 2, y: v >= 0 ? y1 - 5 : y2 + 13, "text-anchor": "middle", class: "val" }, svg2);
          vt.textContent = fmt(v, f);
        }
      });
      var xl = el("text", { x: pl + i * band + band / 2, y: H2 - pb + 20, "text-anchor": "middle" }, svg2);
      if (narrow) xl.style.fontSize = "10.5px";
      var words = String(lab).split(" ");
      if (narrow && words.length > 1 && band < 90) {   // wrap long category labels onto two lines
        xl.textContent = "";
        var a = el("tspan", { x: pl + i * band + band / 2, dy: 0 }, xl); a.textContent = words[0];
        var b = el("tspan", { x: pl + i * band + band / 2, dy: 14 }, xl); b.textContent = words.slice(1).join(" ");
      } else {
        xl.textContent = lab;
      }
    });
  }

  var charts = document.querySelectorAll(".chart-canvas[data-chart]");
  charts.forEach(drawChart);
  var lastW = window.innerWidth, timer;
  window.addEventListener("resize", function () {
    if (Math.abs(window.innerWidth - lastW) < 40) return;   // ignore mobile URL-bar jitter
    lastW = window.innerWidth; clearTimeout(timer);
    timer = setTimeout(function () { charts.forEach(drawChart); }, 150);
  });
})();
