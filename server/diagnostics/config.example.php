<?php
declare(strict_types=1);

// Copy to config.php OUTSIDE public_html. Keep src/ beside this private file.
// Generate two independent secrets with: php -r 'echo bin2hex(random_bytes(32));'
return [
    'receiver_path' => __DIR__ . '/src/receiver.php',
    'database_path' => __DIR__ . '/data/diagnostics.sqlite',
    'admin_token' => 'REPLACE_WITH_RANDOM_ADMIN_TOKEN',
    'ip_hash_secret' => 'REPLACE_WITH_DIFFERENT_RANDOM_SECRET',
    'retention_days' => 30,              // 1..365; based on server receipt time.
    'registration_retention_days' => 90, // 1..365; since last consented heartbeat.
    'rate_window_seconds' => 60,        // 10..3600.
    'rate_requests' => 30,              // 1..1000 per direct peer IP/window.
    'rate_events' => 300,               // 1..10000 per direct peer IP/window.
    'max_stored_events' => 50000,       // 100..1000000; refuse new data when full.
    'max_installations' => 10000,       // 100..1000000.
];
