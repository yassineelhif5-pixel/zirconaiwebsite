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


  let activeMembersOrganization = null;
  const organizationRoles = {owner:"Propriétaire",admin:"Administrateur",project_manager:"Chef de projet",tech_lead:"Tech Lead",developer:"Développeur",support:"Support",client_admin:"Administrateur client",client_user:"Utilisateur client",observer:"Observateur"};
  function membersMessage(message,error=false){const node=$("members-message");node.textContent=message;node.classList.toggle("error-state",error);}
  async function loadOrganizationMembers(){
    if(!activeMembersOrganization)return;
    membersMessage("Chargement des membres…");
    try{
      const result=await api("/pilot/organizations/"+encodeURIComponent(activeMembersOrganization.id)+"/members/");
      const body=$("member-rows");body.replaceChildren();
      (result.items||[]).forEach(member=>{
        const tr=document.createElement("tr"),identity=document.createElement("td");
        identity.textContent=member.email||member.user_id;tr.appendChild(identity);
        const roleCell=document.createElement("td"),select=document.createElement("select");select.className="member-role-select";
        Object.entries(organizationRoles).forEach(([value,label])=>{const option=document.createElement("option");option.value=value;option.textContent=label;option.selected=member.role===value;select.appendChild(option);});
        select.addEventListener("change",async()=>{try{await api("/pilot/organizations/"+encodeURIComponent(activeMembersOrganization.id)+"/members/"+encodeURIComponent(member.id)+"/",{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({role:select.value})});membersMessage("Rôle mis à jour.");await loadOrganizationMembers();}catch(error){membersMessage(error.message,true);await loadOrganizationMembers();}});
        roleCell.appendChild(select);tr.appendChild(roleCell);
        const date=document.createElement("td");date.textContent=member.created_at?new Date(member.created_at).toLocaleDateString("fr-FR"):"—";tr.appendChild(date);
        const action=document.createElement("td"),remove=document.createElement("button");remove.className="refresh-btn danger-btn";remove.textContent="Retirer";
        remove.addEventListener("click",async()=>{if(!window.confirm("Retirer cet utilisateur de l'organisation ?"))return;try{await api("/pilot/organizations/"+encodeURIComponent(activeMembersOrganization.id)+"/members/"+encodeURIComponent(member.id)+"/",{method:"DELETE"});membersMessage("Membre retiré.");await loadOrganizationMembers();await loadOrganizations();}catch(error){membersMessage(error.message,true);}});
        action.appendChild(remove);tr.appendChild(action);body.appendChild(tr);
      });
      if(!result.items||!result.items.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=4;td.textContent="Aucun membre dans cette organisation.";tr.appendChild(td);body.appendChild(tr);}
      membersMessage((result.total||0)+" membre(s).");
    }catch(error){membersMessage(error.message,true);}
  }
  $("members-close").addEventListener("click",()=>$("members-dialog").close());
  $("member-invite-btn").addEventListener("click",async()=>{const email=$("member-invite-email").value.trim(),role=$("member-invite-role").value;if(!email){membersMessage("Saisissez une adresse e-mail.",true);return;}const button=$("member-invite-btn");button.disabled=true;try{const result=await api("/pilot/organizations/"+encodeURIComponent(activeMembersOrganization.id)+"/invitations/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({email,role})});$("member-invite-email").value="";membersMessage(result.invited?"Invitation envoyée à "+result.email+".":"Compte existant ajouté à l'organisation.");await loadOrganizationMembers();await loadOrganizations();}catch(error){membersMessage(error.message,true);}finally{button.disabled=false;}});
  $("member-add-btn").addEventListener("click",async()=>{const userId=$("member-user-id").value.trim(),role=$("member-role").value;if(!userId){membersMessage("Saisissez l'UUID de l'utilisateur.",true);return;}$("member-add-btn").disabled=true;try{await api("/pilot/organizations/"+encodeURIComponent(activeMembersOrganization.id)+"/members/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({user_id:userId,role})});$("member-user-id").value="";await loadOrganizationMembers();await loadOrganizations();}catch(error){membersMessage(error.message,true);}finally{$("member-add-btn").disabled=false;}});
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
        const membersButton=document.createElement("button");membersButton.className="refresh-btn";membersButton.textContent="Membres";
        membersButton.addEventListener("click",()=>{activeMembersOrganization=org;$("members-title").textContent="Membres · "+org.name;$("member-user-id").value="";$("members-dialog").showModal();loadOrganizationMembers();});
        action.appendChild(membersButton);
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
      if (section === "licensing") document.querySelector(".page-heading h1").textContent = "Licences & abonnements";
      if (section === "time-tracking") document.querySelector(".page-heading h1").textContent = "Temps & budgets";
      if (section === "resources") document.querySelector(".page-heading h1").textContent = "Ressources";
      if (section === "reports") document.querySelector(".page-heading h1").textContent = "Reporting & performance";
      $("section-organizations").hidden = section !== "organizations";
      $("section-crm").hidden = section !== "crm";
      $("section-projects").hidden = section !== "projects";
      $("section-risks").hidden = section !== "risks";
      $("section-tasks").hidden = section !== "tasks";
      $("section-gantt").hidden = section !== "gantt";
      $("section-milestones").hidden = section !== "milestones";
      $("section-operations").hidden = section !== "operations";
      $("section-licensing").hidden = section !== "licensing";
      $("section-time-tracking").hidden = section !== "time-tracking";
      $("section-resources").hidden = section !== "resources";
      $("section-reports").hidden = section !== "reports";
      $("gantt-calendar-panel").hidden = section !== "gantt";
      $("overview-heading").hidden = section !== "overview";
      $("status-banner").hidden = section !== "overview";
      document.querySelector(".metrics-grid").hidden = section !== "overview";
      document.querySelector(".lower-grid").hidden = section !== "overview";
      document.querySelector(".lower-grid").hidden = section !== "overview";
      const sectionTitles = {overview:"Vue d'ensemble",organizations:"Organisations",crm:"CRM commercial",projects:"Portefeuille projets",risks:"Risques & problèmes",tasks:"Gestion des tâches",gantt:"Planning Gantt",milestones:"Jalons projets",operations:"Centre des opérations",licensing:"Licences & abonnements","time-tracking":"Temps & budgets",resources:"Ressources",reports:"Reporting & performance"};
      document.querySelector(".page-heading h1").textContent = sectionTitles[section] || "Vue d'ensemble";
      if (section === "organizations") loadOrganizations();
      if (section === "crm") loadCRMSummary();
      if (section === "projects") loadProjects();
      if (section === "risks") loadProjectRisks();
      if (section === "tasks") loadTasks();
      if (section === "gantt") { loadGantt(); loadCalendarOrganizations(); }
      if (section === "milestones") loadMilestones();
      if (section === "operations") loadOperations();
      if (section === "licensing") loadLicensing();
      if (section === "time-tracking") loadTimeTracking();
      if (section === "resources") loadResourceOrganizations();
      if (section === "reports") loadReports();
    });
  });



  let currentProjectRisks=[];
  function riskMessage(message,error=false){const node=$("risk-message");node.textContent=message;node.classList.toggle("error-state",error);}
  async function loadProjectRisks(){
    const projectId=$("risk-project-id").value.trim();if(!projectId){riskMessage("Renseignez un UUID de projet pour charger le registre.",true);return}
    try{
      const params=new URLSearchParams({project_id:projectId,item_type:$("risk-type-filter").value});
      const data=await api("/pilot/project-risks/?"+params.toString());currentProjectRisks=data.items||[];
      $("risk-total").textContent=String(currentProjectRisks.length);
      $("risk-critical").textContent=String(currentProjectRisks.filter(x=>x.risk_score>=16&&x.status!=="closed").length);
      $("risk-open").textContent=String(currentProjectRisks.filter(x=>["open","in_progress"].includes(x.status)).length);
      const body=$("risk-rows");body.replaceChildren();
      currentProjectRisks.forEach(item=>{
        const tr=document.createElement("tr"),type=document.createElement("td");
        type.textContent=(item.item_type==="risk"?"RISQUE":"PROBLÈME")+" · "+item.title;tr.appendChild(type);
        const score=document.createElement("td");score.textContent=String(item.risk_score)+"/25";score.className=item.risk_score>=16?"risk-score-high":"";tr.appendChild(score);
        [item.probability,item.impact].forEach(value=>{const td=document.createElement("td");td.textContent=String(value)+"/5";tr.appendChild(td)});
        const statusCell=document.createElement("td"),status=document.createElement("select");
        [["open","Ouvert"],["in_progress","En cours"],["mitigated","Mitigé"],["accepted","Accepté"],["closed","Clos"]].forEach(([value,label])=>{const op=document.createElement("option");op.value=value;op.textContent=label;status.appendChild(op)});
        status.value=item.status;status.addEventListener("change",async()=>{try{await api("/pilot/project-risks/"+encodeURIComponent(item.id)+"/",{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({status:status.value})});riskMessage("Statut mis à jour.");await loadProjectRisks()}catch(error){riskMessage(error.message,true);status.value=item.status}});statusCell.appendChild(status);tr.appendChild(statusCell);
        const owner=document.createElement("td");owner.textContent=item.owner_id||"Non affecté";tr.appendChild(owner);
        const due=document.createElement("td");due.textContent=item.due_date?new Date(item.due_date+"T00:00:00").toLocaleDateString("fr-FR"):"—";tr.appendChild(due);
        const actions=document.createElement("td"),del=document.createElement("button");del.className="refresh-btn";del.textContent="Supprimer";del.addEventListener("click",async()=>{if(!window.confirm("Supprimer cet élément du registre ?"))return;try{await api("/pilot/project-risks/"+encodeURIComponent(item.id)+"/",{method:"DELETE"});await loadProjectRisks()}catch(error){riskMessage(error.message,true)}});actions.appendChild(del);tr.appendChild(actions);body.appendChild(tr);
      });
      if(!currentProjectRisks.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=8;td.textContent="Aucun risque ou problème pour ce projet.";tr.appendChild(td);body.appendChild(tr)}
      riskMessage(currentProjectRisks.length+" élément(s) chargé(s). Le score est calculé par probabilité × impact.");
    }catch(error){riskMessage(error.message,true)}
  }
  $("risk-search-btn").addEventListener("click",loadProjectRisks);
  $("risk-type-filter").addEventListener("change",()=>{if($("risk-project-id").value.trim())loadProjectRisks()});
  $("risk-new-btn").addEventListener("click",()=>{$("risk-error").textContent="";$("risk-project-form-id").value=$("risk-project-id").value.trim();$("risk-dialog").showModal()});
  $("risk-form").addEventListener("submit",async event=>{
    event.preventDefault();const button=$("risk-form").querySelector('button[type="submit"]');button.disabled=true;$("risk-error").textContent="";
    try{
      await api("/pilot/project-risks/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({
        organization_id:$("risk-org-id").value.trim(),project_id:$("risk-project-form-id").value.trim(),
        item_type:$("risk-item-type").value,title:$("risk-title").value.trim(),description:$("risk-description").value,
        probability:Number($("risk-probability").value),impact:Number($("risk-impact").value),
        mitigation_plan:$("risk-mitigation").value,owner_id:$("risk-owner").value.trim()||null,due_date:$("risk-due").value||null
      })});
      $("risk-dialog").close();$("risk-project-id").value=$("risk-project-form-id").value.trim();$("risk-form").reset();$("risk-probability").value="3";$("risk-impact").value="3";await loadProjectRisks();
    }catch(error){$("risk-error").textContent=error.message}finally{button.disabled=false}
  });
  function projectMessage(message,error=false){const node=$("project-message");node.textContent=message;node.classList.toggle("error-state",error);}
  async function loadProjects(){
    projectMessage("Chargement du portefeuille projets…");
    try{
      const summary=await api("/pilot/projects/summary/");
      $("project-total").textContent=Number(summary.projects_total||0).toLocaleString("fr-FR");
      $("project-active").textContent=Number((summary.projects_by_status||{}).active||0).toLocaleString("fr-FR");
      $("project-org-count").textContent=Number(summary.organizations_with_projects||0).toLocaleString("fr-FR");
      const params=new URLSearchParams({search:$("project-search").value.trim(),status:$("project-status").value,lifecycle_stage:$("project-stage").value});
      if($("project-org").value.trim())params.set("organization_id",$("project-org").value.trim());
      const result=await api("/pilot/projects/?"+params.toString());
      const body=$("project-rows");body.replaceChildren();
      (result.items||[]).forEach((project)=>{
        const tr=document.createElement("tr");
        const values=[project.code,project.name,project.organization_name,project.lifecycle_stage,project.status,new Date(project.created_at).toLocaleDateString("fr-FR")];
        values.forEach((value)=>{const td=document.createElement("td");td.textContent=value||"—";tr.appendChild(td);});
        body.appendChild(tr);
      });
      if(!result.items||!result.items.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=6;td.textContent="Aucun projet trouvé.";tr.appendChild(td);body.appendChild(tr);}
      projectMessage((result.total||0)+" projet(s) trouvé(s).");
    }catch(error){projectMessage(error.message,true);}
  }
  $("project-search-btn").addEventListener("click",loadProjects);
  $("project-new-btn").addEventListener("click",()=>{$("project-error").textContent="";$("project-dialog").showModal();});
  $("project-form").addEventListener("submit",async(event)=>{
    event.preventDefault();const button=$("project-form").querySelector('button[type="submit"]');button.disabled=true;
    const payload={organization_id:$("project-org-id").value.trim(),code:$("project-code").value.trim(),name:$("project-name").value.trim(),description:$("project-description").value.trim()||null,lifecycle_stage:$("project-lifecycle").value,status:$("project-create-status").value};
    try{await api("/pilot/projects/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});$("project-dialog").close();$("project-form").reset();await loadProjects();projectMessage("Projet créé avec succès.");}
    catch(error){$("project-error").textContent=error.message;}finally{button.disabled=false;}
  });


  const taskStatusLabels = {todo:"À faire",in_progress:"En cours",blocked:"Bloquée",done:"Terminée",cancelled:"Annulée"};
  const taskPriorityLabels = {low:"Basse",medium:"Moyenne",high:"Haute",critical:"Critique"};
  function taskMessage(message,error=false){const node=$("task-message");node.textContent=message;node.classList.toggle("error-state",error);}
  async function loadTasks(){
    taskMessage("Chargement des tâches…");
    try{
      const summary=await api("/pilot/tasks/summary/");
      $("task-total").textContent=Number(summary.tasks_total||0).toLocaleString("fr-FR");
      $("task-todo").textContent=Number((summary.tasks_by_status||{}).todo||0).toLocaleString("fr-FR");
      $("task-progress").textContent=Number((summary.tasks_by_status||{}).in_progress||0).toLocaleString("fr-FR");
      $("task-overdue").textContent=Number(summary.tasks_overdue||0).toLocaleString("fr-FR");
      const params=new URLSearchParams({search:$("task-search").value.trim(),status:$("task-status-filter").value,priority:$("task-priority-filter").value});
      if($("task-project-filter").value.trim())params.set("project_id",$("task-project-filter").value.trim());
      const result=await api("/pilot/tasks/?"+params.toString());
      const body=$("task-rows");body.replaceChildren();
      (result.items||[]).forEach(task=>{
        const tr=document.createElement("tr");
        const title=document.createElement("td");title.textContent=task.title;tr.appendChild(title);
        const project=document.createElement("td");project.textContent=task.project_name||task.project_id;tr.appendChild(project);
        const priority=document.createElement("td");priority.textContent=taskPriorityLabels[task.priority]||task.priority;tr.appendChild(priority);
        const assignee=document.createElement("td");assignee.textContent=task.assignee_email||task.assigned_to||"Non affectée";tr.appendChild(assignee);
        const dates=document.createElement("td");dates.textContent=task.planned_start_at&&task.planned_end_at?new Date(task.planned_start_at+"T00:00:00").toLocaleDateString("fr-FR")+" → "+new Date(task.planned_end_at+"T00:00:00").toLocaleDateString("fr-FR"):"À planifier";tr.appendChild(dates);
        const progressCell=document.createElement("td"),progress=document.createElement("input");progress.type="number";progress.min="0";progress.max="100";progress.step="1";progress.value=Number(task.progress_percent||0);progress.className="task-progress-input";progress.setAttribute("aria-label","Avancement de "+task.title);progress.addEventListener("change",async()=>{try{await api("/pilot/tasks/"+encodeURIComponent(task.id)+"/",{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({progress_percent:Number(progress.value)})});taskMessage("Avancement mis à jour.");}catch(error){progress.value=Number(task.progress_percent||0);taskMessage(error.message,true);}});progressCell.appendChild(progress);progressCell.append(" %");tr.appendChild(progressCell);
        const due=document.createElement("td");due.textContent=task.due_at?new Date(task.due_at).toLocaleString("fr-FR"):"—";tr.appendChild(due);
        const status=document.createElement("td"),select=document.createElement("select");select.className="member-role-select";
        Object.entries(taskStatusLabels).forEach(([value,label])=>{const option=document.createElement("option");option.value=value;option.textContent=label;option.selected=task.status===value;select.appendChild(option);});
        select.addEventListener("change",async()=>{try{await api("/pilot/tasks/"+encodeURIComponent(task.id)+"/",{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({status:select.value})});taskMessage("Statut de la tâche mis à jour.");await loadTasks();}catch(error){taskMessage(error.message,true);}});
        status.appendChild(select);tr.appendChild(status);body.appendChild(tr);
      });
      if(!result.items||!result.items.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=8;td.textContent="Aucune tâche trouvée.";tr.appendChild(td);body.appendChild(tr);}
      taskMessage((result.total||0)+" tâche(s) trouvée(s).");
    }catch(error){taskMessage(error.message,true);}
  }
  $("task-search-btn").addEventListener("click",loadTasks);
  $("task-new-btn").addEventListener("click",()=>{$("task-error").textContent="";$("task-dialog").showModal();});
  $("task-form").addEventListener("submit",async event=>{
    event.preventDefault();const button=$("task-form").querySelector('button[type="submit"]');button.disabled=true;
    const payload={organization_id:$("task-org-id").value.trim(),project_id:$("task-project-id").value.trim(),title:$("task-title").value.trim(),description:$("task-description").value.trim()||null,milestone_id:$("task-milestone-id").value.trim()||null,assigned_to:$("task-assignee").value.trim()||null,due_at:$("task-due").value?new Date($("task-due").value).toISOString():null,planned_start_at:$("task-start").value||null,planned_end_at:$("task-end").value||null,progress_percent:Number($("task-progress").value||0),estimated_hours:$("task-estimate").value?Number($("task-estimate").value):null,priority:$("task-priority").value,status:$("task-status").value};
    try{await api("/pilot/tasks/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});$("task-dialog").close();$("task-form").reset();await loadTasks();taskMessage("Tâche créée.");}
    catch(error){$("task-error").textContent=error.message;}finally{button.disabled=false;}
  });



  const ganttStatusLabels={todo:"À faire",in_progress:"En cours",blocked:"Bloquée",done:"Terminée",cancelled:"Annulée"};
  function ganttMessage(message,error=false){const node=$("gantt-message");node.textContent=message;node.classList.toggle("error-state",error);}
  function ganttDate(value){const d=new Date(value);return new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate()));}
  function ganttFormatDay(value){return value.toLocaleDateString("fr-FR",{day:"2-digit",month:"2-digit"});}
  let criticalTaskIds=new Set();
  function calendarMessage(message,error=false){const node=$("calendar-message");node.textContent=message;node.classList.toggle("error-state",error);}
  async function loadCalendarOrganizations(){
    const data=await api("/pilot/organizations/?page_size=100&status=active"),select=$("calendar-org"),selected=select.value;
    select.replaceChildren();const blank=document.createElement("option");blank.value="";blank.textContent="Choisir une organisation…";select.appendChild(blank);
    (data.items||[]).forEach(org=>{const op=document.createElement("option");op.value=org.id;op.textContent=org.name+" · "+org.slug;select.appendChild(op)});
    if(selected)select.value=selected;
    if(select.value)await loadOrganizationCalendar();
  }
  async function loadOrganizationCalendar(){
    const orgId=$("calendar-org").value;if(!orgId)return;
    try{
      const data=await api("/pilot/organizations/"+encodeURIComponent(orgId)+"/calendar/"),cal=data.calendar;
      $("calendar-name").value=cal.name;$("calendar-timezone").value=cal.timezone;
      document.querySelectorAll(".calendar-workday").forEach(box=>box.checked=(cal.workdays||[]).includes(Number(box.value)));
      const body=$("calendar-holidays");body.replaceChildren();
      (data.holidays||[]).forEach(holiday=>{const tr=document.createElement("tr"),day=document.createElement("td"),name=document.createElement("td"),action=document.createElement("td");day.textContent=new Date(holiday.holiday_date).toLocaleDateString("fr-FR");name.textContent=holiday.name;const del=document.createElement("button");del.className="refresh-btn danger-btn";del.textContent="Supprimer";del.addEventListener("click",async()=>{if(!confirm("Supprimer ce jour férié ?"))return;try{await api("/pilot/calendar-holidays/"+encodeURIComponent(holiday.id)+"/",{method:"DELETE"});await loadOrganizationCalendar()}catch(error){calendarMessage(error.message,true)}});action.appendChild(del);tr.append(day,name,action);body.appendChild(tr)});
      if(!(data.holidays||[]).length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=3;td.textContent="Aucun jour férié défini.";tr.appendChild(td);body.appendChild(tr)}
      calendarMessage("Calendrier chargé · "+(data.holidays||[]).length+" jour(s) férié(s).");
    }catch(error){calendarMessage(error.message,true)}
  }
  $("calendar-org").addEventListener("change",loadOrganizationCalendar);
  $("calendar-save").addEventListener("click",async()=>{
    const orgId=$("calendar-org").value;if(!orgId){calendarMessage("Sélectionnez une organisation.",true);return}
    const workdays=Array.from(document.querySelectorAll(".calendar-workday:checked")).map(box=>Number(box.value));
    try{await api("/pilot/organizations/"+encodeURIComponent(orgId)+"/calendar/",{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify({name:$("calendar-name").value,timezone:$("calendar-timezone").value,workdays})});calendarMessage("Calendrier enregistré. Le calcul du chemin critique utilisera ces paramètres.");}
    catch(error){calendarMessage(error.message,true)}
  });
  $("calendar-holiday-form").addEventListener("submit",async event=>{
    event.preventDefault();const orgId=$("calendar-org").value;if(!orgId){calendarMessage("Sélectionnez une organisation.",true);return}
    try{await api("/pilot/organizations/"+encodeURIComponent(orgId)+"/calendar/holidays/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({holiday_date:$("calendar-holiday-date").value,name:$("calendar-holiday-name").value})});$("calendar-holiday-name").value="";await loadOrganizationCalendar();}
    catch(error){calendarMessage(error.message,true)}
  });
  async function loadGantt(){
    ganttMessage("Chargement des tâches pour le planning…");
    try{
      const params=new URLSearchParams({page:"1",page_size:"100",search:$("gantt-search").value.trim(),status:$("gantt-status-filter").value});
      if($("gantt-project-filter").value.trim())params.set("project_id",$("gantt-project-filter").value.trim());
      const result=await api("/pilot/tasks/?"+params.toString()),tasks=result.items||[],chart=$("gantt-chart");chart.replaceChildren();
      if(!tasks.length){const empty=document.createElement("p");empty.className="muted";empty.textContent="Aucune tâche ne correspond aux filtres.";chart.appendChild(empty);ganttMessage("0 tâche affichée.");return;}
      const dated=tasks.filter(t=>t.planned_start_at&&t.planned_end_at);
      if(!dated.length){const empty=document.createElement("p");empty.className="muted";empty.textContent="Aucune tâche ne possède de période planifiée. Renseignez les dates de début et de fin dans la création des tâches.";chart.appendChild(empty);await loadDependencies();ganttMessage(tasks.length+" tâche(s), aucune période planifiée.");return;}
      const min=Math.min(...dated.map(t=>ganttDate(t.planned_start_at).getTime()));
      let max=Math.max(...dated.map(t=>ganttDate(t.planned_end_at).getTime()));
      if(max<=min)max=min+86400000;
      const span=max-min;
      const scale=document.createElement("div");scale.className="gantt-scale";
      const label=document.createElement("div");label.className="gantt-scale-label";label.textContent="TÂCHE / PROJET";scale.appendChild(label);
      const ticks=document.createElement("div");ticks.className="gantt-ticks";
      for(let i=0;i<6;i++){const tick=document.createElement("span");tick.textContent=ganttFormatDay(new Date(min+span*i/5));ticks.appendChild(tick);}
      scale.appendChild(ticks);chart.appendChild(scale);
      tasks.forEach(task=>{
        const row=document.createElement("div");row.className="gantt-row";if(criticalTaskIds.has(String(task.id)))row.classList.add("critical");
        if(task.planned_start_at&&task.planned_end_at){
          row.draggable=true;row.title="Glissez cette tâche sur le planning pour déplacer sa période.";
          row.addEventListener("dragstart",event=>{event.dataTransfer.setData("text/plain",String(task.id));event.dataTransfer.effectAllowed="move";row.classList.add("dragging")});
          row.addEventListener("dragend",()=>row.classList.remove("dragging"));
        }
        const info=document.createElement("div");info.className="gantt-task-info";
        const title=document.createElement("strong");title.textContent=task.title;info.appendChild(title);
        const project=document.createElement("small");project.textContent=task.project_name||task.project_id;info.appendChild(project);
        const meta=document.createElement("small");meta.textContent=(ganttStatusLabels[task.status]||task.status)+" · "+Number(task.progress_percent||0)+" %"+(criticalTaskIds.has(String(task.id))?" · CHEMIN CRITIQUE":"")+" · "+(task.planned_start_at?ganttFormatDay(ganttDate(task.planned_start_at)):"?")+" → "+(task.planned_end_at?ganttFormatDay(ganttDate(task.planned_end_at)):"?");info.appendChild(meta);
        row.appendChild(info);
        const track=document.createElement("div");track.className="gantt-track";
        track.addEventListener("dragover",event=>{event.preventDefault();event.dataTransfer.dropEffect="move"});
        track.addEventListener("drop",async event=>{
          event.preventDefault();const draggedId=event.dataTransfer.getData("text/plain");const dragged=tasks.find(item=>String(item.id)===draggedId);
          if(!dragged||!dragged.planned_start_at||!dragged.planned_end_at)return;
          const rect=track.getBoundingClientRect(),ratio=Math.max(0,Math.min(1,(event.clientX-rect.left)/rect.width));
          const target=new Date(min+span*ratio);target.setHours(0,0,0,0);
          const oldStart=ganttDate(dragged.planned_start_at),oldEnd=ganttDate(dragged.planned_end_at);
          const duration=Math.max(1,Math.round((oldEnd-oldStart)/86400000)+1),newStart=new Date(target),newEnd=new Date(target);
          newEnd.setDate(newEnd.getDate()+duration-1);
          const iso=d=>d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");
          try{
            await api("/pilot/tasks/"+encodeURIComponent(dragged.id)+"/",{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({planned_start_at:iso(newStart),planned_end_at:iso(newEnd)})});
            criticalTaskIds=new Set();$("gantt-critical-message").textContent="Période déplacée. Recalculez le chemin critique pour actualiser les marges.";await loadGantt();
          }catch(error){ganttMessage(error.message,true)}
        });
        if(task.planned_start_at&&task.planned_end_at){
          const start=ganttDate(task.planned_start_at).getTime(),end=Math.max(ganttDate(task.planned_end_at).getTime(),start+86400000);
          const left=Math.max(0,Math.min(100,(start-min)/span*100)),right=Math.max(left+1,Math.min(100,(end-min)/span*100));
          const bar=document.createElement("div");bar.className="gantt-bar "+(task.status||"todo");bar.style.left=left+"%";bar.style.width=Math.max(1,right-left)+"%";bar.title=task.title+" · "+ganttFormatDay(new Date(start))+" → "+ganttFormatDay(new Date(end));
          const progress=document.createElement("div");progress.className="gantt-progress";progress.style.width=Number(task.progress_percent||0)+"%";bar.appendChild(progress);track.appendChild(bar);
        }else{const missing=document.createElement("span");missing.className="gantt-unplanned";missing.textContent="Dates à planifier";track.appendChild(missing);}
        row.appendChild(track);chart.appendChild(row);
      });
      await loadDependencies();
      ganttMessage(tasks.length+" tâche(s) affichée(s)"+(result.total>tasks.length?" — affichage limité aux 100 premières tâches":"")+".");
    }catch(error){ganttMessage(error.message,true);}
  }
  async function calculateCriticalPath(){
    const projectId=$("gantt-project-filter").value.trim();
    if(!projectId){$("gantt-critical-message").textContent="Saisissez l'UUID du projet dans le filtre Gantt avant de calculer son chemin critique.";return}
    const button=$("gantt-critical-btn");button.disabled=true;$("gantt-critical-message").textContent="Calcul du chemin critique…";
    try{
      const result=await api("/pilot/projects/"+encodeURIComponent(projectId)+"/critical-path/");
      criticalTaskIds=new Set(result.critical_task_ids||[]);
      $("gantt-critical-message").textContent=(result.critical_task_ids||[]).length+" tâche(s) critique(s) · Fin prévisionnelle calculée : "+(result.project_finish||"—")+". Le calcul utilise les durées calendaires et les liens FS/SS/FF/SF.";
      await loadGantt();
    }catch(error){criticalTaskIds=new Set();$("gantt-critical-message").textContent=error.message;$("gantt-critical-message").classList.add("error-state")}
    finally{button.disabled=false}
  }
  $("gantt-critical-btn").addEventListener("click",calculateCriticalPath);
  $("gantt-refresh").addEventListener("click",loadGantt);
  $("gantt-filter-btn").addEventListener("click",loadGantt);
  async function loadDependencies(){
    const projectId=$("gantt-project-filter").value.trim()||$("dependency-project").value.trim();
    const body=$("dependency-rows");body.replaceChildren();if(!projectId){$("dependency-message").textContent="Saisissez un UUID projet pour consulter les dépendances.";return;}
    try{const result=await api("/pilot/task-dependencies/?project_id="+encodeURIComponent(projectId));
      (result.items||[]).forEach(item=>{const tr=document.createElement("tr");
        [item.predecessor_title||item.predecessor_task_id,item.dependency_type,item.successor_title||item.successor_task_id,String(item.lag_days)].forEach(value=>{const td=document.createElement("td");td.textContent=value;tr.appendChild(td);});
        const action=document.createElement("td"),button=document.createElement("button");button.className="refresh-btn danger-btn";button.type="button";button.textContent="Supprimer";button.addEventListener("click",async()=>{try{await api("/pilot/task-dependencies/"+encodeURIComponent(item.id)+"/",{method:"DELETE"});await loadDependencies();}catch(error){$("dependency-message").textContent=error.message;}});action.appendChild(button);tr.appendChild(action);body.appendChild(tr);});
      if(!result.items||!result.items.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=5;td.textContent="Aucune dépendance définie.";tr.appendChild(td);body.appendChild(tr);}
      $("dependency-message").textContent=(result.total||0)+" dépendance(s).";
    }catch(error){$("dependency-message").textContent=error.message;}
  }
  $("dependency-form").addEventListener("submit",async event=>{event.preventDefault();const button=$("dependency-form").querySelector('button[type="submit"]');button.disabled=true;
    const payload={project_id:$("dependency-project").value.trim(),predecessor_task_id:$("dependency-predecessor").value.trim(),successor_task_id:$("dependency-successor").value.trim(),dependency_type:$("dependency-type").value,lag_days:Number($("dependency-lag").value||0)};
    try{await api("/pilot/task-dependencies/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});await loadDependencies();$("dependency-message").textContent="Dépendance créée.";}
    catch(error){$("dependency-message").textContent=error.message;}finally{button.disabled=false;}
  });
  $("dependency-project").addEventListener("change",loadDependencies);

  const milestoneStatusLabels = {planned:"Planifié",in_progress:"En cours",completed:"Terminé",blocked:"Bloqué",cancelled:"Annulé"};
  function milestoneMessage(message,error=false){const node=$("milestone-message");node.textContent=message;node.classList.toggle("error-state",error);}
  async function loadMilestones(){
    milestoneMessage("Chargement des jalons…");
    try{
      const params=new URLSearchParams({search:$("milestone-search").value.trim(),status:$("milestone-status-filter").value});
      if($("milestone-project-filter").value.trim())params.set("project_id",$("milestone-project-filter").value.trim());
      const result=await api("/pilot/milestones/?"+params.toString());
      const body=$("milestone-rows");body.replaceChildren();
      (result.items||[]).forEach(item=>{
        const tr=document.createElement("tr");
        const name=document.createElement("td");name.textContent=item.name;tr.appendChild(name);
        const project=document.createElement("td");project.textContent=item.project_name||item.project_id;tr.appendChild(project);
        const due=document.createElement("td");due.textContent=item.due_date?new Date(item.due_date+"T00:00:00").toLocaleDateString("fr-FR"):"—";tr.appendChild(due);
        const progress=document.createElement("td");const total=Number(item.tasks_total||0),done=Number(item.tasks_completed||0);progress.textContent=total?done+" / "+total+" tâches ("+Math.round(done/total*100)+" %)":"Aucune tâche liée";tr.appendChild(progress);
        const status=document.createElement("td"),select=document.createElement("select");select.className="member-role-select";
        Object.entries(milestoneStatusLabels).forEach(([value,label])=>{const option=document.createElement("option");option.value=value;option.textContent=label;option.selected=item.status===value;select.appendChild(option);});
        select.addEventListener("change",async()=>{try{await api("/pilot/milestones/"+encodeURIComponent(item.id)+"/",{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({status:select.value})});milestoneMessage("Statut du jalon mis à jour.");await loadMilestones();}catch(error){milestoneMessage(error.message,true);}});
        status.appendChild(select);tr.appendChild(status);body.appendChild(tr);
      });
      if(!result.items||!result.items.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=5;td.textContent="Aucun jalon trouvé.";tr.appendChild(td);body.appendChild(tr);}
      milestoneMessage((result.total||0)+" jalon(s) trouvé(s).");
    }catch(error){milestoneMessage(error.message,true);}
  }
  $("milestone-search-btn").addEventListener("click",loadMilestones);
  $("milestone-new-btn").addEventListener("click",()=>{$("milestone-error").textContent="";$("milestone-dialog").showModal();});
  $("milestone-form").addEventListener("submit",async event=>{
    event.preventDefault();const button=$("milestone-form").querySelector('button[type="submit"]');button.disabled=true;
    const payload={organization_id:$("milestone-org-id").value.trim(),project_id:$("milestone-project-id").value.trim(),name:$("milestone-name").value.trim(),description:$("milestone-description").value.trim()||null,due_date:$("milestone-due").value||null,status:$("milestone-status").value};
    try{await api("/pilot/milestones/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});$("milestone-dialog").close();$("milestone-form").reset();await loadMilestones();milestoneMessage("Jalon créé.");}
    catch(error){$("milestone-error").textContent=error.message;}finally{button.disabled=false;}
  });

  function crmMessage(id, message, error = false) {
    const node = $(id);
    node.textContent = message;
    node.classList.toggle("error-state", error);
  }

  async function loadCRMSummary() {
    try {
      const data = await api("/pilot/crm/summary/");
      $("crm-total-contacts").textContent = Number(data.contacts_total || 0).toLocaleString("fr-FR");
      $("crm-total-opportunities").textContent = Number(data.opportunities_total || 0).toLocaleString("fr-FR");
      $("crm-pipeline-amount").textContent = Number(data.pipeline_amount || 0).toLocaleString("fr-FR", {style:"currency",currency:"EUR",maximumFractionDigits:0});
      await loadCRMContacts();
    } catch (error) {
      crmMessage("crm-contact-message", error.message, true);
    }
  }

  async function loadCRMContacts() {
    crmMessage("crm-contact-message", "Chargement des contacts…");
    const params = new URLSearchParams({search:$("crm-contact-search").value.trim(),status:$("crm-contact-status").value});
    if ($("crm-contact-org").value.trim()) params.set("organization_id", $("crm-contact-org").value.trim());
    try {
      const result = await api("/pilot/crm/contacts/?" + params.toString());
      const body = $("crm-contact-rows"); body.replaceChildren();
      (result.items || []).forEach((item) => {
        const tr = document.createElement("tr");
        const cells = [
          [((item.first_name || "") + " " + (item.last_name || "")).trim() || "—"],
          [item.company_name || "—"], [item.email || "—"], [item.organization_id || "—"], [item.lifecycle_status || "—"]
        ];
        cells.forEach(([value]) => { const td=document.createElement("td"); td.textContent=value; tr.appendChild(td); });
        body.appendChild(tr);
      });
      if (!result.items || !result.items.length) {
        const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=5;td.textContent="Aucun contact trouvé.";tr.appendChild(td);body.appendChild(tr);
      }
      crmMessage("crm-contact-message", (result.total || 0) + " contact(s) trouvé(s).");
    } catch(error) { crmMessage("crm-contact-message",error.message,true); }
  }

  async function loadCRMOpportunities() {
    crmMessage("crm-opportunity-message","Chargement des opportunités…");
    const params=new URLSearchParams({search:$("crm-opportunity-search").value.trim(),stage:$("crm-opportunity-stage").value});
    if($("crm-opportunity-org").value.trim()) params.set("organization_id",$("crm-opportunity-org").value.trim());
    try {
      const result=await api("/pilot/crm/opportunities/?"+params.toString());
      const body=$("crm-opportunity-rows");body.replaceChildren();
      (result.items||[]).forEach((item)=>{
        const tr=document.createElement("tr");
        const values=[item.name,item.contact_name||"—",item.stage,(item.amount===null||item.amount===undefined)?"—":Number(item.amount).toLocaleString("fr-FR",{style:"currency",currency:item.currency||"EUR"}),item.expected_close_date||"—"];
        values.forEach((value)=>{const td=document.createElement("td");td.textContent=value;tr.appendChild(td);});
        body.appendChild(tr);
      });
      if(!result.items||!result.items.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=5;td.textContent="Aucune opportunité trouvée.";tr.appendChild(td);body.appendChild(tr);}
      crmMessage("crm-opportunity-message",(result.total||0)+" opportunité(s) trouvée(s).");
    }catch(error){crmMessage("crm-opportunity-message",error.message,true);}
  }

  $("crm-contacts-tab").addEventListener("click",()=>{
    $("crm-contacts-panel").hidden=false;$("crm-opportunities-panel").hidden=true;
    $("crm-contacts-tab").classList.add("active");$("crm-opportunities-tab").classList.remove("active");loadCRMContacts();
  });
  $("crm-opportunities-tab").addEventListener("click",()=>{
    $("crm-contacts-panel").hidden=true;$("crm-opportunities-panel").hidden=false;
    $("crm-opportunities-tab").classList.add("active");$("crm-contacts-tab").classList.remove("active");loadCRMOpportunities();
  });
  $("crm-contact-search-btn").addEventListener("click",loadCRMContacts);
  $("crm-opportunity-search-btn").addEventListener("click",loadCRMOpportunities);
  $("crm-new-contact").addEventListener("click",()=>{$("crm-contact-error").textContent="";$("crm-contact-dialog").showModal();});
  $("crm-new-opportunity").addEventListener("click",()=>{$("crm-opportunity-error").textContent="";$("crm-opportunity-dialog").showModal();});
  document.querySelectorAll("[data-close]").forEach((button)=>button.addEventListener("click",()=>$(button.dataset.close).close()));

  $("crm-contact-form").addEventListener("submit",async(event)=>{
    event.preventDefault();const button=$("crm-contact-form").querySelector('button[type="submit"]');button.disabled=true;
    const payload={organization_id:$("crm-c-org").value.trim(),first_name:$("crm-c-first").value.trim(),last_name:$("crm-c-last").value.trim(),company_name:$("crm-c-company").value.trim(),email:$("crm-c-email").value.trim(),phone:$("crm-c-phone").value.trim(),lifecycle_status:$("crm-c-status").value,source:$("crm-c-source").value.trim()};
    Object.keys(payload).forEach((key)=>{if(payload[key]==="")delete payload[key];});
    try{await api("/pilot/crm/contacts/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});$("crm-contact-dialog").close();$("crm-contact-form").reset();await loadCRMSummary();crmMessage("crm-contact-message","Contact créé.");}
    catch(error){$("crm-contact-error").textContent=error.message;}finally{button.disabled=false;}
  });
  $("crm-opportunity-form").addEventListener("submit",async(event)=>{
    event.preventDefault();const button=$("crm-opportunity-form").querySelector('button[type="submit"]');button.disabled=true;
    const payload={organization_id:$("crm-o-org").value.trim(),name:$("crm-o-name").value.trim(),contact_id:$("crm-o-contact").value.trim()||null,stage:$("crm-o-stage").value,amount:$("crm-o-amount").value||null,expected_close_date:$("crm-o-date").value||null};
    try{await api("/pilot/crm/opportunities/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});$("crm-opportunity-dialog").close();$("crm-opportunity-form").reset();await loadCRMSummary();$("crm-opportunities-tab").click();crmMessage("crm-opportunity-message","Opportunité créée.");}
    catch(error){$("crm-opportunity-error").textContent=error.message;}finally{button.disabled=false;}
  });


  const requestStatuses = ["new","assigned","in_progress","waiting","resolved","closed"];
  const incidentStatuses = ["open","investigating","mitigating","resolved","closed"];
  const statusLabels = {new:"Nouveau",assigned:"Affecté",in_progress:"En cours",waiting:"En attente",resolved:"Résolu",closed:"Clos",open:"Ouvert",investigating:"Investigation",mitigating:"Mitigation"};
  function opsMessage(id,message,error=false){const node=$(id);node.textContent=message;node.classList.toggle("error-state",error);}
  function addCell(row,value,cls=""){const td=document.createElement("td");td.textContent=value==null?"—":String(value);if(cls)td.className=cls;row.appendChild(td);return td;}
  function addStatusSelect(row,values,current,onChange){const td=document.createElement("td"),select=document.createElement("select");select.className="ops-status-select";values.forEach(value=>{const option=document.createElement("option");option.value=value;option.textContent=statusLabels[value]||value;option.selected=value===current;select.appendChild(option);});select.addEventListener("change",()=>onChange(select.value,select));td.appendChild(select);row.appendChild(td);}
  async function loadOperationsSummary(){
    const data=await api("/pilot/operations/summary/");
    for(const [key,id] of Object.entries({open_requests:"ops-open-requests",new_requests:"ops-new-requests",open_incidents:"ops-open-incidents",critical_incidents:"ops-critical-incidents",monitored_resources:"ops-monitored-resources",maintenance_due:"ops-maintenance-due"}))$(id).textContent=Number(data[key]||0).toLocaleString("fr-FR");
  }
  async function loadServiceRequests(){
    opsMessage("ops-request-message","Chargement des demandes…");
    const q=new URLSearchParams({search:$("ops-request-search").value.trim(),status:$("ops-request-status").value,priority:$("ops-request-priority").value});
    try{
      const data=await api("/pilot/service-requests/?"+q.toString()),body=$("ops-request-rows");body.replaceChildren();
      (data.items||[]).forEach(item=>{
        const row=document.createElement("tr");addCell(row,item.reference,"org-slug");addCell(row,item.organization_name);addCell(row,item.title,"org-name-cell");addCell(row,item.request_type);addCell(row,item.priority);
        addStatusSelect(row,requestStatuses,item.status,async value=>{try{await api("/pilot/service-requests/"+item.id+"/",{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({status:value})});opsMessage("ops-request-message","Statut de la demande mis à jour.");await loadOperationsSummary();}catch(error){opsMessage("ops-request-message",error.message,true);await loadServiceRequests();}});
        addCell(row,item.created_at?new Date(item.created_at).toLocaleDateString("fr-FR"):"—");body.appendChild(row);
      });
      if(!data.items||!data.items.length){const row=document.createElement("tr");addCell(row,"Aucune demande trouvée.","empty-cell");row.firstChild.colSpan=7;body.appendChild(row);}
      opsMessage("ops-request-message",(data.total||0)+" demande(s) trouvée(s).");
    }catch(error){opsMessage("ops-request-message",error.message,true);}
  }
  async function loadIncidents(){
    opsMessage("ops-incident-message","Chargement des incidents…");
    const q=new URLSearchParams({search:$("ops-incident-search").value.trim(),status:$("ops-incident-status").value,severity:$("ops-incident-severity").value});
    try{
      const data=await api("/pilot/incidents/?"+q.toString()),body=$("ops-incident-rows");body.replaceChildren();
      (data.items||[]).forEach(item=>{
        const row=document.createElement("tr");addCell(row,item.title,"org-name-cell");addCell(row,item.organization_name);addCell(row,item.severity);
        addStatusSelect(row,incidentStatuses,item.status,async value=>{try{await api("/pilot/incidents/"+item.id+"/",{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({status:value})});opsMessage("ops-incident-message","Incident mis à jour.");await loadOperationsSummary();}catch(error){opsMessage("ops-incident-message",error.message,true);await loadIncidents();}});
        addCell(row,item.detected_at?new Date(item.detected_at).toLocaleString("fr-FR"):"—");body.appendChild(row);
      });
      if(!data.items||!data.items.length){const row=document.createElement("tr");addCell(row,"Aucun incident trouvé.","empty-cell");row.firstChild.colSpan=5;body.appendChild(row);}
      opsMessage("ops-incident-message",(data.total||0)+" incident(s) trouvé(s).");
    }catch(error){opsMessage("ops-incident-message",error.message,true);}
  }
  async function loadMaintenancePlans(){
    opsMessage("ops-maintenance-message","Chargement des plans de maintenance…");
    try{
      const q=new URLSearchParams({status:$("ops-maintenance-status").value});
      const data=await api("/pilot/maintenance-plans/?"+q.toString()),body=$("ops-maintenance-rows");body.replaceChildren();
      (data.items||[]).forEach(item=>{const row=document.createElement("tr");addCell(row,item.title,"org-name-cell");addCell(row,item.organization_name);addCell(row,item.maintenance_type);addCell(row,item.cadence);addCell(row,item.next_due_at?new Date(item.next_due_at).toLocaleDateString("fr-FR"):"Non planifiée");addCell(row,item.status);body.appendChild(row);});
      if(!data.items||!data.items.length){const row=document.createElement("tr");addCell(row,"Aucun plan de maintenance.","empty-cell");row.firstChild.colSpan=6;body.appendChild(row);}
      opsMessage("ops-maintenance-message",(data.total||0)+" plan(s) de maintenance.");
    }catch(error){opsMessage("ops-maintenance-message",error.message,true);}
  }
  function licenseMessage(message,error=false){const node=$("license-message");node.textContent=message;node.classList.toggle("error-state",error);}
  function licenseDate(value){return value?new Date(value).toLocaleDateString("fr-FR"):"—";}
  async function loadLicensing(){
    licenseMessage("Chargement des offres et abonnements…");
    try{
      const [plans,subs,orgs]=await Promise.all([
        api("/pilot/licensing/plans/"),
        api("/pilot/licensing/subscriptions/?search="+encodeURIComponent($("license-search").value.trim())+"&status="+encodeURIComponent($("license-status-filter").value)),
        api("/pilot/organizations/?page_size=100&status=active")
      ]);
      const planHost=$("license-plans");planHost.replaceChildren();
      (plans.items||[]).forEach(plan=>{
        const card=document.createElement("article");card.className="license-plan-card";
        const title=document.createElement("h3");title.textContent=plan.name;card.appendChild(title);
        const description=document.createElement("p");description.textContent=plan.description||"Offre ZirconAI";card.appendChild(description);
        const details=document.createElement("small"),limits=plan.limits||{};
        details.textContent=plan.code==="demo"?"Essai "+Number(limits.trial_days||3)+" jours · "+Number(limits.max_schedulers||3)+" planificateurs maximum":"Tarification et quotas à paramétrer";
        card.appendChild(details);planHost.appendChild(card);
      });
      const orgSelect=$("license-org"),selectedOrg=orgSelect.value;orgSelect.replaceChildren();
      const placeholder=document.createElement("option");placeholder.value="";placeholder.textContent="Choisir une organisation…";orgSelect.appendChild(placeholder);
      (orgs.items||[]).forEach(org=>{const op=document.createElement("option");op.value=org.id;op.textContent=org.name+" · "+org.slug;orgSelect.appendChild(op)});
      if(selectedOrg)orgSelect.value=selectedOrg;
      const planSelect=$("license-plan"),selectedPlan=planSelect.value;planSelect.replaceChildren();
      const planPlaceholder=document.createElement("option");planPlaceholder.value="";planPlaceholder.textContent="Choisir une offre…";planSelect.appendChild(planPlaceholder);
      (plans.items||[]).forEach(plan=>{const op=document.createElement("option");op.value=plan.code;op.textContent=plan.name;planSelect.appendChild(op)});
      if(selectedPlan)planSelect.value=selectedPlan;
      const body=$("license-rows");body.replaceChildren();
      (subs.items||[]).forEach(sub=>{
        const tr=document.createElement("tr");
        [sub.organization_name+" · "+sub.organization_slug,sub.plan_name,sub.status,licenseDate(sub.trial_ends_at),licenseDate(sub.current_period_end),sub.billing_provider].forEach(value=>{const td=document.createElement("td");td.textContent=value||"—";tr.appendChild(td)});
        const action=document.createElement("td"),select=document.createElement("select");select.className="member-role-select";
        ["trialing","active","past_due","canceled","expired"].forEach(value=>{const op=document.createElement("option");op.value=value;op.textContent=value;op.selected=sub.status===value;select.appendChild(op)});
        const save=document.createElement("button");save.className="refresh-btn";save.textContent="Enregistrer";save.addEventListener("click",async()=>{save.disabled=true;try{await api("/pilot/licensing/subscriptions/"+encodeURIComponent(sub.id)+"/",{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({status:select.value})});licenseMessage("Abonnement mis à jour.");await loadLicensing()}catch(error){licenseMessage(error.message,true)}finally{save.disabled=false}});
        action.append(select,save);tr.appendChild(action);body.appendChild(tr);
      });
      if(!(subs.items||[]).length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=7;td.textContent="Aucun abonnement correspondant.";tr.appendChild(td);body.appendChild(tr)}
      licenseMessage((plans.items||[]).length+" offres disponibles · "+(subs.items||[]).length+" abonnements affichés. Les attributions sont manuelles, sans prélèvement automatique.");
    }catch(error){licenseMessage(error.message,true)}
  }
  $("license-assign-btn").addEventListener("click",async()=>{
    const organizationId=$("license-org").value,planCode=$("license-plan").value;
    if(!organizationId||!planCode){licenseMessage("Sélectionnez une organisation et une offre.",true);return}
    const button=$("license-assign-btn");button.disabled=true;
    try{const result=await api("/pilot/licensing/subscriptions/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({organization_id:organizationId,plan_code:planCode})});licenseMessage(result.status==="trialing"?"Essai Demo activé pour 3 jours.":"Offre attribuée.");await loadLicensing()}
    catch(error){licenseMessage(error.message,true)}finally{button.disabled=false}
  });
  $("license-refresh").addEventListener("click",loadLicensing);
  $("license-search-btn").addEventListener("click",loadLicensing);
  $("license-status-filter").addEventListener("change",loadLicensing);

  let timeProjects=[];
  function timeMessage(message,error=false){const node=$("time-message");node.textContent=message;node.classList.toggle("error-state",error);}
  function money(value){return value==null?"—":Number(value).toLocaleString("fr-FR",{style:"currency",currency:"EUR"});}
  async function loadTimeTracking(){
    timeMessage("Chargement des projets…");
    try{
      const data=await api("/pilot/projects/?page_size=100");
      timeProjects=data.items||[];
      const select=$("time-project"),previous=select.value;select.replaceChildren();
      const empty=document.createElement("option");empty.value="";empty.textContent="Sélectionner un projet…";select.appendChild(empty);
      timeProjects.forEach(project=>{const op=document.createElement("option");op.value=project.id;op.textContent=project.code+" · "+project.name+" ("+project.organization_name+")";select.appendChild(op)});
      if(previous)select.value=previous;
      if(select.value)await loadSelectedProjectTime();else timeMessage(timeProjects.length+" projet(s) disponibles. Sélectionnez un projet.");
    }catch(error){timeMessage(error.message,true)}
  }
  async function loadSelectedProjectTime(){
    const projectId=$("time-project").value;if(!projectId){timeMessage("Sélectionnez un projet.");return}
    timeMessage("Chargement des temps et du budget…");
    try{
      const [entries,financials]=await Promise.all([
        api("/pilot/projects/"+encodeURIComponent(projectId)+"/time-entries/"),
        api("/pilot/projects/"+encodeURIComponent(projectId)+"/financials/")
      ]);
      const rows=$("time-entry-rows");rows.replaceChildren();
      (entries.items||[]).forEach(entry=>{
        const tr=document.createElement("tr");
        [new Date(entry.entry_date).toLocaleDateString("fr-FR"),entry.email||entry.user_id,entry.task_id||"Projet",Number(entry.hours).toFixed(2),entry.billable?"Oui":"Non",entry.hourly_rate==null?"—":money(entry.hourly_rate),entry.cost_amount==null?"Non chiffré":money(entry.cost_amount)].forEach(value=>{const td=document.createElement("td");td.textContent=value;tr.appendChild(td)});
        const action=document.createElement("td"),remove=document.createElement("button");remove.className="refresh-btn danger-btn";remove.textContent="Supprimer";remove.addEventListener("click",async()=>{if(!confirm("Supprimer cette saisie de temps ?"))return;try{await api("/pilot/time-entries/"+encodeURIComponent(entry.id)+"/",{method:"DELETE"});await loadSelectedProjectTime()}catch(error){timeMessage(error.message,true)}});action.appendChild(remove);tr.appendChild(action);rows.appendChild(tr);
      });
      if(!(entries.items||[]).length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=8;td.textContent="Aucune saisie de temps pour ce projet.";tr.appendChild(td);rows.appendChild(tr)}
      const actual=financials.actuals||{},budget=financials.budget||{};
      $("time-total-hours").textContent=Number(actual.tracked_hours||0).toLocaleString("fr-FR")+" h";
      $("time-billable-hours").textContent=Number(actual.billable_hours||0).toLocaleString("fr-FR")+" h";
      $("time-cost").textContent=actual.cost_complete?money(actual.cost_amount):"Incomplet";
      $("time-budget-remaining").textContent=financials.budget_remaining==null?"—":money(financials.budget_remaining);
      $("time-budget-percent").textContent=financials.budget_consumption_percent==null?(budget.planned_amount==null?"Budget non défini":Number(actual.unpriced_hours||0)+" h sans taux"):financials.budget_consumption_percent+" % consommé";
      $("project-budget-amount").value=budget.planned_amount??"";
      $("project-budget-notes").value=budget.notes||"";
      timeMessage((entries.items||[]).length+" saisie(s) · "+Number(actual.unpriced_hours||0)+" h sans taux horaire.");
    }catch(error){timeMessage(error.message,true)}
  }
  $("time-project").addEventListener("change",loadSelectedProjectTime);
  $("time-refresh").addEventListener("click",loadSelectedProjectTime);
  $("time-entry-date").value=new Date().toISOString().slice(0,10);
  $("time-entry-form").addEventListener("submit",async event=>{
    event.preventDefault();const project=timeProjects.find(p=>p.id===$("time-project").value);if(!project){timeMessage("Sélectionnez un projet.",true);return}
    const button=$("time-entry-form").querySelector("button");button.disabled=true;
    try{await api("/pilot/projects/"+encodeURIComponent(project.id)+"/time-entries/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({organization_id:project.organization_id,user_id:$("time-user-id").value.trim(),task_id:$("time-task-id").value.trim()||null,entry_date:$("time-entry-date").value,hours:$("time-hours").value,description:$("time-description").value,billable:$("time-billable").checked,hourly_rate:$("time-hourly-rate").value||null})});$("time-hours").value="";$("time-description").value="";timeMessage("Temps enregistré.");await loadSelectedProjectTime()}
    catch(error){timeMessage(error.message,true)}finally{button.disabled=false}
  });
  $("project-budget-form").addEventListener("submit",async event=>{
    event.preventDefault();const projectId=$("time-project").value;if(!projectId){$("budget-message").textContent="Sélectionnez un projet.";return}
    const button=$("project-budget-form").querySelector("button");button.disabled=true;
    try{await api("/pilot/projects/"+encodeURIComponent(projectId)+"/financials/",{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify({planned_amount:$("project-budget-amount").value,notes:$("project-budget-notes").value})});$("budget-message").textContent="Budget enregistré.";await loadSelectedProjectTime()}
    catch(error){$("budget-message").textContent=error.message;$("budget-message").classList.add("error-state")}finally{button.disabled=false}
  });

  function resourceMessage(message,error=false){const node=$("resource-message");node.textContent=message;node.classList.toggle("error-state",error);}
  async function loadResourceOrganizations(){
    try{
      const data=await api("/pilot/organizations/?page_size=100&status=active"),select=$("resource-org"),previous=select.value;
      select.replaceChildren();const blank=document.createElement("option");blank.value="";blank.textContent="Choisir une organisation…";select.appendChild(blank);
      (data.items||[]).forEach(org=>{const op=document.createElement("option");op.value=org.id;op.textContent=org.name+" · "+org.slug;select.appendChild(op)});
      if(previous)select.value=previous;
      if(!select.value&&select.options.length>1)select.selectedIndex=1;
      if(select.value)await loadResourceCapacities();
    }catch(error){resourceMessage(error.message,true)}
  }
  async function loadResourceCapacities(){
    const orgId=$("resource-org").value;if(!orgId)return;
    try{
      const data=await api("/pilot/organizations/"+encodeURIComponent(orgId)+"/resources/"),body=$("resource-capacity-rows");body.replaceChildren();
      (data.items||[]).forEach(member=>{
        const tr=document.createElement("tr"),identity=document.createElement("td");identity.textContent=member.email||member.user_id;tr.appendChild(identity);
        const hoursCell=document.createElement("td"),hours=document.createElement("input");hours.type="number";hours.min="0.01";hours.max="24";hours.step="0.25";hours.value=member.daily_capacity_hours;hoursCell.appendChild(hours);tr.appendChild(hoursCell);
        const fromCell=document.createElement("td"),from=document.createElement("input");from.type="date";from.value=member.effective_from||"";fromCell.appendChild(from);tr.appendChild(fromCell);
        const toCell=document.createElement("td"),to=document.createElement("input");to.type="date";to.value=member.effective_to||"";toCell.appendChild(to);tr.appendChild(toCell);
        const notesCell=document.createElement("td"),notes=document.createElement("input");notes.maxLength=500;notes.value=member.notes||"";notes.placeholder="Notes";notesCell.appendChild(notes);tr.appendChild(notesCell);
        const action=document.createElement("td"),save=document.createElement("button");save.className="refresh-btn";save.textContent="Enregistrer";save.addEventListener("click",async()=>{save.disabled=true;try{await api("/pilot/organizations/"+encodeURIComponent(orgId)+"/resources/"+encodeURIComponent(member.user_id)+"/capacity/",{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify({daily_capacity_hours:hours.value,effective_from:from.value||null,effective_to:to.value||null,notes:notes.value})});resourceMessage("Capacité mise à jour pour "+(member.email||member.user_id));await loadResourceCapacities()}catch(error){resourceMessage(error.message,true)}finally{save.disabled=false}});action.appendChild(save);tr.appendChild(action);body.appendChild(tr);
      });
      if(!(data.items||[]).length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=6;td.textContent="Aucun membre dans cette organisation.";tr.appendChild(td);body.appendChild(tr)}
      resourceMessage((data.items||[]).length+" membre(s) disponibles. La capacité par défaut est de 8 h/jour.");
    }catch(error){resourceMessage(error.message,true)}
  }
  async function loadResourceWorkload(){
    const orgId=$("resource-org").value;if(!orgId){resourceMessage("Sélectionnez une organisation.",true);return}
    const start=$("resource-start").value,end=$("resource-end").value;if(!start||!end){resourceMessage("Renseignez les dates de début et de fin.",true);return}
    try{
      const data=await api("/pilot/organizations/"+encodeURIComponent(orgId)+"/resource-load/?start_date="+encodeURIComponent(start)+"&end_date="+encodeURIComponent(end));
      const body=$("resource-load-rows");body.replaceChildren();let totalOver=0;
      (data.resources||[]).forEach(resource=>resource.days.forEach(day=>{
        const tr=document.createElement("tr");
        [resource.email,new Date(day.date).toLocaleDateString("fr-FR"),Number(day.planned_hours).toFixed(2)+" h",Number(day.capacity_hours).toFixed(2)+" h",day.overloaded?"Surcharge":"OK"].forEach(value=>{const td=document.createElement("td");td.textContent=value;tr.appendChild(td)});
        if(day.overloaded){tr.className="resource-overloaded";totalOver++}body.appendChild(tr);
      }));
      if(!body.children.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=5;td.textContent="Aucune charge planifiée sur cette période.";tr.appendChild(td);body.appendChild(tr)}
      const unplanned=$("resource-unplanned");unplanned.textContent=(data.unplanned_tasks||[]).length+" tâche(s) affectée(s) sans estimation ou dates planifiées."+(totalOver?" "+totalOver+" jour(s) en surcharge.":" Aucune surcharge détectée.");
      unplanned.classList.toggle("error-state",totalOver>0);
      resourceMessage((data.resources||[]).length+" ressource(s) analysée(s).");
    }catch(error){resourceMessage(error.message,true)}
  }
  $("resource-org").addEventListener("change",loadResourceCapacities);
  $("resource-load-btn").addEventListener("click",loadResourceWorkload);
  $("resource-refresh").addEventListener("click",loadResourceCapacities);
  const today=new Date(),endDefault=new Date(today);endDefault.setDate(today.getDate()+30);
  $("resource-start").value=today.toISOString().slice(0,10);$("resource-end").value=endDefault.toISOString().slice(0,10);

  let organizationReportRows=[],projectReportRows=[];
  function reportMessage(message,error=false){const node=$("report-message");node.textContent=message;node.classList.toggle("error-state",error);}
  function reportNumber(value){return Number(value||0).toLocaleString("fr-FR",{maximumFractionDigits:2})}
  function reportMoney(value){return Number(value||0).toLocaleString("fr-FR",{style:"currency",currency:"EUR",maximumFractionDigits:2})}
  function downloadCsv(filename,rows){
    if(!rows.length){reportMessage("Aucune donnée à exporter.",true);return}
    const headers=Object.keys(rows[0]),quote=value=>'"'+String(value??"").replace(/"/g,'""')+'"';
    const csv=[headers.map(quote).join(";"),...rows.map(row=>headers.map(key=>quote(row[key])).join(";"))].join("\r\n");
    const blob=new Blob(["\ufeff"+csv],{type:"text/csv;charset=utf-8"}),url=URL.createObjectURL(blob),a=document.createElement("a");
    a.href=url;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),60000);
  }
  async function loadReports(){
    reportMessage("Chargement des indicateurs…");
    try{
      const [overview,organizations]=await Promise.all([
        api("/pilot/reports/overview/"),
        api("/pilot/reports/organizations/?search="+encodeURIComponent($("report-org-search").value.trim()))
      ]);
      const m=overview.metrics||{};
      [["report-orgs","active_organizations"],["report-projects","projects"],["report-tasks","tasks"],["report-overdue","overdue_tasks"],["report-requests","open_service_requests"],["report-deliverables","deliverables_in_review"],["report-hours","tracked_hours"],["report-cost","tracked_cost"],["report-unpriced","unpriced_time_entries"]].forEach(([id,key])=>$(id).textContent=key==="tracked_cost"?reportMoney(m[key]):reportNumber(m[key]));
      organizationReportRows=organizations.items||[];
      const orgBody=$("report-org-rows");orgBody.replaceChildren();
      organizationReportRows.forEach(row=>{
        const tr=document.createElement("tr");
        [row.organization_name+" · "+row.slug,row.projects,row.tasks,row.completed_tasks,row.overdue_tasks,reportNumber(row.tracked_hours),reportMoney(row.tracked_cost),reportMoney(row.planned_budget),row.deliverables_in_review,row.open_requests].forEach(value=>{const td=document.createElement("td");td.textContent=value??"—";tr.appendChild(td)});
        orgBody.appendChild(tr);
      });
      if(!organizationReportRows.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=10;td.textContent="Aucune organisation trouvée.";tr.appendChild(td);orgBody.appendChild(tr)}
      const orgSelect=$("report-project-org"),previous=orgSelect.value;orgSelect.replaceChildren();const all=document.createElement("option");all.value="";all.textContent="Toutes les organisations";orgSelect.appendChild(all);
      organizationReportRows.forEach(org=>{const op=document.createElement("option");op.value=org.organization_id;op.textContent=org.organization_name;orgSelect.appendChild(op)});
      if(previous)orgSelect.value=previous;
      await loadProjectReports();
      reportMessage("Indicateurs consolidés actualisés. Les coûts sont les montants renseignés sur les temps saisis, pas des factures émises.");
    }catch(error){reportMessage(error.message,true)}
  }
  async function loadProjectReports(){
    const params=new URLSearchParams({search:$("report-project-search").value.trim()});
    if($("report-project-org").value)params.set("organization_id",$("report-project-org").value);
    try{
      const data=await api("/pilot/reports/projects/?"+params.toString());projectReportRows=data.items||[];
      const body=$("report-project-rows");body.replaceChildren();
      projectReportRows.forEach(row=>{
        const tr=document.createElement("tr");
        [row.organization_name,row.code+" · "+row.project_name,row.status,row.tasks,row.completed_tasks,row.overdue_tasks,reportNumber(row.estimated_hours),reportNumber(row.tracked_hours),row.unpriced_entries? "Partiel":reportMoney(row.tracked_cost),row.planned_budget==null?"—":reportMoney(row.planned_budget),row.deliverables_in_review].forEach(value=>{const td=document.createElement("td");td.textContent=value??"—";tr.appendChild(td)});
        body.appendChild(tr);
      });
      if(!projectReportRows.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=11;td.textContent="Aucun projet trouvé.";tr.appendChild(td);body.appendChild(tr)}
    }catch(error){reportMessage(error.message,true)}
  }
  $("reports-refresh").addEventListener("click",loadReports);
  $("report-org-filter").addEventListener("click",loadReports);
  $("report-project-filter").addEventListener("click",loadProjectReports);
  $("report-project-org").addEventListener("change",loadProjectReports);
  $("export-org-report").addEventListener("click",()=>downloadCsv("zirconai-organisations.csv",organizationReportRows));
  $("export-project-report").addEventListener("click",()=>downloadCsv("zirconai-projets.csv",projectReportRows));

  async function loadOperations(){
    opsMessage("ops-request-message","Chargement du centre des opérations…");
    try{await loadOperationsSummary();await loadServiceRequests();}
    catch(error){opsMessage("ops-request-message",error.message,true);}
  }
  async function populateOperationOrganizations(){
    const select=$("ops-request-org");if(select.options.length>1)return;
    const data=await api("/pilot/organizations/?page_size=100");
    (data.items||[]).forEach(org=>{const option=document.createElement("option");option.value=org.id;option.textContent=org.name+" · "+org.slug;select.appendChild(option);});
  }
  document.querySelectorAll(".ops-tab").forEach(button=>button.addEventListener("click",()=>{
    document.querySelectorAll(".ops-tab").forEach(tab=>tab.classList.toggle("active",tab===button));
    const tab=button.dataset.opsTab;
    $("ops-requests-panel").hidden=tab!=="requests";$("ops-incidents-panel").hidden=tab!=="incidents";$("ops-maintenance-panel").hidden=tab!=="maintenance";
    if(tab==="requests")loadServiceRequests();if(tab==="incidents")loadIncidents();if(tab==="maintenance")loadMaintenancePlans();
  }));
  $("ops-refresh").addEventListener("click",()=>{loadOperationsSummary().catch(()=>{});const active=document.querySelector(".ops-tab.active")?.dataset.opsTab;if(active==="incidents")loadIncidents();else if(active==="maintenance")loadMaintenancePlans();else loadServiceRequests();});
  $("ops-request-search-btn").addEventListener("click",loadServiceRequests);
  $("ops-incident-search-btn").addEventListener("click",loadIncidents);
  $("ops-maintenance-search-btn").addEventListener("click",loadMaintenancePlans);
  $("ops-request-close").addEventListener("click",()=>$("ops-request-dialog").close());
  $("ops-request-cancel").addEventListener("click",()=>$("ops-request-dialog").close());
  $("operation-new-request").addEventListener("click",async()=>{
    $("ops-request-error").textContent="";
    try{await populateOperationOrganizations();$("ops-request-dialog").showModal();}
    catch(error){opsMessage("ops-request-message",error.message,true);}
  });
  $("ops-request-form").addEventListener("submit",async event=>{
    event.preventDefault();const button=$("ops-request-form").querySelector('button[type="submit"]');button.disabled=true;$("ops-request-error").textContent="";
    const payload={organization_id:$("ops-request-org").value,title:$("ops-request-title").value.trim(),request_type:$("ops-request-type").value,priority:$("ops-request-priority-form").value,description:$("ops-request-description").value.trim()};
    if(session?.user?.id)payload.requester_id=session.user.id;
    try{const created=await api("/pilot/service-requests/",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});$("ops-request-dialog").close();$("ops-request-form").reset();await loadOperationsSummary();await loadServiceRequests();opsMessage("ops-request-message","Demande "+created.reference+" créée.");}
    catch(error){$("ops-request-error").textContent=error.message;}
    finally{button.disabled=false;}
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
