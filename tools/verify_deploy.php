<?php
// Temporary deploy check: upload next to MANIFEST.sha256 in the site root, open it once, then delete it.
// Reports only counts and the names of public site files that are missing or differ.
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
$root = __DIR__;
$lines = @file($root . '/MANIFEST.sha256', FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES);
if (!$lines) { http_response_code(500); echo json_encode(['ok' => false, 'error' => 'no manifest']); exit; }
$missing = []; $differs = []; $ok = 0;
foreach ($lines as $line) {
    if (!preg_match('/^([0-9a-f]{64})  (.+)$/', $line, $m)) { continue; }
    $path = $root . '/' . $m[2];
    if (strpos($m[2], '..') !== false) { continue; }
    if (!is_file($path)) { $missing[] = $m[2]; continue; }
    if (hash_file('sha256', $path) !== $m[1]) { $differs[] = $m[2]; continue; }
    $ok++;
}
echo json_encode(['ok' => !$missing && !$differs, 'checked' => count($lines), 'matching' => $ok,
                  'missing' => array_slice($missing, 0, 20), 'differs' => array_slice($differs, 0, 20),
                  'php' => PHP_VERSION], JSON_PRETTY_PRINT);
