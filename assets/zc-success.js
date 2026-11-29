/* ZirconAI — rubrique Réalisations : filtres de la matrice AI Skills et simulateur ROI. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------------- Matrice AI Skills : filtres catégorie + statut ---------------- */
  var matrix = $("#zc-matrix");
  if (matrix) {
    var state = { cat: "all", status: "all" };
    var count = $(".zc-mcount", matrix);
    var apply = function () {
      var shown = 0;
      $$(".zc-cap", matrix).forEach(function (c) {
        var ok = (state.cat === "all" || c.getAttribute("data-cat") === state.cat) &&
                 (state.status === "all" || c.getAttribute("data-status") === state.status);
        c.hidden = !ok;
        if (ok) shown++;
      });
      $$(".zc-capgroup", matrix).forEach(function (g) { g.hidden = !$(".zc-cap:not([hidden])", g); });
      if (count) count.textContent = shown + (shown > 1 ? " compétences affichées" : " compétence affichée");
    };
    $$(".zc-mfilter", matrix).forEach(function (f) {
      var key = f.getAttribute("data-key");
      $$("button", f).forEach(function (b) {
        b.addEventListener("click", function () {
          $$("button", f).forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
          state[key] = b.getAttribute("data-v");
          apply();
        });
      });
    });
    if (location.hash.indexOf("#cap-") === 0) { var t = $(location.hash); if (t) t.open = true; }
    apply();
  }

  /* ---------------- Simulateur ROI ---------------- */
  var sim = $("#zc-sim");
  if (!sim) return;
  var form = $("form", sim);
  var WEEKS_PER_MONTH = 52 / 12;
  var eur = function (v) { return Math.round(v).toLocaleString("fr-FR") + " €"; };
  var out = function (k) { return $('[data-out="' + k + '"]', sim); };
  var num = function (name) {
    var el = form.elements[name], v = parseFloat(String(el.value).replace(",", "."));
    var bad = !isFinite(v) || v < 0 || (name === "auto" && v > 100);
    el.setAttribute("aria-invalid", bad ? "true" : "false");
    return bad ? null : v;
  };

  function compute() {
    var people = num("people"), rate = num("rate"), hours = num("hours"), auto = num("auto"), project = num("project"), run = num("run");
    if ([people, rate, hours, auto, project, run].some(function (v) { return v === null; })) {
      ["monthly", "annual", "roi", "payback"].forEach(function (k) { out(k).textContent = "—"; });
      out("monthlyNet").textContent = "Valeurs à corriger (nombres positifs, automatisation entre 0 et 100 %)";
      out("annualNet").textContent = ""; out("hoursSaved").textContent = "";
      drawChart(null, null); return;
    }
    var hoursSaved = people * hours * WEEKS_PER_MONTH * auto / 100;      // heures libérées par mois
    var gross = hoursSaved * rate;                                       // économies mensuelles brutes
    var net = gross - run;                                               // gain mensuel net
    var annualNet = net * 12;                                            // gain annuel net (hors revenus supplémentaires)
    out("monthly").textContent = eur(gross);
    out("monthlyNet").textContent = "Net après fonctionnement : " + eur(net) + " / mois";
    out("annual").textContent = eur(gross * 12);
    out("annualNet").textContent = "Gain annuel net : " + eur(annualNet);
    var roiEl = out("roi"), pb = out("payback");
    if (project > 0) {
      var roi = annualNet / project * 100;
      roiEl.textContent = Math.round(roi).toLocaleString("fr-FR") + " %";
      roiEl.classList.toggle("neg", roi < 0);
    } else { roiEl.textContent = "n/a"; roiEl.classList.remove("neg"); }
    if (net > 0) {
      var m = project / net;
      pb.textContent = m < 1 ? "< 1 mois" : (Math.round(m * 10) / 10).toLocaleString("fr-FR") + " mois";
      pb.classList.remove("neg");
    } else { pb.textContent = "Non atteint"; pb.classList.add("neg"); }
    out("hoursSaved").textContent = Math.round(hoursSaved).toLocaleString("fr-FR") + " h libérées par mois";
    drawChart(project, net);
  }

  function drawChart(project, net) {
    var svg = out("chart"), NS = "http://www.w3.org/2000/svg";
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    if (project === null) return;
    var W = 640, H = 240, L = 70, R = 14, T = 14, B = 30, months = 36, pts = [];
    for (var i = 0; i <= months; i++) pts.push(-project + net * i);
    var min = Math.min(0, Math.min.apply(null, pts)), max = Math.max(0, Math.max.apply(null, pts));
    if (max === min) max = min + 1;
    var x = function (i) { return L + (W - L - R) * i / months; };
    var y = function (v) { return T + (H - T - B) * (max - v) / (max - min); };
    var el = function (n, a, txt) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); if (txt) e.textContent = txt; svg.appendChild(e); return e; };
    [min, (min + max) / 2, max].forEach(function (v) {
      el("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), stroke: "rgba(237,230,214,.10)" });
      el("text", { x: L - 8, y: y(v) + 4, "text-anchor": "end", fill: "#C9C0AC", "font-size": "11", "font-family": "JetBrains Mono, monospace" }, Math.round(v / 1000).toLocaleString("fr-FR") + " k€");
    });
    el("line", { x1: L, x2: W - R, y1: y(0), y2: y(0), stroke: "rgba(201,166,72,.6)", "stroke-dasharray": "4 4" });
    [0, 12, 24, 36].forEach(function (m) {
      el("text", { x: x(m), y: H - 8, "text-anchor": "middle", fill: "#C9C0AC", "font-size": "11", "font-family": "JetBrains Mono, monospace" }, m === 0 ? "M0" : "M" + m);
    });
    var d = pts.map(function (v, i) { return (i ? "L" : "M") + x(i).toFixed(1) + " " + y(v).toFixed(1); }).join(" ");
    el("path", { d: d + " L" + x(months) + " " + y(min) + " L" + x(0) + " " + y(min) + " Z", fill: "rgba(201,166,72,.08)" });
    el("path", { d: d, fill: "none", stroke: net > 0 ? "#E7C468" : "#ff8a7a", "stroke-width": "2.5" });
    if (net > 0 && project / net <= months) {
      var bm = project / net;
      el("circle", { cx: x(bm), cy: y(0), r: 5, fill: "#66e291" });
      el("text", { x: Math.min(x(bm) + 8, W - 120), y: y(0) - 8, fill: "#66e291", "font-size": "11", "font-family": "JetBrains Mono, monospace" }, "Retour sur investissement");
    }
  }

  form.addEventListener("input", compute);
  form.addEventListener("reset", function () { setTimeout(compute, 0); });
  form.addEventListener("submit", function (e) { e.preventDefault(); compute(); });
  compute();
})();
