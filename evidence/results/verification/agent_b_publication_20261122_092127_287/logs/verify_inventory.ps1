param(
    [string]$Root = "C:\Users\carol\my-analysis\results\verification\agent_b_closeout_20261122_091105_245\agent_b_delivery"
)
$ErrorActionPreference = "Stop"
$inv = Import-Csv (Join-Path $Root "delivery_inventory.csv")

$rows = @()
$missing = 0; $hashBad = 0; $sizeBad = 0; $ok = 0

foreach ($r in $inv) {
    $rel = $r.path -replace '\\', '\'
    $full = Join-Path $Root $rel
    if (-not (Test-Path -LiteralPath $full)) {
        $rows += [pscustomobject]@{ path=$r.path; status="MISSING"; expected_sha=$r.sha256; actual_sha=""; expected_bytes=$r.bytes; actual_bytes="" }
        $missing++
        continue
    }
    $fi = Get-Item -LiteralPath $full
    $h = (Get-FileHash -LiteralPath $full -Algorithm SHA256).Hash
    $st = "OK"
    if ($h -ne $r.sha256) { $st = "SHA_MISMATCH"; $hashBad++ }
    if ([int64]$fi.Length -ne [int64]$r.bytes) { $st = if ($st -eq "OK") { "SIZE_MISMATCH" } else { "$st+SIZE_MISMATCH" }; $sizeBad++ }
    if ($st -eq "OK") { $ok++ }
    $rows += [pscustomobject]@{ path=$r.path; status=$st; expected_sha=$r.sha256; actual_sha=$h; expected_bytes=$r.bytes; actual_bytes=$fi.Length }
}

# files on disk not in inventory
$inventoryPaths = @{}
foreach ($r in $inv) { $inventoryPaths[($r.path -replace '/', '\').ToLowerInvariant()] = $true }
$diskFiles = Get-ChildItem -LiteralPath $Root -Recurse -File | Where-Object { $_.Name -ne "delivery_inventory.csv" }
$extra = @()
foreach ($f in $diskFiles) {
    $rel = $f.FullName.Substring($Root.Length + 1).ToLowerInvariant()
    if (-not $inventoryPaths.ContainsKey($rel)) { $extra += $rel }
}

"=== INVENTORY VERIFICATION ==="
"root              : $Root"
"inventory rows    : $($inv.Count)"
"disk files (excl inventory csv): $($diskFiles.Count)"
"OK                : $ok"
"MISSING           : $missing"
"SHA mismatches    : $hashBad"
"Size mismatches   : $sizeBad"
"Extra on disk     : $($extra.Count)"
if ($extra.Count -gt 0) { "--- extra ---"; $extra | ForEach-Object { "  $_" } }

$rows | Export-Csv -NoTypeInformation -Encoding utf8 (Join-Path $PSScriptRoot "inventory_check.csv")
"details -> inventory_check.csv"
