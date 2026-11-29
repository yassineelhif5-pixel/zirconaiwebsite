/* ZirconAI — interactions partagées : navigation, équipe IA, visualisation, skills, formulaire */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var EN = (document.documentElement.lang || "fr").slice(0, 2) === "en";
  var T = EN ? {
    soonChat: "Live conversation with this agent will open on the site as soon as its inference service is connected. In the meantime, Victor can direct you.",
    talkVictor: "Talk to Victor", placeholder: "Write your message…", send: "Send",
    hello: function (n) { return "Hello, I'm " + n + ". How can I help you?"; },
    sending: "Sending…", ok: "Thank you — your message has been sent. A ZirconAI team member will get back to you shortly.",
    err: "Sending failed. Please try again or email us directly at ", play: "Pause", pause: "Play the demo",
    caps: "Capabilities", skills: "Skills", collab: "Works with", status: "Status", tools: "Authorised tools"
  } : {
    soonChat: "La conversation en direct avec cet agent sera ouverte sur le site dès que son service d'inférence sera connecté. En attendant, Victor peut vous orienter.",
    talkVictor: "Parler à Victor", placeholder: "Écrivez votre message…", send: "Envoyer",
    hello: function (n) { return "Bonjour, je suis " + n + ". Comment puis-je vous aider ?"; },
    sending: "Envoi en cours…", ok: "Merci, votre message a bien été envoyé. Un membre de l'équipe ZirconAI vous répondra rapidement.",
    err: "L'envoi a échoué. Réessayez ou écrivez-nous directement à ", play: "Pause", pause: "Lancer la démonstration",
    caps: "Capacités", skills: "Skills", collab: "Collabore avec", status: "Statut", tools: "Outils autorisés"
  };
  var MAIL = "ContactAI@zirconai.fr";
  function esc(s) { var d = document.createElement("div"); d.textContent = s; return d.innerHTML; }

  /* ---------------- Navigation ---------------- */
  var burger = $(".zc-burger"), nav = $(".zc-nav");
  if (burger && nav) {
    burger.addEventListener("click", function () {
      var o = nav.classList.toggle("open");
      burger.setAttribute("aria-expanded", o ? "true" : "false");
      burger.textContent = o ? "✕" : "☰";
    });
  }
  $$(".zc-dd > button").forEach(function (b) {
    b.addEventListener("click", function (e) {
      e.stopPropagation();
      var dd = b.parentNode, o = !dd.classList.contains("open");
      $$(".zc-dd.open").forEach(function (x) { if (x !== dd) { x.classList.remove("open"); x.firstElementChild.setAttribute("aria-expanded", "false"); } });
      dd.classList.toggle("open", o);
      b.setAttribute("aria-expanded", o ? "true" : "false");
    });
  });
  document.addEventListener("click", function () { $$(".zc-dd.open").forEach(function (x) { x.classList.remove("open"); }); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") $$(".zc-dd.open").forEach(function (x) { x.classList.remove("open"); }); });
  // "Talk to Victor" triggers anywhere
  $$("[data-talk-victor]").forEach(function (a) {
    a.addEventListener("click", function (e) {
      var card = $('.zc-agent[data-agent="victor"]');
      if (card) { e.preventDefault(); card.click(); return; }
      if (window.ZirconAssistant) { e.preventDefault(); if (nav) nav.classList.remove("open"); window.ZirconAssistant.open(); }
    });
  });

  /* ---------------- AI team popups ---------------- */
  var dataEl = $("#zc-agents-data");
  if (dataEl) {
    var agents = JSON.parse(dataEl.textContent);
    var byId = {}; agents.forEach(function (a) { byId[a.id] = a; });
    var modal = document.createElement("div");
    modal.className = "zc-modal"; modal.setAttribute("role", "dialog"); modal.setAttribute("aria-modal", "true");
    modal.innerHTML = '<div class="zc-modal-box"><button class="zc-modal-x" type="button" aria-label="Fermer">✕</button><div class="zc-modal-body"></div></div>';
    document.body.appendChild(modal);
    var body = $(".zc-modal-body", modal), lastFocus = null;
    function close() { modal.classList.remove("open"); document.documentElement.style.overflow = ""; if (lastFocus) lastFocus.focus(); }
    $(".zc-modal-x", modal).addEventListener("click", close);
    modal.addEventListener("click", function (e) { if (e.target === modal) close(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && modal.classList.contains("open")) close(); });
    function list(a) { return "<ul>" + a.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>"; }
    function open(id, trigger) {
      var a = byId[id]; if (!a) return;
      lastFocus = trigger || document.activeElement;
      var portrait = $('.zc-agent[data-agent="' + id + '"] svg');
      var collab = (a.collab || []).map(function (c) { return byId[c] ? '<button type="button" data-goto="' + c + '">' + esc(byId[c].name) + "</button>" : ""; }).join("");
      var live = a.status === "available";
      body.innerHTML =
        '<div class="zc-modal-head">' + (portrait ? portrait.outerHTML : "") +
        '<div><span class="zc-badge st-' + a.status + '">' + esc(a.statusLabel) + '</span><h2 id="zc-agent-title">' + esc(a.name) + '</h2><p style="color:#E7C468;margin:4px 0 0">' + esc(a.role) + "</p>" +
        (a.quote ? '<p style="font-family:Fraunces,serif;font-style:italic;color:#C9C0AC;margin-top:8px">« ' + esc(a.quote) + " »</p>" : "") + "</div></div>" +
        '<p style="margin-top:18px;color:#C9C0AC">' + esc(a.desc) + "</p>" +
        '<div class="zc-modal-cols"><div><h3>' + T.caps + "</h3>" + list(a.caps) + '</div><div><h3>' + T.skills + '</h3><div class="zc-chips">' +
        a.skills.map(function (s) { return "<span>" + esc(s) + "</span>"; }).join("") + '</div><h3 style="margin-top:16px">' + T.tools + "</h3>" + list(a.tools) +
        '<h3 style="margin-top:16px">' + T.collab + '</h3><div class="zc-chips">' + collab + "</div></div></div>" +
        '<div class="zc-chat"><div class="zc-chat-log" aria-live="polite"></div><form><input type="text" maxlength="500" aria-label="' + T.placeholder + '" placeholder="' + T.placeholder + '"' + (live ? "" : " disabled") +
        '><button type="submit"' + (live ? "" : " disabled") + ">" + T.send + "</button></form></div>";
      modal.setAttribute("aria-labelledby", "zc-agent-title");
      var log = $(".zc-chat-log", body), form = $("form", body), input = $("input", form);
      function add(html, who) { var m = document.createElement("div"); m.className = "m " + who; m.innerHTML = html; log.appendChild(m); log.scrollTop = log.scrollHeight; }
      if (live) add(esc(T.hello(a.name)), "bot");
      else add(esc(T.soonChat) + ' <a href="#" data-goto="victor">' + T.talkVictor + " →</a>", "bot");
      form.addEventListener("submit", function (e) {
        e.preventDefault(); var v = input.value.trim(); if (!v) return; input.value = "";
        add(esc(v), "me");
        if (window.ZirconAssistant && window.ZirconAssistant.answer) {
          window.ZirconAssistant.answer(v, a.id).then(function (h) { add(h, "bot"); });
        }
      });
      $$("[data-goto]", body).forEach(function (b) { b.addEventListener("click", function (e) { e.preventDefault(); open(b.getAttribute("data-goto"), lastFocus); }); });
      modal.classList.add("open"); document.documentElement.style.overflow = "hidden";
      setTimeout(function () { (live ? input : $(".zc-modal-x", modal)).focus(); }, 50);
    }
    $$(".zc-agent").forEach(function (c) { c.addEventListener("click", function () { open(c.getAttribute("data-agent"), c); }); });
    if (location.hash === "#victor") setTimeout(function () { open("victor"); }, 200);
  }

  /* ---------------- Connected intelligence animation ---------------- */
  var net = $(".zc-net");
  if (net) {
    var steps = $$(".zc-steps li", net), n = steps.length, cur = 0, timer = null;
    var btn = $(".zc-net-play", net);
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    function show(i) {
      cur = i;
      steps.forEach(function (s, k) { s.classList.toggle("on", k === i); });
      $$("[data-steps]", net).forEach(function (el) {
        el.classList.toggle("on", el.getAttribute("data-steps").split(",").indexOf(String(i + 1)) >= 0);
      });
    }
    function play() { timer = setInterval(function () { show((cur + 1) % n); }, 1900); if (btn) btn.textContent = T.play; }
    function stop() { clearInterval(timer); timer = null; if (btn) btn.textContent = T.pause; }
    steps.forEach(function (s, k) { s.addEventListener("click", function () { stop(); show(k); }); s.tabIndex = 0; s.addEventListener("keydown", function (e) { if (e.key === "Enter") { stop(); show(k); } }); });
    if (btn) btn.addEventListener("click", function () { timer ? stop() : play(); });
    show(0);
    if (!reduce && "IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting && !timer) play(); else if (!e.isIntersecting && timer) stop(); }); }, { threshold: 0.3 });
      io.observe(net);
    }
  }

  /* ---------------- Skills filter ---------------- */
  $$(".zc-filter").forEach(function (f) {
    var target = $(f.getAttribute("data-target"));
    $$("button", f).forEach(function (b) {
      b.addEventListener("click", function () {
        $$("button", f).forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        var v = b.getAttribute("data-filter");
        $$("[data-cat]", target).forEach(function (c) { c.hidden = !(v === "all" || c.getAttribute("data-cat").split(" ").indexOf(v) >= 0); });
      });
    });
  });

  /* ---------------- Contact form ---------------- */
  var form = $("#zc-contact");
  if (form) {
    var msg = $(".zc-form-msg", form), sub = $("button[type=submit]", form);
    var params = new URLSearchParams(location.search), interest = params.get("interet") || params.get("interest");
    if (interest) { var sel = form.elements.interest; for (var i = 0; i < sel.options.length; i++) if (sel.options[i].value === interest) sel.selectedIndex = i; }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      msg.className = "zc-form-msg"; msg.textContent = "";
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var data = {}; new FormData(form).forEach(function (v, k) { data[k] = v; });
      data.consent = form.elements.consent.checked; data.lang = EN ? "en" : "fr"; data.page = location.pathname;
      sub.disabled = true; var label = sub.textContent; sub.textContent = T.sending;
      fetch("/api/contact", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok || !j.ok) throw new Error(j.error || r.status); }); })
        .then(function () { msg.className = "zc-form-msg ok"; msg.textContent = T.ok; form.reset(); if (window.turnstile) try { window.turnstile.reset(); } catch (x) {} })
        .catch(function (err) { msg.className = "zc-form-msg err"; msg.innerHTML = esc(T.err) + '<a href="mailto:' + MAIL + '">' + MAIL + '</a>. <small style="opacity:.7">(code : ' + esc(String(err && err.message || "network")) + ")</small>"; })
        .then(function () { sub.disabled = false; sub.textContent = label; });
    });
  }
})();
