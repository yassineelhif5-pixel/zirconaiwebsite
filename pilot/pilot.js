(() => {
  "use strict";
  const config = window.ZIRCONAI_PILOT_CONFIG || {};
  const apiBase = String(config.apiBaseUrl || "").replace(/\/$/, "");
  const supabaseUrl = String(config.supabaseUrl || "").replace(/\/$/, "");
  const anonKey = String(config.supabaseAnonKey || "");
  const $ = (id) => document.getElementById(id);
  const loginView = $("login-view");
  const appView = $("app-view");
  const loginError = $("login-error");
  const banner = $("status-banner");
  let session = null;
  let refreshPromise = null;

  const configReady = () =>
    apiBase.startsWith("https://") &&
    supabaseUrl.startsWith("https://") &&
    anonKey.length > 20 &&
    !anonKey.startsWith("REMPLACER");

  function setBanner(message, error = false) {
    banner.textContent = message;
    banner.classList.toggle("error-state", error);
  }

  function storeSession(value) {
    session = value;
    if (value) sessionStorage.setItem("zc_pilot_session", JSON.stringify(value));
    else sessionStorage.removeItem("zc_pilot_session");
  }

  function readSession() {
    try {
      const value = JSON.parse(sessionStorage.getItem("zc_pilot_session") || "null");
      if (value && typeof value.access_token === "string" && typeof value.refresh_token === "string") return value;
    } catch (_) { /* Invalid local session: discard it. */ }
    sessionStorage.removeItem("zc_pilot_session");
    return null;
  }

  async function supabaseAuth(path, payload) {
    const response = await fetch(supabaseUrl + "/auth/v1/" + path, {
      method: "POST",
      headers: { "Content-Type": "application/json", "apikey": anonKey },
      body: JSON.stringify(payload)
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const message = data.msg || data.message || data.error_description || "Connexion impossible. Vérifiez vos identifiants.";
      throw new Error(message);
    }
    return data;
  }

  async function ensureAccessToken() {
    if (!session) throw new Error("Session absente.");
    if (session.expires_at && Date.now() < (session.expires_at - 60) * 1000) return session.access_token;
    if (refreshPromise) return refreshPromise;
    refreshPromise = (async () => {
      const renewed = await supabaseAuth("token?grant_type=refresh_token", { refresh_token: session.refresh_token });
      storeSession({ ...renewed, expires_at: renewed.expires_at || Math.floor(Date.now() / 1000) + (renewed.expires_in || 3600) });
      return session.access_token;
    })();
    try { return await refreshPromise; }
    catch (error) { storeSession(null); throw error; }
    finally { refreshPromise = null; }
  }

  async function api(path, options = {}) {
    const token = await ensureAccessToken();
    const response = await fetch(apiBase + path, {
      ...options,
      headers: {
        "Accept": "application/json",
        ...(options.headers || {}),
        "Authorization": "Bearer " + token
      }
    });
    const data = await response.json().catch(() => ({}));
    if (response.status === 401) {
      storeSession(null);
      throw new Error("Votre session a expiré. Reconnectez-vous.");
    }
    if (response.status === 403) throw new Error("Accès refusé : ce compte ne dispose pas des droits Platform Pilot.");
    if (!response.ok) throw new Error(data.detail || "Le service est momentanément indisponible.");
    return data;
  }

  function showLogin(message = "") {
    loginView.hidden = false;
    appView.hidden = true;
    loginError.textContent = message;
  }

  function showApp(user) {
    loginView.hidden = true;
    appView.hidden = false;
    $("user-email").textContent = user.email || "Administrateur";
    $("session-email").textContent = user.email || "—";
  }

  async function loadOverview() {
    setBanner("Actualisation des indicateurs de la plateforme…");
    $("refresh-btn").disabled = true;
    try {
      const data = await api("/pilot/overview/");
      const metrics = data.metrics || {};
      Object.entries(metrics).forEach(([key, value]) => {
        const node = $("metric-" + key);
        if (node) node.textContent = Number(value).toLocaleString("fr-FR");
      });
      $("last-refresh").textContent = new Date(data.generated_at || Date.now()).toLocaleString("fr-FR");
      setBanner("Console connectée. Les indicateurs affichés proviennent de Supabase PostgreSQL.");
      $("api-state").textContent = "Connectée";
    } catch (error) {
      setBanner(error.message, true);
      if (!session) showLogin(error.message);
      throw error;
    } finally {
      $("refresh-btn").disabled = false;
    }
  }

  async function validateAndOpen() {
    const user = await api("/me/");
    showApp(user);
    await loadOverview();
  }

  $("login-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    loginError.textContent = "";
    if (!configReady()) {
      loginError.textContent = "Configuration manquante : renseignez la clé publishable/anon dans pilot/config.js.";
      return;
    }
    const button = $("login-form").querySelector("button");
    button.disabled = true;
    button.querySelector("span").textContent = "Connexion…";
    try {
      const email = $("email").value.trim();
      const password = $("password").value;
      const result = await supabaseAuth("token?grant_type=password", { email, password });
      storeSession({ ...result, expires_at: result.expires_at || Math.floor(Date.now() / 1000) + (result.expires_in || 3600) });
      await validateAndOpen();
    } catch (error) {
      storeSession(null);
      showLogin(error.message);
    } finally {
      button.disabled = false;
      button.querySelector("span").textContent = "Accéder à Pilot";
      $("password").value = "";
    }
  });

  $("refresh-btn").addEventListener("click", () => loadOverview().catch(() => {}));
  $("logout-btn").addEventListener("click", async () => {
    const current = session;
    storeSession(null);
    if (current && current.access_token && configReady()) {
      fetch(supabaseUrl + "/auth/v1/logout", {
        method: "POST",
        headers: { "apikey": anonKey, "Authorization": "Bearer " + current.access_token }
      }).catch(() => {});
    }
    showLogin();
  });
  $("menu-btn").addEventListener("click", () => $("sidebar").classList.toggle("open"));
  document.querySelectorAll(".nav-item:not(:disabled)").forEach((button) => {
    button.addEventListener("click", () => {
      document.querySelectorAll(".nav-item").forEach((item) => item.classList.remove("active"));
      button.classList.add("active");
      $("sidebar").classList.remove("open");
    });
  });


  let organizationPage = 1;
  const organizationPageSize = 25;
  let organizationTotal = 0;

  function setOrganizationMessage(message, error = false) {
    const node = $("org-message");
    if (!node) return;
    node.textContent = message;
    node.classList.toggle("error-state", error);
  }

  async function loadOrganizations() {
    setOrganizationMessage("Chargement des organisations…");
    const params = new URLSearchParams({
      page: String(organizationPage),
      page_size: String(organizationPageSize),
      search: $("org-search").value.trim(),
      status: $("org-status").value
    });
    try {
      const result = await api("/pilot/organizations/?" + params.toString());
      organizationTotal = result.total || 0;
      const body = $("org-rows");
      body.replaceChildren();
      (result.items || []).forEach((org) => {
        const tr = document.createElement("tr");
        const values = [org.name, org.slug, String(org.member_count), org.status, new Date(org.created_at).toLocaleDateString("fr-FR")];
        values.forEach((value, index) => {
          const td = document.createElement("td");
          td.textContent = value == null ? "—" : value;
          if (index === 0) td.className = "org-name-cell";
          if (index === 3) {
            const badge = document.createElement("span");
            badge.className = "org-status org-status-" + String(org.status);
            badge.textContent = String(org.status);
            td.replaceChildren(badge);
          }
          tr.appendChild(td);
        });
        const action = document.createElement("td");
        const button = document.createElement("button");
        button.className = "refresh-btn";
        button.textContent = "Suspendre";
        button.disabled = org.status !== "active";
        button.addEventListener("click", async () => {
          if (!window.confirm("Suspendre l'organisation « " + org.name + " » ?")) return;
          try {
            await api("/pilot/organizations/" + encodeURIComponent(org.id) + "/", {
              method: "PATCH",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ status: "suspended" })
            });
            await loadOrganizations();
          } catch (error) { setOrganizationMessage(error.message, true); }
        });
        action.appendChild(button);
        tr.appendChild(action);
        body.appendChild(tr);
      });
      if (!result.items || result.items.length === 0) {
        const tr = document.createElement("tr");
        const td = document.createElement("td");
        td.colSpan = 6;
        td.textContent = "Aucune organisation trouvée.";
        tr.appendChild(td);
        body.appendChild(tr);
      }
      $("org-count").textContent = organizationTotal.toLocaleString("fr-FR") + " organisation(s)";
      $("org-prev").disabled = organizationPage <= 1;
      $("org-next").disabled = organizationPage * organizationPageSize >= organizationTotal;
      setOrganizationMessage("Données chargées depuis la base de données.");
    } catch (error) {
      setOrganizationMessage(error.message, true);
    }
  }

  $("new-org-btn").addEventListener("click", () => {
    $("org-form-error").textContent = "";
    $("org-dialog").showModal();
  });
  $("org-close").addEventListener("click", () => $("org-dialog").close());
  $("org-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const submit = $("org-form").querySelector('button[type="submit"]');
    submit.disabled = true;
    $("org-form-error").textContent = "";
    const payload = {
      name: $("org-name").value.trim(),
      slug: $("org-slug").value.trim(),
      owner_user_id: $("org-owner").value.trim() || null
    };
    try {
      await api("/pilot/organizations/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      $("org-dialog").close();
      $("org-form").reset();
      organizationPage = 1;
      await loadOrganizations();
      setOrganizationMessage("Organisation créée avec succès.");
    } catch (error) {
      $("org-form-error").textContent = error.message;
    } finally { submit.disabled = false; }
  });
  $("org-search-btn").addEventListener("click", () => { organizationPage = 1; loadOrganizations(); });
  $("org-status").addEventListener("change", () => { organizationPage = 1; loadOrganizations(); });
  $("org-search").addEventListener("keydown", (event) => {
    if (event.key === "Enter") { organizationPage = 1; loadOrganizations(); }
  });
  $("org-prev").addEventListener("click", () => { organizationPage = Math.max(1, organizationPage - 1); loadOrganizations(); });
  $("org-next").addEventListener("click", () => { organizationPage += 1; loadOrganizations(); });
  document.querySelectorAll(".nav-item:not(:disabled)").forEach((button) => {
    button.addEventListener("click", () => {
      const section = button.dataset.section;
      $("section-organizations").hidden = section !== "organizations";
      document.querySelector(".metrics-grid").hidden = section === "organizations";
      document.querySelector(".lower-grid").hidden = section === "organizations";
      document.querySelector(".page-heading h1").textContent = section === "organizations" ? "Organisations" : "Vue d'ensemble";
      if (section === "organizations") loadOrganizations();
    });
  });

  async function init() {
    if (!configReady()) {
      showLogin("Le portail est installé. Ajoutez la clé publique Supabase dans pilot/config.js pour activer la connexion.");
      return;
    }
    session = readSession();
    if (!session) return;
    try { await validateAndOpen(); }
    catch (_) { storeSession(null); showLogin("Session invalide ou accès Pilot non autorisé. Connectez-vous à nouveau."); }
  }

  init();
})();
