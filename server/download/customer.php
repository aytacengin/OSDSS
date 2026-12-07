<?php
declare(strict_types=1);

// Maintainer-selected release only. Request/query/Host values never enter the target.
$releaseVersion = '0.1.0-alpha.4';
$downloadUrl = 'https://github.com/aytacengin/OSDSS/releases/download/v'
    . $releaseVersion . '/customer.exe';

header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
$method = $_SERVER['REQUEST_METHOD'] ?? '';
if ($method !== 'GET' && $method !== 'HEAD') {
    http_response_code(405);
    header('Allow: GET, HEAD');
    header('Content-Type: text/plain; charset=utf-8');
    echo "Method not allowed\n";
    exit;
}

header('Location: ' . $downloadUrl, true, 302);
exit;
