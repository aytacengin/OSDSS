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
    if (!is_array($q) || !in_array($q['action'] ?? '', ['publish', 'resolve'], true)
        || !is_string($q['lookup'] ?? null) || !preg_match('/^[a-f0-9]{64}$/D', $q['lookup'])) finish(400);
    $publish = $q['action'] === 'publish';
    $now = time();
    if ($publish && (!is_string($q['host'] ?? null) || strlen($q['host']) > 253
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
    $db->exec('BEGIN IMMEDIATE');
    $minute = intdiv($now, 60);
    $db->prepare('DELETE FROM hits WHERE minute < ?')->execute([$minute]);
    $db->prepare('DELETE FROM codes WHERE expires <= ?')->execute([$now]);
    // Use the socket peer supplied by the web server, never a client-supplied forwarding header.
    $ip = hash('sha256', $minute . '|' . ($_SERVER['REMOTE_ADDR'] ?? 'unknown'));
    foreach (['global' => 1000, $ip => ($publish ? 30 : 90)] as $key => $limit) {
        $bucket = $q['action'] . ':' . $key;
        $read = $db->prepare('SELECT n FROM hits WHERE bucket=?');
        $read->execute([$bucket]);
        $n = (int)$read->fetchColumn();
        if ($n >= $limit) { $db->exec('ROLLBACK'); finish(429); }
        $db->prepare('INSERT OR REPLACE INTO hits VALUES (?, ?, ?)')->execute([$bucket, $minute, $n + 1]);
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
