<?php
declare(strict_types=1);

namespace OSDSS\Diagnostics;

use DateTimeImmutable;
use PDO;
use RuntimeException;
use stdClass;
use Throwable;

const BODY_LIMIT = 131072;
const EVENT_LIMIT = 12288;
const EVENT_FIELDS = [
    'schema_version', 'event_id', 'session_id', 'device_session_id', 'operation_id',
    'timestamp', 'started_at', 'duration_ms', 'event', 'status', 'operation',
    'model_name', 'model_code', 'profile_id', 'firmware_version', 'firmware_status',
    'firmware_source', 'firmware_observed_at', 'app_version', 'source_commit', 'os',
    'language', 'error', 'summary', 'installation_id',
];

final class HttpError extends RuntimeException
{
    public function __construct(public int $status, string $message) { parent::__construct($message); }
}

function fail(string $message = 'invalid_event'): never { throw new HttpError(422, $message); }

function object_fields(mixed $value, array $allowed): stdClass
{
    if (!$value instanceof stdClass || array_diff(array_keys(get_object_vars($value)), $allowed)) {
        fail('unknown_or_invalid_field');
    }
    return $value;
}

function text_value(mixed $value, int $max, bool $nullable = true): void
{
    if ($nullable && $value === null) { return; }
    if (!is_string($value) || strlen($value) > $max || preg_match('/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/', $value)) {
        fail();
    }
}

function uuid_value(mixed $value, bool $nullable = true): void
{
    if ($nullable && $value === null) { return; }
    if (!is_string($value) || !preg_match('/^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/iD', $value)) {
        fail('invalid_identifier');
    }
}

function date_value(mixed $value, bool $nullable = true): void
{
    if ($nullable && $value === null) { return; }
    if (!is_string($value) || !preg_match('/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})$/D', $value)) {
        fail('invalid_timestamp');
    }
    try {
        new DateTimeImmutable($value);
        $errors = DateTimeImmutable::getLastErrors();
        if ($errors && ($errors['warning_count'] || $errors['error_count'])) { fail('invalid_timestamp'); }
    } catch (\Exception $error) { fail('invalid_timestamp'); }
}

function bounded_integer(mixed $value, int $min, int $max): bool
{
    return is_int($value) && $value >= $min && $value <= $max;
}

function validate_event(mixed $input): stdClass
{
    $event = object_fields($input, EVENT_FIELDS);
    if (($event->schema_version ?? null) !== 1) { fail('unsupported_schema'); }
    uuid_value($event->event_id ?? null, false);
    uuid_value($event->session_id ?? null, false);
    foreach (['device_session_id', 'operation_id', 'installation_id'] as $field) { uuid_value($event->$field ?? null); }
    date_value($event->timestamp ?? null, false);
    foreach (['started_at', 'firmware_observed_at'] as $field) { date_value($event->$field ?? null); }
    foreach (['event', 'status'] as $field) {
        text_value($event->$field ?? null, 80, false);
        if (!preg_match('/^[a-zA-Z0-9_.:-]+$/D', $event->$field)) { fail(); }
    }
    foreach (['operation', 'model_name', 'model_code', 'profile_id', 'firmware_version',
              'firmware_status', 'firmware_source', 'app_version', 'os', 'language'] as $field) {
        text_value($event->$field ?? null, 640);
    }
    if (isset($event->source_commit) && (!is_string($event->source_commit) || !preg_match('/^[a-f0-9]{40}$/D', $event->source_commit))) {
        fail();
    }
    if (isset($event->duration_ms) && !bounded_integer($event->duration_ms, 0, 604800000)) { fail(); }
    if (isset($event->error)) {
        $error = object_fields($event->error, ['type', 'message', 'stack']);
        text_value($error->type ?? null, 400, false);
        text_value($error->message ?? null, 2800, false);
        if (!is_array($error->stack ?? null) || count($error->stack) > 12) { fail(); }
        foreach ($error->stack as $entry) {
            $frame = object_fields($entry, ['file', 'function', 'line']);
            text_value($frame->file ?? null, 400, false);
            text_value($frame->function ?? null, 400, false);
            if (strpbrk($frame->file, '/\\:') !== false || !bounded_integer($frame->line ?? null, 1, 10000000)) { fail(); }
        }
    }
    if (isset($event->summary)) {
        $summary = object_fields($event->summary, ['status', 'reason', 'ok', 'code', 'stage', 'parameter_count', 'firmware_target_version']);
        foreach (['status', 'reason', 'stage', 'firmware_target_version'] as $field) { text_value($summary->$field ?? null, 720); }
        if (isset($summary->ok) && !is_bool($summary->ok)) { fail(); }
        if (isset($summary->parameter_count) && !bounded_integer($summary->parameter_count, 0, 1000000)) { fail(); }
        if (isset($summary->code) && !bounded_integer($summary->code, -2147483648, 2147483647)) { text_value($summary->code, 160, false); }
    }
    if (strlen(json_encode($event, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR)) > EVENT_LIMIT) { fail('event_too_large'); }
    return $event;
}

// Stable object order makes retry acknowledgement independent of JSON key order.
function canonical(mixed $value): mixed
{
    if ($value instanceof stdClass) {
        $fields = get_object_vars($value);
        ksort($fields, SORT_STRING);
        $result = new stdClass();
        foreach ($fields as $key => $item) { $result->$key = canonical($item); }
        return $result;
    }
    if (is_array($value)) { return array_map(__NAMESPACE__ . '\\canonical', $value); }
    return $value;
}

function validate_config(array $config, string $documentRoot): array
{
    foreach (['admin_token', 'ip_hash_secret'] as $key) {
        if (!is_string($config[$key] ?? null) || strlen($config[$key]) < 32 || strlen($config[$key]) > 512 || str_contains($config[$key], 'REPLACE_')) {
            throw new RuntimeException('Missing private secret');
        }
    }
    if (hash_equals($config['admin_token'], $config['ip_hash_secret'])) { throw new RuntimeException('Independent secrets required'); }
    foreach (['retention_days' => [30, 1, 365], 'registration_retention_days' => [90, 1, 365], 'rate_window_seconds' => [60, 10, 3600],
              'rate_requests' => [30, 1, 1000], 'rate_events' => [300, 1, 10000],
              'max_stored_events' => [50000, 100, 1000000], 'max_installations' => [10000, 100, 1000000]] as $key => [$default, $min, $max]) {
        $config[$key] = $config[$key] ?? $default;
        if (!bounded_integer($config[$key], $min, $max)) { throw new RuntimeException('Invalid private configuration'); }
    }
    $path = $config['database_path'] ?? '';
    if (!is_string($path) || $path === '' || str_contains($path, "\0")) { throw new RuntimeException('Invalid database path'); }
    $parent = realpath(dirname($path));
    if (!$parent || !is_writable($parent)) { throw new RuntimeException('Private data directory unavailable'); }
    $resolved = realpath($path) ?: $parent . DIRECTORY_SEPARATOR . basename($path);
    $normalized = str_replace('\\', '/', $resolved);
    $root = rtrim(str_replace('\\', '/', $documentRoot), '/') . '/';
    if (PHP_OS_FAMILY === 'Windows') { $normalized = strtolower($normalized); $root = strtolower($root); }
    if (str_starts_with($normalized . '/', $root) || is_link($path)) { throw new RuntimeException('Database must be private'); }
    $config['database_path'] = $resolved;
    return $config;
}

function database(array $config): PDO
{
    umask(0077);
    $db = new PDO('sqlite:' . $config['database_path'], null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
    $db->exec('PRAGMA busy_timeout=5000');
    $db->exec('PRAGMA synchronous=FULL');
    $db->exec('CREATE TABLE IF NOT EXISTS events (
        event_id TEXT PRIMARY KEY, received_at INTEGER NOT NULL, payload_hash TEXT NOT NULL,
        model_code TEXT, profile_id TEXT, firmware_version TEXT, status TEXT, error_type TEXT, payload TEXT NOT NULL,
        installation_id TEXT)');
    if (!in_array('installation_id', $db->query('PRAGMA table_info(events)')->fetchAll(PDO::FETCH_COLUMN, 1), true)) {
        $db->exec('ALTER TABLE events ADD COLUMN installation_id TEXT');
    }
    $db->exec('CREATE INDEX IF NOT EXISTS events_received ON events(received_at)');
    $db->exec('CREATE INDEX IF NOT EXISTS events_model_firmware ON events(model_code, firmware_version)');
    $db->exec('CREATE TABLE IF NOT EXISTS rate_limits (peer_hash TEXT NOT NULL, window INTEGER NOT NULL,
        requests INTEGER NOT NULL, event_count INTEGER NOT NULL, PRIMARY KEY(peer_hash, window))');
    $db->exec('CREATE TABLE IF NOT EXISTS installations (installation_id TEXT PRIMARY KEY, first_seen INTEGER NOT NULL,
        last_seen INTEGER NOT NULL, computer_name TEXT NOT NULL, country TEXT NOT NULL, city TEXT NOT NULL,
        location_source TEXT NOT NULL, app_version TEXT NOT NULL, source_commit TEXT)');
    $db->exec('CREATE INDEX IF NOT EXISTS installations_seen ON installations(last_seen)');
    $db->exec('CREATE INDEX IF NOT EXISTS events_installation ON events(installation_id)');
    return $db;
}

function rate_limit(PDO $db, array $config, int $count): void
{
    // REMOTE_ADDR is the direct peer. Do not trust user-supplied forwarding headers.
    $peer = hash_hmac('sha256', (string)($_SERVER['REMOTE_ADDR'] ?? 'unknown'), $config['ip_hash_secret']);
    $window = intdiv(time(), $config['rate_window_seconds']);
    $db->exec('BEGIN IMMEDIATE');
    try {
        $clean = $db->prepare('DELETE FROM rate_limits WHERE window < ?');
        $clean->execute([$window - 1]);
        $query = $db->prepare('SELECT requests,event_count FROM rate_limits WHERE peer_hash=? AND window=?');
        $query->execute([$peer, $window]);
        $old = $query->fetch(PDO::FETCH_ASSOC);
        if (($old && ($old['requests'] >= $config['rate_requests'] || $old['event_count'] + $count > $config['rate_events'])) || $count > $config['rate_events']) {
            throw new HttpError(429, 'rate_limited');
        }
        if (!$old && (int)$db->query('SELECT COUNT(*) FROM rate_limits')->fetchColumn() >= 10000) { throw new HttpError(503, 'receiver_capacity'); }
        $update = $db->prepare('INSERT INTO rate_limits(peer_hash,window,requests,event_count) VALUES(?,?,1,?)
            ON CONFLICT(peer_hash,window) DO UPDATE SET requests=requests+1,event_count=event_count+excluded.event_count');
        $update->execute([$peer, $window, $count]);
        $db->exec('COMMIT');
    } catch (Throwable $error) { $db->exec('ROLLBACK'); throw $error; }
}

function store_events(PDO $db, array $config, array $events): array
{
    $now = time();
    $accepted = [];
    $db->exec('BEGIN IMMEDIATE');
    try {
        $prune = $db->prepare('DELETE FROM events WHERE received_at < ?');
        $prune->execute([$now - $config['retention_days'] * 86400]);
        $count = (int)$db->query('SELECT COUNT(*) FROM events')->fetchColumn();
        $existing = $db->prepare('SELECT payload_hash FROM events WHERE event_id=?');
        $insert = $db->prepare('INSERT INTO events(event_id,received_at,payload_hash,model_code,profile_id,firmware_version,status,error_type,payload,installation_id) VALUES(?,?,?,?,?,?,?,?,?,?)');
        foreach ($events as $event) {
            $payload = json_encode(canonical($event), JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR);
            $hash = hash('sha256', $payload);
            $existing->execute([$event->event_id]);
            $previous = $existing->fetchColumn();
            if ($previous !== false && !hash_equals($previous, $hash)) { throw new HttpError(409, 'event_id_conflict'); }
            if ($previous === false) {
                if (++$count > $config['max_stored_events']) { throw new HttpError(503, 'receiver_capacity'); }
                $insert->execute([$event->event_id, $now, $hash, $event->model_code ?? null,
                    $event->profile_id ?? null, $event->firmware_version ?? null, $event->status,
                    $event->error->type ?? null, $payload, $event->installation_id ?? null]);
            }
            $accepted[] = $event->event_id;
        }
        $db->exec('COMMIT');
    } catch (Throwable $error) { $db->exec('ROLLBACK'); throw $error; }
    return ['accepted_event_ids' => array_values(array_unique($accepted)), 'server_timestamp' => gmdate('Y-m-d\TH:i:s\Z', $now)];
}

function prune_expired(PDO $db, array $config): int
{
    $events = $db->prepare('DELETE FROM events WHERE received_at < ?');
    $events->execute([time() - $config['retention_days'] * 86400]);
    $rates = $db->prepare('DELETE FROM rate_limits WHERE window < ?');
    $rates->execute([intdiv(time(), $config['rate_window_seconds']) - 1]);
    $registrations = $db->prepare('DELETE FROM installations WHERE last_seen < ?');
    $registrations->execute([time() - $config['registration_retention_days'] * 86400]);
    return $events->rowCount();
}

function validate_registration(mixed $input): stdClass
{
    $item = object_fields($input, ['installation_id', 'computer_name', 'country', 'city', 'location_source', 'app_version', 'source_commit']);
    uuid_value($item->installation_id ?? null, false);
    foreach (['computer_name' => 120, 'country' => 80, 'city' => 120, 'app_version' => 160] as $field => $limit) {
        text_value($item->$field ?? null, $limit * 4, false);
        if (preg_match_all('/./us', $item->$field) > $limit) { fail('registration_field_too_long'); }
    }
    if (($item->location_source ?? null) !== 'user') { fail('invalid_location_source'); }
    if (isset($item->source_commit) && (!is_string($item->source_commit) || !preg_match('/^[a-f0-9]{40}$/D', $item->source_commit))) { fail(); }
    return $item;
}

function register_installation(PDO $db, array $config, stdClass $item): array
{
    $now = time();
    $db->exec('BEGIN IMMEDIATE');
    try {
        prune_expired($db, $config);
        $exists = $db->prepare('SELECT 1 FROM installations WHERE installation_id=?');
        $exists->execute([$item->installation_id]);
        if ($exists->fetchColumn() === false && (int)$db->query('SELECT COUNT(*) FROM installations')->fetchColumn() >= $config['max_installations']) {
            throw new HttpError(503, 'receiver_capacity');
        }
        $update = $db->prepare('INSERT INTO installations VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(installation_id) DO UPDATE SET
            last_seen=excluded.last_seen, computer_name=excluded.computer_name, country=excluded.country, city=excluded.city,
            location_source=excluded.location_source, app_version=excluded.app_version, source_commit=excluded.source_commit');
        $update->execute([$item->installation_id, $now, $now, $item->computer_name, $item->country, $item->city,
            $item->location_source, $item->app_version, $item->source_commit ?? null]);
        $db->exec('COMMIT');
    } catch (Throwable $error) { $db->exec('ROLLBACK'); throw $error; }
    return ['schema_version' => 1, 'installation_id' => $item->installation_id, 'accepted' => true,
        'server_timestamp' => gmdate('Y-m-d\TH:i:s\Z', $now)];
}

function admin_report(PDO $db, array $config): array
{
    $allowed = ['view', 'model_code', 'profile_id', 'firmware_version', 'status', 'error_type', 'country', 'city', 'since', 'limit', 'offset'];
    if (array_diff(array_keys($_GET), $allowed)) { throw new HttpError(400, 'invalid_filter'); }
    $where = ['e.received_at >= ?'];
    $params = [time() - $config['retention_days'] * 86400];
    $installationWhere = ['i.last_seen >= ?'];
    $installationParams = [time() - $config['registration_retention_days'] * 86400];
    $eventFilters = ['e.installation_id = i.installation_id', 'e.received_at >= ?'];
    $eventParams = [$params[0]];
    foreach (['model_code', 'profile_id', 'firmware_version', 'status', 'error_type'] as $field) {
        if (isset($_GET[$field])) {
            text_value($_GET[$field], 640, false);
            $where[] = 'e.' . $field . ' = ?';
            $params[] = $_GET[$field];
            $eventFilters[] = 'e.' . $field . ' = ?';
            $eventParams[] = $_GET[$field];
        }
    }
    foreach (['country', 'city'] as $field) {
        if (isset($_GET[$field])) {
            text_value($_GET[$field], 480, false);
            $where[] = 'i.' . $field . ' = ?';
            $params[] = $_GET[$field];
            $installationWhere[] = 'i.' . $field . ' = ?';
            $installationParams[] = $_GET[$field];
        }
    }
    if (isset($_GET['since'])) {
        date_value($_GET['since'], false);
        $where[] = 'e.received_at >= ?';
        $params[] = (new DateTimeImmutable($_GET['since']))->getTimestamp();
        $eventFilters[] = 'e.received_at >= ?';
        $eventParams[] = end($params);
    }
    $limitText = $_GET['limit'] ?? '50';
    $offsetText = $_GET['offset'] ?? '0';
    if (!is_string($limitText) || !ctype_digit($limitText) || (int)$limitText < 1 || (int)$limitText > 100 ||
        !is_string($offsetText) || !ctype_digit($offsetText) || (int)$offsetText > 1000000) { throw new HttpError(400, 'invalid_filter'); }
    $whereSql = ' WHERE ' . implode(' AND ', $where);
    if (count($eventFilters) > 2) {
        $installationWhere[] = 'EXISTS (SELECT 1 FROM events e WHERE ' . implode(' AND ', $eventFilters) . ')';
        array_push($installationParams, ...$eventParams);
    }
    $installationSql = ' FROM installations i WHERE ' . implode(' AND ', $installationWhere);
    $eventSql = ' FROM events e LEFT JOIN installations i ON i.installation_id=e.installation_id' . $whereSql;
    $base = ['server_timestamp' => gmdate('Y-m-d\TH:i:s\Z'), 'evidence' => 'unverified_client_reports'];
    $view = $_GET['view'] ?? 'summary';
    if ($view === 'installations') {
        $query = $db->prepare('SELECT i.*' . $installationSql . ' ORDER BY i.last_seen DESC,i.installation_id LIMIT ' . (int)$limitText . ' OFFSET ' . (int)$offsetText);
        $query->execute($installationParams);
        $rows = $query->fetchAll(PDO::FETCH_ASSOC);
        foreach ($rows as &$row) {
            $row['active_24h'] = (int)$row['last_seen'] >= time() - 86400;
            $row['first_seen'] = gmdate('Y-m-d\TH:i:s\Z', (int)$row['first_seen']);
            $row['last_seen'] = gmdate('Y-m-d\TH:i:s\Z', (int)$row['last_seen']);
        }
        return $base + ['installations' => $rows];
    }
    if ($view === 'events') {
        $query = $db->prepare('SELECT e.received_at,e.payload,i.computer_name,i.country,i.city' . $eventSql . ' ORDER BY e.received_at DESC,e.event_id LIMIT ' . (int)$limitText . ' OFFSET ' . (int)$offsetText);
        $query->execute($params);
        $rows = [];
        foreach ($query as $row) {
            $rows[] = ['received_at' => gmdate('Y-m-d\TH:i:s\Z', (int)$row['received_at']),
                'computer_name' => $row['computer_name'], 'country' => $row['country'], 'city' => $row['city'],
                'event' => json_decode($row['payload'], false, 16, JSON_THROW_ON_ERROR)];
        }
        return $base + ['events' => $rows];
    }
    if ($view !== 'summary') { throw new HttpError(400, 'invalid_filter'); }
    $total = $db->prepare("SELECT COUNT(*) AS report_count, COALESCE(SUM(e.status='failed'),0) AS failed_reports, COALESCE(SUM(e.status='unverified'),0) AS unverified_reports" . $eventSql);
    $total->execute($params);
    $counts = array_map('intval', $total->fetch(PDO::FETCH_ASSOC));
    $installations = $db->prepare("SELECT COUNT(*) AS installation_count, COALESCE(SUM(i.last_seen >= ?),0) AS active_24h, COUNT(DISTINCT NULLIF(i.country,'')) AS country_count" . $installationSql);
    $installations->execute(array_merge([time() - 86400], $installationParams));
    $counts += array_map('intval', $installations->fetch(PDO::FETCH_ASSOC));
    $groups = $db->prepare('SELECT e.model_code,e.profile_id,e.firmware_version,e.status,e.error_type,COUNT(*) AS report_count' . $eventSql .
        ' GROUP BY e.model_code,e.profile_id,e.firmware_version,e.status,e.error_type ORDER BY report_count DESC,e.model_code LIMIT ' . (int)$limitText . ' OFFSET ' . (int)$offsetText);
    $groups->execute($params);
    return $base + $counts + ['groups' => $groups->fetchAll(PDO::FETCH_ASSOC)];
}

function serve(array $config, string $documentRoot): void
{
    try {
        $config = validate_config($config, $documentRoot);
        $method = $_SERVER['REQUEST_METHOD'] ?? '';
        if ($method === 'GET') {
            $authorization = $_SERVER['HTTP_AUTHORIZATION'] ?? $_SERVER['REDIRECT_HTTP_AUTHORIZATION'] ?? '';
            if (!is_string($authorization) || !hash_equals('Bearer ' . $config['admin_token'], $authorization)) {
                header('WWW-Authenticate: Bearer');
                throw new HttpError(401, 'unauthorized');
            }
            $db = database($config);
            prune_expired($db, $config);
            $result = admin_report($db, $config);
        } elseif ($method === 'POST') {
            if (($_SERVER['QUERY_STRING'] ?? '') !== '') { throw new HttpError(400, 'query_not_allowed'); }
            if (strtolower(trim(explode(';', $_SERVER['CONTENT_TYPE'] ?? '')[0])) !== 'application/json') { throw new HttpError(415, 'json_required'); }
            if ((int)($_SERVER['CONTENT_LENGTH'] ?? 0) > BODY_LIMIT) { throw new HttpError(413, 'body_too_large'); }
            $body = file_get_contents('php://input', false, null, 0, BODY_LIMIT + 1);
            if ($body === false || strlen($body) > BODY_LIMIT) { throw new HttpError(413, 'body_too_large'); }
            try { $input = json_decode($body, false, 16, JSON_THROW_ON_ERROR); }
            catch (\JsonException $error) { throw new HttpError(400, 'invalid_json'); }
            object_fields($input, ['schema_version', 'events', 'registration']);
            if (($input->schema_version ?? null) !== 1 || property_exists($input, 'events') === property_exists($input, 'registration')) { fail('invalid_batch'); }
            if (property_exists($input, 'registration')) {
                $registration = validate_registration($input->registration);
                $db = database($config);
                rate_limit($db, $config, 1);
                $result = register_installation($db, $config, $registration);
            } else {
            if (!is_array($input->events) || count($input->events) < 1 || count($input->events) > 100) { fail('invalid_batch'); }
            $events = array_map(__NAMESPACE__ . '\\validate_event', $input->events);
            $db = database($config);
            rate_limit($db, $config, count($events));
            $result = store_events($db, $config, $events);
            }
        } else {
            header('Allow: POST, GET');
            throw new HttpError(405, 'method_not_allowed');
        }
        echo json_encode($result, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR);
    } catch (HttpError $error) {
        http_response_code($error->status);
        if ($error->status === 429) { header('Retry-After: ' . ($config['rate_window_seconds'] ?? 60)); }
        echo json_encode(['error' => $error->getMessage()], JSON_THROW_ON_ERROR);
    }
}
