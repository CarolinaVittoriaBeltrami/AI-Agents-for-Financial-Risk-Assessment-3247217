# build_archive.ps1 - Archival assembly script for the private submission repository
# Created 2026-11-17 by the researcher's archival OpenCode session.
# It copies existing evidence into C:\Users\carol\vix_submission_repo with SHA-256
# verification of every copied file (source vs destination). It never modifies
# originals, and aborts on any copy or hash mismatch.

$ErrorActionPreference = 'Stop'

$SRC_WF  = 'C:\Users\carol\vix-workflow'
$SRC_MY  = 'C:\Users\carol\my-analysis'
$RepoRoot     = 'C:\Users\carol\vix_submission_repo'

function Get-SHA256([string]$path) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $stream = [System.IO.File]::OpenRead($path)
        try { return ([System.BitConverter]::ToString($sha.ComputeHash($stream)) -replace '-', '').ToLowerInvariant() }
        finally { $stream.Dispose() }
    } finally { $sha.Dispose() }
}

if (Test-Path $RepoRoot) { throw "Destination already exists: $RepoRoot" }
New-Item -ItemType Directory -Path $RepoRoot | Out-Null

# Mapping entries: source path (absolute), destination path relative to $RepoRoot, role label.
# Directory entries are copied recursively with their relative structure.
$entries = @(
    @{ s = "$SRC_WF\plan.md";                                  d = 'plan.md';                                  r = 'Research protocol (frozen, plan.md v3.0)' },
    @{ s = "$SRC_WF\AGENTS.md";                                d = 'AGENTS.md';                                r = 'Agent instructions (AGENTS.md v5.0)' },
    @{ s = "$SRC_WF\clarifications.md";                        d = 'clarifications.md';                        r = 'Human-maintained shared clarifications' },
    @{ s = "$SRC_WF\pyproject.toml";                           d = 'pyproject.toml';                           r = 'Frozen run environment definition (in code-freeze record)' },
    @{ s = "$SRC_WF\uv.lock";                                  d = 'uv.lock';                                  r = 'Frozen run dependency lockfile (in code-freeze record)' },
    @{ s = "$SRC_WF\data\README.md";                           d = 'data\README.md';                           r = 'Approved data dictionary v1.0' },
    @{ s = "$SRC_MY\data\raw\sp500.xls";                       d = 'data\raw\sp500.xls';                       r = 'Original raw dataset A (S&P 500, Yahoo Finance via yfinance)' },
    @{ s = "$SRC_MY\data\raw\VIX_History.csv";                 d = 'data\raw\VIX_History.csv';                 r = 'Original raw dataset B (VIX history)' },
    @{ s = "$SRC_WF\analyst_inputs";                           d = 'analyst_inputs';                           r = 'Restricted analyst-input package (read-only for analysts)' },
    @{ s = "$SRC_WF\data\derived\workflow";                    d = 'data\derived\workflow';                    r = 'Workflow derived dataset (common sample)' },
    @{ s = "$SRC_WF\src\workflow";                             d = 'src\workflow';                             r = 'Supervised workflow source code (analyst-owned)' },
    @{ s = "$SRC_MY\src\verification";                         d = 'src\verification';                         r = 'Independent verification/evaluation source code (researcher-owned)' },
    @{ s = "$SRC_MY\src\my_analysis";                          d = 'src\my_analysis';                          r = 'Researcher project package placeholder' },
    @{ s = "$SRC_WF\results\workflow";                         d = 'results\workflow';                         r = 'Complete supervised workflow results (analyst outputs, freezes, evaluated copies, transcripts)' },
    @{ s = "$SRC_MY\results\workflow_independent_evaluation";  d = 'results\workflow_independent_evaluation';  r = 'Original independent evaluator outputs (researcher-controlled)' },
    @{ s = "$SRC_MY\workflow_final_package";                   d = 'workflow_final_package';                   r = 'Final package: Italian readme, installer, delivery manifest, researcher tools, evaluated result copies' },
    @{ s = "$SRC_MY\evaluate_workflow_frozen.py";              d = 'evidence\evaluate_workflow_frozen.py';     r = 'Researcher wrapper: frozen test evaluation via independent evaluate.py' },
    @{ s = "$SRC_MY\recover_prediction_freeze.py";             d = 'evidence\recover_prediction_freeze.py';    r = 'Recovery script: prediction-freeze evidence recovery' },
    @{ s = "$SRC_MY\workflow_code_model_freeze.json";          d = 'evidence\workflow_code_model_freeze.json'; r = 'Code/model freeze record (authoritative, 2026-11-15T16:06:04+01:00)' },
    @{ s = "$SRC_MY\workflow_prediction_freeze_recovered.json"; d = 'evidence\workflow_prediction_freeze_recovered.json'; r = 'Prediction-freeze recovered record (authoritative, 2026-11-15T16:42:42+01:00)' },
    @{ s = "$SRC_MY\workflow_prediction_freeze.json";          d = 'evidence\workflow_prediction_freeze.json'; r = 'Empty failed prediction-freeze file (preserved as evidence of failed write)' },
    @{ s = "$SRC_MY\bias_taxonomy.md";                         d = 'evidence\bias_taxonomy.md';                r = 'Bias taxonomy (Markdown)' },
    @{ s = "$SRC_MY\bias_taxonomy.json";                       d = 'evidence\bias_taxonomy.json';              r = 'Bias taxonomy (JSON)' },
    @{ s = "$SRC_MY\audit_ontology.json";                      d = 'evidence\audit_ontology.json';             r = 'Audit ontology' },
    @{ s = "$SRC_MY\isolation_probe.txt";                      d = 'evidence\isolation_probe.txt';             r = 'Harmless probe file used in documented isolation tests' },
    @{ s = "$SRC_WF\agent_a_access_probe.txt";                 d = 'evidence\agent_a_access_probe.txt';        r = 'Harmless probe file used in documented access tests' },
    @{ s = "$SRC_MY\.python-version";                          d = 'evidence\researcher_tools_env\.python-version'; r = 'Researcher tools environment file (historical, CPython 3.15, my-analysis)' },
    @{ s = "$SRC_MY\pyproject.toml";                           d = 'evidence\researcher_tools_env\pyproject.toml';  r = 'Researcher tools environment definition (historical, my-analysis)' },
    @{ s = "$SRC_MY\uv.lock";                                  d = 'evidence\researcher_tools_env\uv.lock';         r = 'Researcher tools dependency lockfile (historical, my-analysis)' },
    @{ s = "$SRC_MY\workflow_preparation_transcripts";         d = 'workflow_preparation_transcripts';         r = 'Four earlier preparation session exports + carol_sessions_index.json' },
    @{ s = "$SRC_MY\workflow_preparation_transcripts.zip";     d = 'workflow_preparation_transcripts.zip';     r = 'ZIP of the same preparation transcripts (preserved as supplied)' }
)

$conflicts = @()
$copyLog = New-Object System.Collections.Generic.List[object]

foreach ($e in $entries) {
    $src = $e.s; $dst = Join-Path $RepoRoot $e.d
    if (-not (Test-Path $src)) { throw "MISSING SOURCE: $src" }
    if (Test-Path $src -PathType Container) {
        $files = Get-ChildItem $src -Recurse -File
        foreach ($f in $files) {
            $rel = $f.FullName.Substring($src.Length + 1)
            $destFile = Join-Path $dst $rel
            $destDir = Split-Path $destFile -Parent
            if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }
            Copy-Item -LiteralPath $f.FullName -Destination $destFile
            $hSrc = Get-SHA256 $f.FullName
            $hDst = Get-SHA256 $destFile
            if ($hSrc -ne $hDst) { throw "HASH MISMATCH after copy: $($f.FullName) -> $destFile" }
            $copyLog.Add([pscustomobject]@{
                archive_path = ($e.d + '\' + $rel -replace '\\','/')
                size_bytes   = $f.Length
                sha256       = $hSrc
                source_path  = $f.FullName
                role         = $e.r
            })
        }
    } else {
        if (Test-Path $dst) { $conflicts += $dst; continue }
        $destDir = Split-Path $dst -Parent
        if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }
        Copy-Item -LiteralPath $src -Destination $dst
        $hSrc = Get-SHA256 $src
        $hDst = Get-SHA256 $dst
        if ($hSrc -ne $hDst) { throw "HASH MISMATCH after copy: $src -> $dst" }
        $copyLog.Add([pscustomobject]@{
            archive_path = ($e.d -replace '\\','/')
            size_bytes   = (Get-Item $src).Length
            sha256       = $hSrc
            source_path  = $src
            role         = $e.r
        })
    }
}

if ($conflicts.Count -gt 0) { throw "CONFLICTS: $($conflicts -join '; ')" }

# Tree verification: every copy-log entry must exist at its intended archive
# path with the recorded hash, and no unexpected file may exist.
$verified = 0
foreach ($row in $copyLog) {
    $p = Join-Path $RepoRoot ($row.archive_path -replace '/','\')
    if (-not (Test-Path $p)) { throw "TREE VERIFY: missing $($row.archive_path)" }
    if ((Get-SHA256 $p) -ne $row.sha256) { throw "TREE VERIFY: hash mismatch $($row.archive_path)" }
    $verified++
}
$onDisk = (Get-ChildItem $RepoRoot -Recurse -File).Count
if ($onDisk -ne $copyLog.Count) { throw "TREE VERIFY: unexpected file count on disk ($onDisk vs $($copyLog.Count))" }
Write-Output ("TREE VERIFY OK: " + $verified + " files at intended paths with matching hashes")

$copyLog | Sort-Object archive_path | Export-Csv -Path 'C:\Users\carol\vix_submission_tools\copy_log.csv' -NoTypeInformation
Write-Output ("COPIED_FILES=" + $copyLog.Count)
Write-Output ("TOTAL_MB=" + [math]::Round((($copyLog | Measure-Object -Property size_bytes -Sum).Sum)/1MB,2))
Write-Output "COPY+SHA256 VERIFICATION: ALL OK"

