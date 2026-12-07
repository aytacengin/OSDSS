<?php
declare(strict_types=1);

const DRIVE_ROOT = '1npThOPIPr__stS_yF7yhFG3519FQ8SuF';
const DRIVE_FILES = 'https://www.googleapis.com/drive/v3/files';
const MEDIA_ENDPOINT = 'https://djiservicetool.com/api/firmware-drive.php';
const FOLDER_TYPE = 'application/vnd.google-apps.folder';
const MODELS = [
    'MG1' => ['agras-mg-1', ['agrasmg1']],
    'MG1S' => ['agras-mg-1s', ['agrasmg1s']],
    'WM232' => ['air-2s', ['air2s']],
    'WA233' => ['air-3', ['air3']],
    'WA234' => ['air-3s', ['air3s']],
    'WA520' => ['avata-2', ['avata2']],
    'WA530' => ['avata-360', ['avata360']],
    'WM169' => ['avata', ['avata']],
    'WA141' => ['flip', ['flip']],
    'WM170' => ['fpv', ['fpv']],
    'WM610' => ['inspire-1-pro', ['inspire1pro']],
    'WM600' => ['inspire-1', ['inspire1']],
    'WM620' => ['inspire-2', ['inspire2']],
    'WM630' => ['inspire-3', ['inspire3']],
    'WA152' => ['lito-1', ['lito1']],
    'WA151' => ['lito-x1', ['litox1']],
    'MAT100' => ['matrice-100', ['matrice100']],
    'MAT200' => ['matrice-200', ['matrice200']],
    'WA345T' => ['matrice-4t', ['matrice4t']],
    'MAT600' => ['matrice-600', ['matrice600']],
    'WM246' => ['mavic-2-enterprise-dual', ['mavic2enterprisedual']],
    'WM247' => ['mavic-2-enterprise-rtk', ['mavic2enterprisertk']],
    'WM245' => ['mavic-2-enterprise', ['mavic2enterprise']],
    'WM240' => ['mavic-2', ['mavic2']],
    'WM2605' => ['mavic-3-classic', ['mavic3classic']],
    'WM265E' => ['mavic-3-enterprise', ['mavic3enterprise']],
    'WM265M' => ['mavic-3-multispectral', ['mavic3multispectral']],
    'WM261' => ['mavic-3-pro', ['mavic3pro']],
    'WM265T' => ['mavic-3-thermal', ['mavic3thermal']],
    'WM260' => ['mavic-3', ['mavic3']],
    'WA341' => ['mavic-4-pro', ['mavic4pro']],
    'WM231' => ['mavic-air-2', ['mavicair2', 'air2']],
    'WM230' => ['mavic-air', ['mavicair']],
    'WM160' => ['mavic-mini', ['mavicmini', 'mini1']],
    'WM220' => ['mavic-pro', ['mavicpro']],
    'WM1615' => ['mini-2-se', ['mini2se']],
    'WM161' => ['mini-2', ['mini2']],
    'WM162' => ['mini-3-pro', ['mini3pro']],
    'WM163' => ['mini-3', ['mini3']],
    'WA140' => ['mini-4-pro', ['mini4pro']],
    'WM1617' => ['mini-4k-wm1617', ['mini4kwm1617']],
    'WA1617' => ['mini-4k', []],
    'WA150' => ['mini-5-pro', ['mini5pro']],
    'WM1605' => ['mini-se', ['minise']],
    'WA020' => ['neo-2', ['neo2']],
    'WA521' => ['neo', ['neo']],
    'WM325' => ['phantom-3-4k', ['phantom34k']],
    'P3S' => ['phantom-3-advanced-p3s', ['phantom3advancedp3s']],
    'WM322' => ['phantom-3-advanced', []],
    'P3X' => ['phantom-3-professional-p3x', ['phantom3professionalp3x']],
    'WM323' => ['phantom-3-professional', []],
    'P3C' => ['phantom-3-standard-p3c', ['phantom3standardp3c']],
    'WM321' => ['phantom-3-standard', []],
    'WM332' => ['phantom-4-advanced', ['phantom4advanced']],
    'WM336' => ['phantom-4-multispectral', ['phantom4multispectral']],
    'WM335' => ['phantom-4-pro-2-0', ['phantom4pro20']],
    'WM331' => ['phantom-4-professional', ['phantom4professional']],
    'WM334' => ['phantom-4-rtk', ['phantom4rtk']],
    'WM330' => ['phantom-4-standard', ['phantom4standard']],
    'WM100' => ['spark', ['spark']],
];

function drive_request(string $url, string $key) {
    $curl = curl_init($url);
    curl_setopt_array($curl, [
        CURLOPT_HTTPHEADER => ['X-Goog-Api-Key: ' . $key, 'Accept-Encoding: identity'],
        CURLOPT_PROTOCOLS => CURLPROTO_HTTPS,
        CURLOPT_CONNECTTIMEOUT => 10,
        CURLOPT_TIMEOUT => 18,
        CURLOPT_FAILONERROR => true,
    ]);
    return $curl;
}

function valid_drive_id(string $id): bool {
    return preg_match('/^[A-Za-z0-9_-]{10,128}$/D', $id) === 1;
}

function drive_children(string $folder, string $key): Generator {
    if (!valid_drive_id($folder)) {
        throw new RuntimeException('Unexpected folder identifier');
    }
    $params = [
        'q' => "'$folder' in parents and trashed=false",
        'fields' => 'nextPageToken,incompleteSearch,files(id,name,mimeType,size,sha256Checksum,modifiedTime,capabilities(canDownload))',
        'pageSize' => '1000',
    ];
    $seen = [];
    do {
        $curl = drive_request(DRIVE_FILES . '?' . http_build_query($params), $key);
        curl_setopt($curl, CURLOPT_RETURNTRANSFER, true);
        $raw = curl_exec($curl);
        if ($raw === false) {
            throw new RuntimeException('Drive listing unavailable');
        }
        $page = json_decode($raw, true, 32, JSON_THROW_ON_ERROR);
        if (!is_array($page['files'] ?? null) || !empty($page['incompleteSearch'])) {
            throw new RuntimeException('Drive listing was incomplete');
        }
        yield from $page['files'];
        $next = $page['nextPageToken'] ?? '';
        if (isset($seen[$next])) {
            throw new RuntimeException('Drive repeated a page');
        }
        $seen[$next] = true;
        $params['pageToken'] = $next;
    } while ($next !== '');
}

function drive_catalog(string $model, callable $children, ?array $rootRows = null): array {
    [$profile, $names] = MODELS[$model];
    $names[] = strtolower($model);
    $otherModels = [];
    foreach (MODELS as $code => [, $aliases]) {
        if ($code !== $model) {
            foreach (array_merge($aliases, [strtolower($code)]) as $alias) {
                $otherModels[$alias] = true;
            }
        }
    }
    $folders = [];
    foreach ($rootRows ?? $children(DRIVE_ROOT) as $row) {
        $name = folder_name($row['name']);
        if ($row['mimeType'] === FOLDER_TYPE && in_array($name, $names, true)) {
            $folders[] = $row['id'];
        }
    }
    $records = [];
    $latest = [];
    $visited = [];
    while ($folders) {
        $folder = array_pop($folders);
        if (isset($visited[$folder])) {
            continue;
        }
        $visited[$folder] = true;
        foreach ($children($folder) as $row) {
            if ($row['mimeType'] === FOLDER_TYPE) {
                if (!isset($otherModels[folder_name($row['name'])])) {
                    $folders[] = $row['id'];
                }
                continue;
            }
            $name = $row['name'];
            $id = $row['id'];
            if (!valid_drive_id($id) || empty($row['capabilities']['canDownload'])
                || !preg_match('/\.(bin|zip|tar|tgz|gz|sig|fw)$/iD', $name)
                || strpbrk($name, '<>:"/\\|?*') !== false || preg_match('/[\x00-\x1f]/', $name)
                || !preg_match('/^[a-f0-9]{64}$/iD', $row['sha256Checksum'] ?? '')
                || (int)($row['size'] ?? 0) < 1) {
                continue;
            }
            // Drive can keep two revisions as separate files with the same name.
            $key = strtolower($name);
            $stamp = [$row['modifiedTime'] ?? '', $id];
            if (isset($latest[$key]) && $latest[$key] >= $stamp) {
                continue;
            }
            if (isset($latest[$key])) {
                unset($records[$latest[$key][1]]);
            }
            $latest[$key] = $stamp;
            $records[$id] = [
                'id' => 'drive-' . hash('sha256', $id), 'profile_id' => $profile,
                'model_code' => $model, 'arb' => null, 'version' => 'unknown',
                'filename' => $name, 'size_bytes' => (int)$row['size'],
                'sha256' => strtolower($row['sha256Checksum']),
                'purpose' => stripos($name, 'calibration') !== false ? 'gimbal_calibration' : 'system_firmware',
                'model_arb_basis' => 'unavailable',
                'download_url' => MEDIA_ENDPOINT . '?model=' . $model . '&file=' . $id,
            ];
        }
    }
    return $records;
}

function all_drive_packages(callable $children): array {
    $root = [];
    foreach ($children(DRIVE_ROOT) as $row) {
        if ($row['mimeType'] === FOLDER_TYPE) {
            $root[folder_name($row['name'])][] = $row;
        }
    }
    $records = [];
    foreach (MODELS as $code => [, $aliases]) {
        $folders = [];
        foreach (array_unique(array_merge($aliases, [strtolower($code)])) as $alias) {
            foreach ($root[$alias] ?? [] as $row) {
                $folders[] = $row;
            }
        }
        if ($folders) {
            $records += drive_catalog($code, $children, $folders);
        }
    }
    return $records;
}

function folder_name(string $name): string {
    return preg_replace('/^dji/', '', strtolower(preg_replace('/[^A-Za-z0-9]/', '', $name)));
}

// Read only a bounded prefix for catalog display. The desktop checks the full
// downloaded package again before a device operation.
const HEADER_BYTES = 262144;

function firmware_header(string $blob): ?array {
    if (substr($blob, 0, 2) === "\x1f\x8b") {
        $stream = inflate_init(ZLIB_ENCODING_GZIP);
        $plain = '';
        // Feed small slices so a compressed header cannot expand without bound.
        for ($i = 0; $i < strlen($blob) && strlen($plain) < HEADER_BYTES; $i += 256) {
            $part = @inflate_add($stream, substr($blob, $i, 256), ZLIB_SYNC_FLUSH);
            if ($part === false || $part === '' && inflate_get_status($stream) === ZLIB_STREAM_END) {
                break;
            }
            $plain .= $part;
        }
        $blob = substr($plain, 0, HEADER_BYTES);
    } elseif (substr($blob, 0, 4) === "PK\x03\x04") {
        $xmlParts = [];
        for ($i = 0; substr($blob, $i, 4) === "PK\x03\x04" && $i + 30 <= strlen($blob);) {
            $h = unpack('vflags/vmethod/x4/x4/Vcompressed/Vsize/vname/vextra', substr($blob, $i + 6, 24));
            $filename = substr($blob, $i + 30, $h['name']);
            $start = $i + 30 + $h['name'] + $h['extra'];
            $end = $start + $h['compressed'];
            if (($h['flags'] & 9) || $end > strlen($blob)) {
                break;
            }
            if ($h['size'] <= HEADER_BYTES && preg_match('/\.(xml|cfg|cfg\.sig)$/iD', $filename)) {
                $data = substr($blob, $start, $h['compressed']);
                $plain = $h['method'] === 8 ? @gzinflate($data, HEADER_BYTES) : ($h['method'] === 0 ? $data : false);
                if ($plain !== false && strlen($plain) === $h['size']) {
                    $xmlParts[] = $plain;
                    if (array_sum(array_map('strlen', $xmlParts)) >= HEADER_BYTES) {
                        break;
                    }
                }
            }
            $i = $end;
        }
        $blob = implode("\n", $xmlParts);
    }
    if (!preg_match_all('~<dji\b[^>]*>.*?</dji\s*>~is', $blob, $parts)) {
        return null;
    }
    $versions = $models = $levels = [];
    foreach ($parts[0] as $part) {
        if (stripos($part, '<!') !== false) {
            continue;
        }
        $xml = @simplexml_load_string($part, 'SimpleXMLElement', LIBXML_NONET);
        if ($xml === false) {
            continue;
        }
        foreach ($xml->xpath('//device[@id]') as $device) {
            $models[] = strtoupper(trim((string)$device['id']));
        }
        foreach ($xml->xpath('//firmware[@formal]') as $fw) {
            $versions[] = trim((string)$fw['formal']);
        }
        foreach ($xml->xpath('//release[@version][@antirollback]') as $release) {
            $arb = (string)$release['antirollback'];
            if (preg_match('/^[0-9]{1,9}$/D', $arb)) {
                $levels[(string)$release['version']][] = (int)$arb;
            }
        }
    }
    $versions = array_values(array_unique($versions));
    $models = array_values(array_unique($models));
    if (!$models || count($versions) !== 1 || !preg_match('/^[0-9]+(?:\.[0-9]+){1,4}$/D', $versions[0])) {
        return null;
    }
    $values = array_values(array_unique($levels[$versions[0]] ?? []));
    return ['models'=>$models, 'version'=>$versions[0], 'arb'=>count($values) === 1 ? $values[0] : null];
}

function apply_header(array &$records, string $id, ?array $meta): void {
    if ($meta === null) {
        return;
    }
    if (!in_array($records[$id]['model_code'], $meta['models'], true)) {
        unset($records[$id]);
        return;
    }
    $records[$id]['version'] = $meta['version'];
    $records[$id]['arb'] = $meta['arb'];
    $records[$id]['model_arb_basis'] = $meta['arb'] === null ? 'unavailable' : 'package_manifest';
}

function catalog_headers(array $records, string $key, string $cache): array {
    if (!is_dir($cache)) {
        @mkdir($cache, 0700, true);
    }
    foreach (array_chunk(array_keys($records), 6) as $ids) {
        $multi = curl_multi_init();
        $pending = [];
        $buffers = [];
        try {
            foreach ($ids as $id) {
                $path = $cache . '/' . $records[$id]['sha256'] . '.json';
                $saved = @file_get_contents($path);
                if ($saved !== false && is_array($entry = json_decode($saved, true)) && array_key_exists('metadata', $entry)) {
                    apply_header($records, $id, $entry['metadata']);
                    continue;
                }
                $curl = drive_request(DRIVE_FILES . '/' . $id . '?alt=media', $key);
                $buffers[$id] = '';
                curl_setopt($curl, CURLOPT_RANGE, '0-' . (HEADER_BYTES - 1));
                curl_setopt($curl, CURLOPT_WRITEFUNCTION, static function ($handle, $chunk) use (&$buffers, $id) {
                    $remaining = HEADER_BYTES - strlen($buffers[$id]);
                    $buffers[$id] .= substr($chunk, 0, $remaining);
                    return strlen($chunk) <= $remaining ? strlen($chunk) : 0;
                });
                curl_multi_add_handle($multi, $curl);
                $pending[$id] = [$curl, $path];
            }
            do {
                $status = curl_multi_exec($multi, $active);
                if ($active && $status === CURLM_OK && curl_multi_select($multi, 1.0) === -1) {
                    usleep(10000);
                }
            } while ($active && $status === CURLM_OK);
            foreach ($pending as $id => [$curl, $path]) {
                $expected = min(HEADER_BYTES, $records[$id]['size_bytes']);
                if (in_array(curl_getinfo($curl, CURLINFO_RESPONSE_CODE), [200, 206], true)
                    && strlen($buffers[$id]) === $expected) {
                    $meta = firmware_header($buffers[$id]);
                    apply_header($records, $id, $meta);
                    if (is_dir($cache) && ($temp = @tempnam($cache, 'header-')) !== false) {
                        if (@file_put_contents($temp, json_encode(['metadata'=>$meta])) !== false) {
                            @rename($temp, $path);
                        }
                        if (is_file($temp)) {
                            @unlink($temp);
                        }
                    }
                }
            }
        } finally {
            foreach ($pending as [$curl]) {
                curl_multi_remove_handle($multi, $curl);
            }
            curl_multi_close($multi);
        }
    }
    return $records;
}

function stream_firmware(string $id, array $record, string $key): void {
    $curl = drive_request(DRIVE_FILES . '/' . $id . '?alt=media&prettyPrint=false', $key);
    $range = '';
    $length = (int)$record['size_bytes'];
    $received = 0;
    $errorBody = '';
    set_time_limit(0);
    curl_setopt_array($curl, [
        CURLOPT_TIMEOUT => 0, CURLOPT_LOW_SPEED_LIMIT => 1, CURLOPT_LOW_SPEED_TIME => 45,
        CURLOPT_FAILONERROR => false,
        CURLOPT_RANGE => '0-' . ($length - 1),
        CURLOPT_HEADERFUNCTION => static function ($handle, string $header) use (&$range): int {
            if (stripos($header, 'Content-Range:') === 0) {
                $range = trim(substr($header, strlen('Content-Range:')));
            }
            return strlen($header);
        },
        CURLOPT_WRITEFUNCTION => static function ($handle, string $chunk) use ($length, &$range, &$received, &$errorBody): int {
            $status = curl_getinfo($handle, CURLINFO_RESPONSE_CODE);
            if ($status >= 400) {
                $errorBody .= substr($chunk, 0, 4096 - strlen($errorBody));
                return strlen($chunk);
            }
            if (($status !== 200 && !($status === 206 && $range === 'bytes 0-' . ($length - 1) . '/' . $length))
                || connection_aborted() || $received + strlen($chunk) > $length) {
                return 0;
            }
            if (!headers_sent()) {
                header('Content-Type: application/octet-stream');
                header('Content-Length: ' . $length);
                header('X-Accel-Buffering: no');
            }
            echo $chunk;
            flush();
            $received += strlen($chunk);
            return strlen($chunk);
        },
    ]);
    if (curl_exec($curl) === false || $received !== $length) {
        if (!headers_sent()) {
            header('X-OSDSS-Drive-Status: ' . (int)curl_getinfo($curl, CURLINFO_RESPONSE_CODE));
            header('X-OSDSS-Transfer-Error: ' . (int)curl_errno($curl));
            $reason = json_decode($errorBody, true)['error']['errors'][0]['reason'] ?? '';
            if (is_string($reason) && preg_match('/\A[A-Za-z0-9_]{1,80}\z/', $reason)) {
                header('X-OSDSS-Drive-Reason: ' . $reason);
            }
        }
        throw new RuntimeException('Drive download unavailable');
    }
}

function serve_catalog(): void {
    ini_set('display_errors', '0');
    header('Cache-Control: no-store, no-transform');
    header('X-Content-Type-Options: nosniff');
    header('Content-Type: application/json; charset=utf-8');
    $model = $_GET['model'] ?? '';
    $id = $_GET['file'] ?? null;
    $all = $model === 'all' && $id === null;
    if ($_SERVER['REQUEST_METHOD'] !== 'GET' || !is_string($model) || (!$all && !isset(MODELS[$model]))
        || ($id !== null && (!is_string($id) || !valid_drive_id($id)))) {
        http_response_code(400);
        return;
    }
    try {
        $private = dirname((string)realpath($_SERVER['DOCUMENT_ROOT'])) . '/osdss-drive-key.txt';
        $key = getenv('OSDSS_DRIVE_API_KEY') ?: trim((string)@file_get_contents($private));
        if (!$key || preg_match('/[\r\n]/', $key)) {
            http_response_code(503);
            return;
        }
        $children = static function ($folder) use ($key) {
            return drive_children($folder, $key);
        };
        $records = $all ? all_drive_packages($children) : drive_catalog($model, $children);
        if ($id === null) {
            $records = catalog_headers($records, $key, dirname($private) . '/osdss-firmware-headers-v1');
            echo json_encode(['schema_version' => 1, 'firmware' => array_values($records)], JSON_THROW_ON_ERROR);
        } elseif (!isset($records[$id])) {
            http_response_code(404);
        } else {
            stream_firmware($id, $records[$id], $key);
        }
    } catch (Throwable $error) {
        if (!headers_sent()) {
            header_remove('Content-Length');
            http_response_code(502);
        }
    }
}

if (realpath($_SERVER['SCRIPT_FILENAME'] ?? '') === __FILE__) {
    serve_catalog();
}
