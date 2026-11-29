<?php
/**
 * ZirconAI — formulaire de contact pour hébergement OVH (PHP).
 * Reçoit le JSON envoyé par assets/zc-site.js sur /api/contact (réécrit vers ce fichier par .htaccess)
 * et envoie la demande à ContactAI@zirconai.fr.
 *
 * Réglages : copiez api/config.sample.php en api/config.php (non versionné) pour personnaliser.
 */
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');

$cfg = [
    'to'              => 'ContactAI@zirconai.fr',
    'from'            => 'noreply@zirconai.fr',          // adresse de votre domaine (meilleure délivrabilité)
    'allowed_origins' => ['https://zirconai.fr', 'https://www.zirconai.fr'],
    'rate_max'        => 5,                               // envois maximum…
    'rate_window'     => 600,                             // …par IP sur 10 minutes
    'turnstile_secret'=> '',                              // optionnel : clé secrète Cloudflare Turnstile
];
if (is_file(__DIR__ . '/config.php')) {
    $cfg = array_merge($cfg, (array) require __DIR__ . '/config.php');
}

function reply($status, array $body) {
    http_response_code($status);
    echo json_encode($body, JSON_UNESCAPED_UNICODE);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    // Diagnostic : ouvrir https://zirconai.fr/api/contact dans un navigateur.
    reply(405, ['ok' => false, 'error' => 'method_not_allowed', 'php' => PHP_MAJOR_VERSION . '.' . PHP_MINOR_VERSION, 'mail' => function_exists('mail'), 'mbstring' => function_exists('mb_substr')]);
}

$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '' && !in_array($origin, $cfg['allowed_origins'], true)) reply(403, ['ok' => false, 'error' => 'forbidden_origin']);
if (stripos($_SERVER['CONTENT_TYPE'] ?? '', 'application/json') === false) reply(415, ['ok' => false, 'error' => 'unsupported']);

$raw = file_get_contents('php://input', false, null, 0, 20001);
if ($raw === false || strlen($raw) > 20000) reply(413, ['ok' => false, 'error' => 'too_large']);
$data = json_decode($raw, true);
if (!is_array($data)) reply(400, ['ok' => false, 'error' => 'bad_json']);

// Honeypot : les robots remplissent le champ caché « website ».
if (!empty($data['website'])) reply(200, ['ok' => true]);

// Limitation de débit par IP (fichier dans le répertoire temporaire de l'hébergement).
$ip = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
$rlFile = sys_get_temp_dir() . '/zc_rl_' . hash('sha256', $ip . __FILE__);
$now = time();
$hits = [];
if (is_file($rlFile)) {
    $hits = array_filter((array) json_decode((string) @file_get_contents($rlFile), true), function ($t) use ($now, $cfg) { return is_int($t) && $now - $t < $cfg['rate_window']; });
}
$hits[] = $now;
@file_put_contents($rlFile, json_encode(array_values($hits)), LOCK_EX);
if (count($hits) > $cfg['rate_max']) reply(429, ['ok' => false, 'error' => 'rate_limited']);

$INTERESTS = ['Smart Tower', 'GrowthAI', 'ZirconAI Migration', 'SaaS Control Tower', 'DOCYRA AI', 'ZirconAI Academy', 'AI Transformation', 'AI Architecture', 'Local & Private AI', 'Cloud & Hybrid AI',
    'Intelligent Migration', 'AI Skills Engineering', 'AI Cost Optimization', 'Token Optimization', 'AI Agents', 'Multi-Model Orchestration', 'Partnerships', 'Other'];
$LIMITS = ['name' => 120, 'company' => 160, 'email' => 254, 'phone' => 40, 'country' => 80, 'subject' => 160, 'message' => 5000];

function clean($v, $max) {
    $s = is_scalar($v) ? (string) $v : '';
    $s = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $s) ?? '';
    return mb_substr(trim($s), 0, $max);
}
function oneLine($s) { return trim(preg_replace('/[\r\n]+/', ' ', $s) ?? ''); } // empêche l'injection d'en-têtes

$f = [];
foreach ($LIMITS as $k => $max) $f[$k] = clean($data[$k] ?? '', $max);
$f['interest'] = in_array($data['interest'] ?? '', $INTERESTS, true) ? $data['interest'] : '';

$errors = [];
foreach (['name', 'company', 'email', 'country', 'subject', 'message'] as $k) if ($f[$k] === '') $errors[] = $k;
if ($f['email'] !== '' && !filter_var($f['email'], FILTER_VALIDATE_EMAIL)) $errors[] = 'email';
if ($f['interest'] === '') $errors[] = 'interest';
if ($f['message'] !== '' && mb_strlen($f['message']) < 20) $errors[] = 'message';
if (($data['consent'] ?? null) !== true) $errors[] = 'consent';
if ($errors) reply(422, ['ok' => false, 'error' => 'validation', 'fields' => array_values(array_unique($errors))]);

if ($cfg['turnstile_secret'] !== '') {
    $ctx = stream_context_create(['http' => ['method' => 'POST', 'timeout' => 8,
        'header' => "Content-Type: application/x-www-form-urlencoded\r\n",
        'content' => http_build_query(['secret' => $cfg['turnstile_secret'], 'response' => clean($data['cf-turnstile-response'] ?? '', 2048), 'remoteip' => $ip])]]);
    $r = json_decode((string) @file_get_contents('https://challenges.cloudflare.com/turnstile/v0/siteverify', false, $ctx), true);
    if (empty($r['success'])) reply(403, ['ok' => false, 'error' => 'captcha']);
}

$rows = [
    'Nom' => $f['name'], 'Entreprise' => $f['company'], 'E-mail' => $f['email'], 'Téléphone' => $f['phone'] !== '' ? $f['phone'] : '—',
    'Pays' => $f['country'], "Domaine d'intérêt" => $f['interest'], 'Sujet' => $f['subject'],
    'Consentement RGPD' => 'Oui — ' . gmdate('c'), 'Page' => clean($data['page'] ?? '', 200), 'Langue' => clean($data['lang'] ?? '', 5),
];
$body = '';
foreach ($rows as $k => $v) $body .= $k . ' : ' . $v . "\n";
$body .= "\nMessage :\n" . $f['message'] . "\n";

$subject = '=?UTF-8?B?' . base64_encode(mb_substr(oneLine('[ZirconAI] ' . $f['interest'] . ' — ' . $f['subject']), 0, 200)) . '?=';
$headers = implode("\r\n", [
    'From: ZirconAI <' . $cfg['from'] . '>',
    'Reply-To: ' . oneLine($f['email']),
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: 8bit',
    'X-Mailer: ZirconAI-Contact',
]);

$sent = @mail($cfg['to'], $subject, $body, $headers);
if (!$sent && $cfg['from'] !== $cfg['to']) {
    // Repli : expédier depuis l'adresse de destination (boîte existante du domaine).
    $headers = str_replace('From: ZirconAI <' . $cfg['from'] . '>', 'From: ZirconAI <' . $cfg['to'] . '>', $headers);
    $sent = @mail($cfg['to'], $subject, $body, $headers);
}
if (!$sent) reply(502, ['ok' => false, 'error' => 'send_failed']);
reply(200, ['ok' => true]);
