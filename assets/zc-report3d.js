/* ZirconAI — modèle de reporting 3D : évolution de l'usage de l'IA et gains de productivité.
   Rendu canvas sans dépendance (projection 3D maison). Les données restent dans le navigateur. */
(function () {
  "use strict";
  var root = document.getElementById("zc-r3d");
  if (!root) return;
  var $ = function (s) { return root.querySelector(s); };
  var canvas = $("canvas"), ctx = canvas.getContext("2d");
  var tip = $(".zc-r3d-tip"), slider = $("input[type=range]"), playBtn = $("[data-act=play]");
  var area = $("textarea"), msg = $(".zc-r3d-msg");
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var SAMPLE = area.value;
  var SERIES = [
    { key: "users", label: "Utilisateurs actifs de l'IA", color: [143, 183, 255], fmt: function (v) { return fmtN(v); } },
    { key: "req", label: "Requêtes IA", color: [231, 196, 104], fmt: function (v) { return fmtN(v); } },
    { key: "hours", label: "Heures gagnées", color: [102, 226, 145], fmt: function (v) { return fmtN(v) + " h"; } }
  ];
  var data = [], shown = 0, grow = 0, yaw = -0.62, pitch = 0.42, drag = null, auto = !reduce, hover = null, playing = false, faces = [];
  var W = 0, H = 0, DPR = 1;

  function fmtN(v) { return Math.round(v).toLocaleString("fr-FR"); }
  function parse(txt) {
    var rows = txt.split(/\r?\n/).map(function (l) { return l.trim(); }).filter(Boolean), out = [];
    rows.forEach(function (l, i) {
      var c = l.split(/[;\t]/).map(function (x) { return x.trim(); });
      if (i === 0 && isNaN(parseFloat(c[1]))) return; // en-tête
      if (c.length < 4) throw new Error("Ligne " + (i + 1) + " : 4 colonnes attendues (mois ; utilisateurs ; requêtes ; heures).");
      var n = c.slice(1, 4).map(function (x) { return parseFloat(x.replace(/\s/g, "").replace(",", ".")); });
      if (n.some(function (x) { return !isFinite(x) || x < 0; })) throw new Error("Ligne " + (i + 1) + " : valeurs numériques positives attendues.");
      out.push({ m: c[0], users: n[0], req: n[1], hours: n[2] });
    });
    if (out.length < 2) throw new Error("Au moins deux mois sont nécessaires.");
    if (out.length > 36) throw new Error("36 mois au maximum.");
    return out;
  }
  function load(txt, quiet) {
    try {
      data = parse(txt); shown = data.length; grow = reduce ? 1 : 0;
      slider.max = data.length; slider.value = data.length;
      msg.textContent = quiet ? "" : data.length + " mois chargés.";
      msg.className = "zc-r3d-msg";
      kpis();
    } catch (e) { msg.textContent = e.message; msg.className = "zc-r3d-msg err"; }
  }

  /* ---------- indicateurs ---------- */
  function kpis() {
    var n = Math.max(1, shown), first = data[0], cur = data[n - 1];
    var hm = parseFloat($("input[name=hm]").value) || 151.67;
    var cumH = data.slice(0, n).reduce(function (a, d) { return a + d.hours; }, 0);
    var prod = cur.users > 0 ? cur.hours / (cur.users * hm) * 100 : 0;
    var g = function (a, b) { return a > 0 ? Math.round((b - a) / a * 100) : null; };
    var set = function (k, v, sub) { root.querySelector('[data-k="' + k + '"] b').textContent = v; root.querySelector('[data-k="' + k + '"] i').textContent = sub; };
    set("month", cur.m, "mois affiché (" + n + "/" + data.length + ")");
    var gu = g(first.users, cur.users), gr = g(first.req, cur.req);
    set("users", fmtN(cur.users), gu === null ? "" : (gu >= 0 ? "+" : "") + gu + " % depuis " + first.m);
    set("req", fmtN(cur.req), gr === null ? "" : (gr >= 0 ? "+" : "") + gr + " % depuis " + first.m);
    set("hours", fmtN(cumH) + " h", "cumulées sur la période");
    set("prod", prod.toLocaleString("fr-FR", { maximumFractionDigits: 1 }) + " %", "du temps de travail des utilisateurs libéré");
  }

  /* ---------- projection 3D ---------- */
  function resize() {
    DPR = Math.min(2, window.devicePixelRatio || 1);
    W = canvas.clientWidth; H = canvas.clientHeight;
    canvas.width = W * DPR; canvas.height = H * DPR; ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  }
  function proj(x, y, z) {
    var cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
    var x1 = x * cy - z * sy, z1 = x * sy + z * cy;
    var y1 = y * cp - z1 * sp, z2 = y * sp + z1 * cp;
    var d = 9, s = Math.min(W * (W < 600 ? 1.15 : 1), H * 1.7) / 10.5 * d / (d + z2);
    return { x: W / 2 + x1 * s, y: H * 0.7 - y1 * s, z: z2 };
  }
  function shade(c, k, a) { return "rgba(" + Math.round(c[0] * k) + "," + Math.round(c[1] * k) + "," + Math.round(c[2] * k) + "," + (a || 1) + ")"; }

  function draw() {
    ctx.clearRect(0, 0, W, H);
    if (!data.length) return;
    var n = data.length, span = 7.2, step = span / n, bw = step * 0.62, depth = 0.9, gap = 1.15;
    var max = SERIES.map(function (s) { return Math.max.apply(null, data.map(function (d) { return d[s.key]; })) || 1; });
    var x0 = -span / 2, z0 = -gap * (SERIES.length - 1) / 2, Hmax = 2.7;
    // grille au sol
    ctx.lineWidth = 1;
    for (var i = 0; i <= n; i++) { var a = proj(x0 + i * step, 0, z0 - 0.7), b = proj(x0 + i * step, 0, -z0 + 0.7); line(a, b, "rgba(237,230,214,.07)"); }
    for (var j = 0; j <= SERIES.length; j++) { var zz = z0 - 0.7 + j * ((-2 * z0 + 1.4) / SERIES.length); line(proj(x0, 0, zz), proj(x0 + span, 0, zz), "rgba(237,230,214,.07)"); }
    // boîtes
    faces = [];
    var boxes = [];
    SERIES.forEach(function (s, si) {
      data.forEach(function (d, i) {
        if (i >= shown) return;
        var h = Math.max(0.03, d[s.key] / max[si] * Hmax * ease(Math.min(1, grow * 1.4 - i / n * 0.4)));
        var cx = x0 + i * step + step / 2, cz = z0 + (SERIES.length - 1 - si) * gap;
        boxes.push({ s: s, si: si, i: i, d: d, h: h, x: cx - bw / 2, z: cz - depth / 2, cz: cz, cx: cx });
      });
    });
    boxes.forEach(function (b) { b.zd = proj(b.cx, b.h / 2, b.cz).z; });
    boxes.sort(function (a, b) { return b.zd - a.zd; });
    boxes.forEach(box);
    // courbe de productivité au-dessus de la série « heures »
    var hs = SERIES.length - 1, pts = [];
    for (var k = 0; k < shown; k++) { var bb = boxes.filter(function (b) { return b.si === hs && b.i === k; })[0]; if (bb) pts.push(proj(bb.cx, bb.h + 0.25, bb.cz)); }
    if (pts.length > 1) {
      ctx.beginPath(); ctx.moveTo(pts[0].x, pts[0].y); pts.forEach(function (p) { ctx.lineTo(p.x, p.y); });
      ctx.strokeStyle = "rgba(102,226,145,.9)"; ctx.lineWidth = 2; ctx.stroke();
      pts.forEach(function (p) { ctx.beginPath(); ctx.arc(p.x, p.y, 2.6, 0, 6.3); ctx.fillStyle = "#66e291"; ctx.fill(); });
    }
    // libellés des mois
    ctx.font = "11px 'JetBrains Mono', monospace"; ctx.fillStyle = "rgba(201,192,172,.85)"; ctx.textAlign = "center";
    var every = Math.ceil(n / (W < 600 ? 4 : 12));
    data.forEach(function (d, i) { if (i % every) return; var p = proj(x0 + i * step + step / 2, 0, -z0 + 1.05); ctx.fillText(d.m, p.x, p.y + 4); });
  }
  function line(a, b, c) { ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.strokeStyle = c; ctx.stroke(); }
  function ease(t) { t = Math.max(0, t); return 1 - Math.pow(1 - t, 3); }
  function box(b) {
    var x = b.x, z = b.z, w = b.cx * 2 - b.x * 2, d = (b.cz - b.z) * 2, h = b.h;
    var P = function (dx, dy, dz) { return proj(x + dx, dy, z + dz); };
    var v = [P(0, 0, 0), P(w, 0, 0), P(w, 0, d), P(0, 0, d), P(0, h, 0), P(w, h, 0), P(w, h, d), P(0, h, d)];
    var F = [[0, 1, 5, 4, 0.62], [1, 2, 6, 5, 0.78], [2, 3, 7, 6, 0.62], [3, 0, 4, 7, 0.78], [4, 5, 6, 7, 1.0]];
    var hot = hover && hover.si === b.si && hover.i === b.i;
    F.map(function (f) { return { f: f, z: (v[f[0]].z + v[f[1]].z + v[f[2]].z + v[f[3]].z) / 4 }; })
      .sort(function (a, c) { return c.z - a.z; })
      .forEach(function (o) {
        var f = o.f; ctx.beginPath(); ctx.moveTo(v[f[0]].x, v[f[0]].y);
        for (var q = 1; q < 4; q++) ctx.lineTo(v[f[q]].x, v[f[q]].y);
        ctx.closePath(); ctx.fillStyle = shade(b.s.color, f[4] * (hot ? 1.12 : 0.92), 0.95); ctx.fill();
        ctx.strokeStyle = "rgba(10,22,32,.55)"; ctx.lineWidth = 0.8; ctx.stroke();
      });
    var path = new Path2D(); [0, 1, 5, 6, 7, 3].forEach(function (k, q) { q ? path.lineTo(v[k].x, v[k].y) : path.moveTo(v[k].x, v[k].y); }); path.closePath();
    faces.push({ path: path, b: b });
  }

  /* ---------- boucle d'animation ---------- */
  var last = 0;
  function frame(t) {
    var dt = Math.min(50, t - (last || t)); last = t;
    if (grow < 1) grow = Math.min(1, grow + dt / 1400);
    if (auto && !drag) yaw += dt * 0.00012;
    draw();
    requestAnimationFrame(frame);
  }

  /* ---------- interactions ---------- */
  canvas.addEventListener("pointerdown", function (e) { drag = { x: e.clientX, y: e.clientY, yaw: yaw, pitch: pitch }; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener("pointerup", function () { drag = null; });
  canvas.addEventListener("pointermove", function (e) {
    var r = canvas.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top;
    if (drag) { yaw = drag.yaw + (e.clientX - drag.x) * 0.008; pitch = Math.max(0.12, Math.min(1.1, drag.pitch + (e.clientY - drag.y) * 0.005)); return; }
    hover = null;
    for (var k = faces.length - 1; k >= 0; k--) { if (ctx.isPointInPath(faces[k].path, mx * DPR, my * DPR)) { hover = faces[k].b; break; } }
    if (hover) {
      tip.hidden = false; tip.style.left = Math.min(mx + 14, W - 210) + "px"; tip.style.top = Math.max(0, my - 54) + "px";
      tip.innerHTML = "<b></b><span></span>"; tip.firstChild.textContent = hover.d.m; tip.lastChild.textContent = hover.s.label + " : " + hover.s.fmt(hover.d[hover.s.key]);
    } else tip.hidden = true;
  });
  canvas.addEventListener("pointerleave", function () { hover = null; tip.hidden = true; });
  canvas.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") yaw -= 0.15; else if (e.key === "ArrowRight") yaw += 0.15;
    else if (e.key === "ArrowUp") pitch = Math.min(1.1, pitch + 0.08); else if (e.key === "ArrowDown") pitch = Math.max(0.12, pitch - 0.08); else return;
    e.preventDefault();
  });
  slider.addEventListener("input", function () { shown = +slider.value; kpis(); });
  $("input[name=hm]").addEventListener("input", kpis);
  root.addEventListener("click", function (e) {
    var act = e.target.getAttribute && e.target.getAttribute("data-act");
    if (act === "rotate") { auto = !auto; e.target.setAttribute("aria-pressed", auto ? "true" : "false"); }
    if (act === "apply") load(area.value);
    if (act === "sample") { area.value = SAMPLE; load(SAMPLE); }
    if (act === "play") {
      if (playing) return; playing = true; playBtn.disabled = true; shown = 1; slider.value = 1; kpis();
      var id = setInterval(function () {
        shown++; slider.value = shown; kpis();
        if (shown >= data.length) { clearInterval(id); playing = false; playBtn.disabled = false; }
      }, reduce ? 120 : 650);
    }
  });
  window.addEventListener("resize", resize);
  resize(); load(SAMPLE, true); requestAnimationFrame(frame);
})();
