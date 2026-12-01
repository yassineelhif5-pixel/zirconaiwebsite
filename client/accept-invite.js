(() => {
"use strict";
const cfg=window.ZIRCONAI_PILOT_CONFIG||{},base=String(cfg.supabaseUrl||"").replace(/\/$/,""),key=String(cfg.supabaseAnonKey||"");
const $=id=>document.getElementById(id),form=$("accept-form"),message=$("accept-message");
let verifiedSession=null;
function fail(text){message.textContent=text;message.style.color="#e18a7d"}
function ready(){return base.startsWith("https://")&&key.length>20&&!key.startsWith("REMPLACER")}
async function post(path,payload,accessToken){const r=await fetch(base+"/auth/v1/"+path,{method:"POST",headers:{"Content-Type":"application/json","apikey":key,...(accessToken?{"Authorization":"Bearer "+accessToken}:{})},body:JSON.stringify(payload)});const d=await r.json().catch(()=>({}));if(!r.ok)throw Error(d.msg||d.message||d.error_description||"Le lien d'invitation est invalide ou expiré.");return d}
async function initialize(){if(!ready()){fail("Configuration Supabase manquante.");form.querySelector("button").disabled=true;return}
const fragment=new URLSearchParams(location.hash.replace(/^#/,""));
const tokenHash=new URLSearchParams(location.search).get("token_hash");
const type=fragment.get("type")||new URLSearchParams(location.search).get("type");
if(fragment.get("access_token")&&type==="invite"){verifiedSession={access_token:fragment.get("access_token"),refresh_token:fragment.get("refresh_token")};history.replaceState(null,"",location.pathname)}
else if(tokenHash&&type==="invite"){try{verifiedSession=await post("verify",{token_hash:tokenHash,type:"invite"});history.replaceState(null,"",location.pathname)}catch(e){fail(e.message);form.querySelector("button").disabled=true;return}}
else{fail("Lien d'invitation manquant. Ouvrez le lien reçu par e-mail ou demandez une nouvelle invitation.");form.querySelector("button").disabled=true;return}
if(!verifiedSession?.access_token){fail("La vérification de l'invitation n'a pas retourné de session.");form.querySelector("button").disabled=true;return}
message.textContent="Invitation vérifiée. Définissez votre mot de passe.";
message.style.color="#73c9a1";
}
form.addEventListener("submit",async e=>{e.preventDefault();if(!verifiedSession?.access_token){fail("Vérifiez d'abord votre invitation.");return}const password=$("password").value,confirm=$("confirm-password").value;if(password!==confirm){fail("Les deux mots de passe ne correspondent pas.");return}if(password.length<8){fail("Le mot de passe doit contenir au moins 8 caractères.");return}const b=form.querySelector("button");b.disabled=true;try{const r=await fetch(base+"/auth/v1/user",{method:"PUT",headers:{"Content-Type":"application/json","apikey":key,"Authorization":"Bearer "+verifiedSession.access_token},body:JSON.stringify({password})});const d=await r.json().catch(()=>({}));if(!r.ok)throw Error(d.msg||d.message||"Impossible de définir le mot de passe.");sessionStorage.setItem("zc_client_session",JSON.stringify({...verifiedSession,...d,expires_at:Math.floor(Date.now()/1000)+3600}));message.style.color="#73c9a1";message.textContent="Votre compte est activé. Redirection vers votre espace client…";setTimeout(()=>location.replace("/client/"),900)}catch(err){fail(err.message)}finally{b.disabled=false;$("password").value="";$("confirm-password").value=""}});
initialize();
})();