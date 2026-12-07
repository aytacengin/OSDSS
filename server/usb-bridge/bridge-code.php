<?php
declare(strict_types=1);
// Deploy to public_html/api/bridge-code.php. Only signed routing records are stored.
ini_set('display_errors', '0');
header('Content-Type: application/json');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
function finish(int $status, array $data = []): never {
    http_response_code($status);
    echo json_encode((object)$data, JSON_THROW_ON_ERROR);
    exit;
}
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') finish(405);
if (strtolower(trim(explode(';', $_SERVER['CONTENT_TYPE'] ?? '')[0])) !== 'application/json') finish(415);
try {
    $raw = file_get_contents('php://input', false, null, 0, 2049);
    if ($raw === false || strlen($raw) > 2048) finish(413);
    $q = json_decode($raw, true);
    if (!is_array($q) || !in_array($q['action'] ?? '', ['publish', 'resolve', 'reserve', 'offer'], true)
        || !is_string($q['lookup'] ?? null) || !preg_match('/^[a-f0-9]{64}$/D', $q['lookup'])) finish(400);
    $publish = $q['action'] === 'publish';
    $reserve = $q['action'] === 'reserve';
    $offer = $q['action'] === 'offer';
    $now = time();
    if (($reserve || $offer) && (!is_string($q['claim'] ?? null) || !preg_match('/^[a-f0-9]{64}$/D', $q['claim'])
        || !is_int($q['expires'] ?? null) || $q['expires'] <= $now || $q['expires'] > $now + 3720)) finish(400);
    if (($publish || $offer) && (!is_string($q['host'] ?? null) || strlen($q['host']) > 253
        || !preg_match('/^[a-z0-9]+(?:-[a-z0-9]+)*\.trycloudflare\.com$/D', $q['host'])
        || !is_int($q['expires'] ?? null) || $q['expires'] <= $now || $q['expires'] > $now + 3720
        || !is_string($q['nonce'] ?? null) || !preg_match('/^[a-f0-9]{32}$/D', $q['nonce'])
        || !is_string($q['tag'] ?? null) || !preg_match('/^[a-f0-9]{64}$/D', $q['tag']))) finish(400);
    $webroot = realpath($_SERVER['DOCUMENT_ROOT'] ?? '');
    if (!$webroot || $webroot === dirname($webroot)) finish(503);
    $dir = dirname($webroot) . '/osdss-bridge-private';
    umask(0077);
    if (is_link($dir) || (!is_dir($dir) && !@mkdir($dir, 0700) && !is_dir($dir))) finish(503);
    $db = new PDO('sqlite:' . $dir . '/codes.sqlite', null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
    $db->exec('PRAGMA busy_timeout=3000');
    $db->exec('CREATE TABLE IF NOT EXISTS codes (id TEXT PRIMARY KEY, host TEXT, expires INTEGER, nonce TEXT, tag TEXT)');
    $db->exec('CREATE TABLE IF NOT EXISTS hits (bucket TEXT PRIMARY KEY, minute INTEGER, n INTEGER)');
    $db->exec('CREATE TABLE IF NOT EXISTS reverse_codes (id TEXT PRIMARY KEY, claim TEXT NOT NULL, expires INTEGER NOT NULL, host TEXT, nonce TEXT, tag TEXT)');
    $db->exec('BEGIN IMMEDIATE');
    $minute = intdiv($now, 60);
    $db->prepare('DELETE FROM hits WHERE minute < ?')->execute([$minute]);
    $db->prepare('DELETE FROM codes WHERE expires <= ?')->execute([$now]);
    $db->prepare('DELETE FROM reverse_codes WHERE expires <= ?')->execute([$now]);
    // Use the socket peer supplied by the web server, never a client-supplied forwarding header.
    $ip = hash('sha256', $minute . '|' . ($_SERVER['REMOTE_ADDR'] ?? 'unknown'));
    foreach (['global' => 3000, $ip => ($q['action'] === 'resolve' ? 180 : 30)] as $key => $limit) {
        $bucket = $q['action'] . ':' . $key;
        $read = $db->prepare('SELECT n FROM hits WHERE bucket=?');
        $read->execute([$bucket]);
        $n = (int)$read->fetchColumn();
        if ($n >= $limit) { $db->exec('ROLLBACK'); finish(429); }
        $db->prepare('INSERT OR REPLACE INTO hits VALUES (?, ?, ?)')->execute([$bucket, $minute, $n + 1]);
    }
    if ($reserve) {
        if ((int)$db->query('SELECT COUNT(*) FROM reverse_codes')->fetchColumn() >= 5000) { $db->exec('COMMIT'); finish(429); }
        $write = $db->prepare('INSERT OR IGNORE INTO reverse_codes(id,claim,expires) SELECT ?,?,? WHERE NOT EXISTS (SELECT 1 FROM codes WHERE id=?)');
        $write->execute([$q['lookup'],$q['claim'],$q['expires'],$q['lookup']]);
        $ok = $write->rowCount() === 1;
        $db->exec('COMMIT'); finish($ok ? 201 : 409, ['ok'=>$ok]);
    }
    if ($offer) {
        $write = $db->prepare('UPDATE reverse_codes SET host=?,nonce=?,tag=? WHERE id=? AND claim=? AND expires=?');
        $write->execute([$q['host'],$q['nonce'],$q['tag'],$q['lookup'],hash('sha256',$q['claim']),$q['expires']]);
        $ok = $write->rowCount() === 1;
        $db->exec('COMMIT'); finish($ok ? 200 : 404, ['ok'=>$ok]);
    }
    $read = $db->prepare('SELECT expires,host,nonce,tag FROM reverse_codes WHERE id=?');
    $read->execute([$q['lookup']]);
    $reverse = $read->fetch(PDO::FETCH_ASSOC);
    if ($reverse) {
        $db->exec('COMMIT');
        if ($publish) finish(409);
        $reverse['mode']='reverse';
        $reverse['expires']=(int)$reverse['expires'];
        finish(200,$reverse);
    }
    if ($publish) {
        if ((int)$db->query('SELECT COUNT(*) FROM codes')->fetchColumn() >= 5000) {
            $db->exec('COMMIT'); finish(429);
        }
        $write = $db->prepare('INSERT OR IGNORE INTO codes VALUES (?, ?, ?, ?, ?)');
        $write->execute([$q['lookup'], $q['host'], $q['expires'], $q['nonce'], $q['tag']]);
        $ok = $write->rowCount() === 1;
        $db->exec('COMMIT');
        finish($ok ? 201 : 409, ['ok' => $ok]);
    }
    $read = $db->prepare('SELECT host, expires, nonce, tag FROM codes WHERE id=?');
    $read->execute([$q['lookup']]);
    $record = $read->fetch(PDO::FETCH_ASSOC);
    $db->exec('COMMIT');
    if (!$record) finish(404);
    $record['expires'] = (int)$record['expires'];
    finish(200, $record);
} catch (Throwable $error) { finish(503); }
