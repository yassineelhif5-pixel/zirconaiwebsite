/*
 * Configuration publique du portail Pilot.
 * La clé anon/publishable Supabase est conçue pour être utilisée côté navigateur.
 * Ne jamais placer ici une clé service_role, secret key, mot de passe DB ou DJANGO_SECRET_KEY.
 */
window.ZIRCONAI_PILOT_CONFIG = {
  apiBaseUrl: "https://api.zirconai.fr/api",
  supabaseUrl: "https://unygwjayhkutkuciethp.supabase.co",
  supabaseAnonKey: "REMPLACER_PAR_LA_CLE_PUBLISHABLE_OU_ANON_SUPABASE"
};
