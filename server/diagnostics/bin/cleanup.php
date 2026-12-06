<?php
declare(strict_types=1);

// Run daily from cPanel Cron Jobs: PHP_BINARY cleanup.php PRIVATE_CONFIG PUBLIC_HTML
// This deletes expired rows even when the receiver has no incoming traffic.
if (PHP_SAPI !== 'cli' || $argc !== 3) { exit(2); }
try {
    $configPath = realpath($argv[1]);
    $publicRoot = realpath($argv[2]);
    if (!$configPath || !$publicRoot) { throw new RuntimeException('Invalid path'); }
    $config = require $configPath;
    require $config['receiver_path'];
    $config = \OSDSS\Diagnostics\validate_config($config, $publicRoot);
    $db = \OSDSS\Diagnostics\database($config);
    $deleted = \OSDSS\Diagnostics\prune_expired($db, $config);
    echo json_encode(['deleted_events' => $deleted], JSON_THROW_ON_ERROR), PHP_EOL;
} catch (Throwable $error) {
    fwrite(STDERR, "Diagnostic cleanup failed; check private configuration.\n");
    exit(1);
}
