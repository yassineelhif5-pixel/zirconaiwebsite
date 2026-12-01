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
