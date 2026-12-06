<?php
declare(strict_types=1);

// On cPanel, set this to /home/ACCOUNT/osdss-diagnostics/config.php, or supply
// OSDSS_DIAGNOSTICS_CONFIG through the hosting configuration. Never place it in public_html.
$configFile = getenv('OSDSS_DIAGNOSTICS_CONFIG') ?: dirname(__DIR__) . '/config.php';
ini_set('display_errors', '0');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');

try {
    $root = realpath($_SERVER['DOCUMENT_ROOT'] ?? '');
    $private = realpath($configFile);
    $inside = static function (string $path, string $directory): bool {
        $path = str_replace('\\', '/', $path);
        $directory = rtrim(str_replace('\\', '/', $directory), '/') . '/';
        if (PHP_OS_FAMILY === 'Windows') {
            $path = strtolower($path);
            $directory = strtolower($directory);
        }
        return str_starts_with($path . '/', $directory);
    };
    if (!$root || !$private || $inside($private, $root) || PHP_VERSION_ID < 80100) {
        throw new RuntimeException('Private configuration unavailable');
    }
    $config = require $private;
    $receiver = is_array($config) ? realpath($config['receiver_path'] ?? '') : false;
    if (!$receiver || $inside($receiver, $root)) {
        throw new RuntimeException('Private receiver unavailable');
    }
    require $receiver;
    \OSDSS\Diagnostics\serve($config, $root);
} catch (Throwable $error) {
    http_response_code(503);
    echo '{"error":"receiver_unavailable"}';
}
