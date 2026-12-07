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

function drive_catalog(string $model, callable $children): array {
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
    foreach ($children(DRIVE_ROOT) as $row) {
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
                || !preg_match('/\.bin$/iD', $name)
                || strpbrk($name, '<>:"/\\|?*') !== false || preg_match('/[\x00-\x1f]/', $name)
                || !preg_match('/^v?(\d+\.\d+\.\d+(?:\.\d+)?)(?![\d.])/i', $name, $version)
                || preg_match_all('/arb[ _-]*(\d+)(?![a-z0-9])/i', $name, $arb) !== 1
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
                'model_code' => $model, 'arb' => (int)$arb[1][0], 'version' => $version[1],
                'filename' => $name, 'size_bytes' => (int)$row['size'],
                'sha256' => strtolower($row['sha256Checksum']), 'purpose' => 'gimbal_calibration',
                'download_url' => MEDIA_ENDPOINT . '?model=' . $model . '&file=' . $id,
            ];
        }
    }
    return $records;
}

function folder_name(string $name): string {
    return preg_replace('/^dji/', '', strtolower(preg_replace('/[^A-Za-z0-9]/', '', $name)));
}

function stream_firmware(string $id, array $record, string $key): void {
    $curl = drive_request(DRIVE_FILES . '/' . $id . '?alt=media', $key);
    set_time_limit(0);
    curl_setopt_array($curl, [
        CURLOPT_TIMEOUT => 0, CURLOPT_LOW_SPEED_LIMIT => 1, CURLOPT_LOW_SPEED_TIME => 45,
        CURLOPT_WRITEFUNCTION => static function ($handle, string $chunk) use ($record): int {
            if (curl_getinfo($handle, CURLINFO_RESPONSE_CODE) !== 200 || connection_aborted()) {
                return 0;
            }
            if (!headers_sent()) {
                header('Content-Type: application/octet-stream');
                header('Content-Length: ' . $record['size_bytes']);
                header('X-Accel-Buffering: no');
            }
            echo $chunk;
            flush();
            return strlen($chunk);
        },
    ]);
    if (curl_exec($curl) === false || curl_getinfo($curl, CURLINFO_RESPONSE_CODE) !== 200) {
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
    if ($_SERVER['REQUEST_METHOD'] !== 'GET' || !is_string($model) || !isset(MODELS[$model])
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
        $records = drive_catalog($model, static function ($folder) use ($key) {
            return drive_children($folder, $key);
        });
        if ($id === null) {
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
