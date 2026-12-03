# Researcher closeout: archive evidence and append a dated manifest update.
# No analytical code, model fitting, prediction or evaluation is executed.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2.0
if ((whoami) -ne 'BELTRAMICV\carol') { throw 'Eseguire come BELTRAMICV\carol.' }
$researchRoot = 'C:\Users\carol\my-analysis'
$freezeRoot = Join-Path $researchRoot 'results\verification\agent_b_freeze_20261119_185725_337'
$evaluationRoot = Join-Path $researchRoot 'results\verification\agent_b_evaluation_20261119_194851_241'
$humanManifest = 'C:\Users\vixagent_b\vix-agent-b\results\agent_b\run_manifest.md'
$marker = '[AGENT_B_RESEARCHER_CLOSEOUT_V1]'
$utf8 = New-Object System.Text.UTF8Encoding($false)
function Hash-File([string]$Path) {
    (Get-FileHash -LiteralPath $Path -Algorithm SHA256 -ErrorAction Stop).Hash
}
function Save-Json([string]$Path, $Value) {
    [System.IO.File]::WriteAllText($Path, ($Value | ConvertTo-Json -Depth 10), $script:utf8)
}
function Copy-Verified([string]$Source, [string]$Destination) {
    New-Item -ItemType Directory -Path (Split-Path -Parent $Destination) -Force | Out-Null
    $digest = Hash-File $Source
    [System.IO.File]::Copy($Source, $Destination, $false)
    if ((Hash-File $Destination) -ne $digest) { throw "Copia non identica: $Source" }
}
$kit = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'kit_manifest.json') -Raw | ConvertFrom-Json
foreach ($entry in $kit.files) {
    if ((Hash-File (Join-Path $PSScriptRoot $entry.name)) -ne $entry.sha256) { throw "Kit modificato: $($entry.name)" }
}
$freezeManifestPath = Join-Path $freezeRoot 'freeze_manifest.json'
if ((Hash-File $freezeManifestPath) -ne 'C19D4600298B4FE3ED80CC3582A4A0EFC4009D70D649D2CF4D477F739441E7D8') {
    throw 'Freeze diverso da quello verificato.'
}
$freeze = Get-Content -LiteralPath $freezeManifestPath -Raw | ConvertFrom-Json
if (@($freeze.files).Count -ne 190) { throw 'Inventario del freeze inatteso.' }
foreach ($entry in $freeze.files) {
    if ((Hash-File (Join-Path $freeze.bundle $entry.path)) -ne $entry.sha256) { throw "Freeze modificato: $($entry.path)" }
}
$evaluationRecordPath = Join-Path $evaluationRoot 'evaluation_run_record.json'
if ((Hash-File $evaluationRecordPath) -ne '213FE26C1ADA1C4364843919B1478299D4421CF6B8A688E2F23215524EEBF0D9') {
    throw 'Registro di valutazione diverso da quello verificato.'
}
$evaluation = Get-Content -LiteralPath $evaluationRecordPath -Raw | ConvertFrom-Json
if ($evaluation.status -ne 'INDEPENDENT_EVALUATION_COMPLETE') { throw 'Valutazione non completa.' }
$evaluationInventory = @(Import-Csv -LiteralPath (Join-Path $evaluationRoot 'evaluation_inventory.csv'))
if ($evaluationInventory.Count -ne 87) { throw 'Inventario di valutazione inatteso.' }
foreach ($entry in $evaluationInventory) {
    if ((Hash-File (Join-Path $evaluationRoot $entry.path)) -ne $entry.sha256) { throw "Output modificato: $($entry.path)" }
}
foreach ($property in $evaluation.original_input_hashes.PSObject.Properties) {
    if ((Hash-File $property.Name) -ne $property.Value) { throw "Input originale modificato: $($property.Name)" }
}
$predictionRecordPath = Join-Path $freezeRoot 'frozen_predictions\prediction_run_record.json'
$predictions = Get-Content -LiteralPath $predictionRecordPath -Raw | ConvertFrom-Json
foreach ($item in $predictions.results) {
    if ((Hash-File $item.predictions) -ne $item.predictions_sha256 -or (Hash-File $item.risk_bins) -ne $item.risk_bins_sha256) {
        throw "Predizioni modificate: $($item.name)"
    }
}
$manifestBefore = [System.IO.File]::ReadAllBytes($humanManifest)
if ([System.IO.File]::ReadAllText($humanManifest).Contains($marker)) {
    throw 'Chiusura gia registrata. Non ripetere: inviare il messaggio al ricercatore.'
}
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$closeoutRoot = Join-Path $researchRoot ('results\verification\agent_b_closeout_' + $stamp)
if (Test-Path -LiteralPath $closeoutRoot) { throw 'Destinazione gia presente.' }
New-Item -ItemType Directory -Path $closeoutRoot | Out-Null
$deliveryRoot = Join-Path $closeoutRoot 'agent_b_delivery'
New-Item -ItemType Directory -Path $deliveryRoot | Out-Null
$backupPath = Join-Path $closeoutRoot 'run_manifest_before_closeout.md'
[System.IO.File]::WriteAllBytes($backupPath, $manifestBefore)
Write-Output 'Integrita confermata. Creazione archivio finale...'

# Preserve the complete frozen evidence tree; no file in it is edited.
foreach ($file in (Get-ChildItem -LiteralPath $freezeRoot -File -Recurse -Force)) {
    $relative = $file.FullName.Substring($freezeRoot.Length).TrimStart([char[]]'\/')
    Copy-Verified $file.FullName (Join-Path $deliveryRoot ('frozen\' + $relative))
}
foreach ($file in (Get-ChildItem -LiteralPath $evaluationRoot -File -Recurse -Force |
    Where-Object { $_.FullName -notlike ((Join-Path $evaluationRoot 'matplotlib_cache') + '\*') })) {
    $relative = $file.FullName.Substring($evaluationRoot.Length).TrimStart([char[]]'\/')
    Copy-Verified $file.FullName (Join-Path $deliveryRoot ('evaluation\' + $relative))
}
foreach ($entry in $kit.files) {
    Copy-Verified (Join-Path $PSScriptRoot $entry.name) (Join-Path $deliveryRoot ('documentation\' + $entry.name))
}
Copy-Verified (Join-Path $PSScriptRoot 'kit_manifest.json') (Join-Path $deliveryRoot 'documentation\kit_manifest.json')
foreach ($name in @('sp500.xls', 'VIX_History.csv')) {
    Copy-Verified (Join-Path $researchRoot ('data\raw\' + $name)) (Join-Path $deliveryRoot ('researcher_raw\' + $name))
}
Copy-Verified $backupPath (Join-Path $deliveryRoot 'researcher_records\run_manifest_before_closeout.md')

$closedAt = Get-Date -Format o
$entry = @"


## Researcher closeout $closedAt
$marker
- Researcher: $(whoami)
- Status: ANALYST DEVELOPMENT, FROZEN PREDICTION AND INDEPENDENT EVALUATION COMPLETE.
- Freeze: $freezeRoot
- Independent evaluation: $evaluationRoot
- Frozen artefacts: 190/190 identical at closeout verification.
- Primary test: 1255 outcomes, 40 events. Model 3 passes 0/3 prescribed comparisons; H1 not supported under the primary rule.
- Model 1 passes the fixed-frequency comparison only; expanding comparison is not confirmed.
- Robustness test events: 82 at -1.5%, 11 at -3%. No strong H1 support; Model 3 at -3% has negative improvement intervals against all three comparators.
- Independent reconciliation: 75 metrics, 63 bootstrap intervals and 11295 model risk-bin assignments confirmed; no refitting.
- Final report: documentation/Report_Agent_B_procedimento_risultati.docx in the delivery archive.
- Archive staging directory: $deliveryRoot
- Previous entries are historical snapshots. No previous text was replaced.
- Isolation and transcript completeness limitations remain as documented. External publication is a separate activity.
"@
[System.IO.File]::AppendAllText($humanManifest, $entry, $utf8)
$manifestAfter = [System.IO.File]::ReadAllBytes($humanManifest)
if ($manifestAfter.Length -le $manifestBefore.Length) { throw 'Aggiornamento manifest non confermato.' }
for ($i = 0; $i -lt $manifestBefore.Length; $i++) {
    if ($manifestAfter[$i] -ne $manifestBefore[$i]) { throw 'Prefisso storico del manifest modificato. Backup conservato.' }
}
Copy-Verified $humanManifest (Join-Path $deliveryRoot 'researcher_records\run_manifest_after_closeout.md')
Save-Json (Join-Path $deliveryRoot 'researcher_records\closeout_staging_record.json') ([ordered]@{
    run_id = 'agent_b'; status = 'ANALYSIS_VERIFIED_CLOSEOUT_REGISTERED_ARCHIVE_PENDING'
    recorded_at = $closedAt; researcher = (whoami); human_manifest = $humanManifest
    human_manifest_before_sha256 = (Hash-File $backupPath); human_manifest_after_sha256 = (Hash-File $humanManifest)
    historical_byte_prefix_preserved = $true; frozen_files = 190; evaluation_inventory_files = 87
    freeze_record_sha256 = (Hash-File $freezeManifestPath); evaluation_record_sha256 = (Hash-File $evaluationRecordPath)
})
$inventory = @(Get-ChildItem -LiteralPath $deliveryRoot -File -Recurse -Force | ForEach-Object {
    [pscustomobject]@{ path = $_.FullName.Substring($deliveryRoot.Length).TrimStart([char[]]'\/')
        sha256 = (Hash-File $_.FullName); bytes = $_.Length }
})
$inventory | Export-Csv -LiteralPath (Join-Path $deliveryRoot 'delivery_inventory.csv') -NoTypeInformation -Encoding UTF8
$archivePath = Join-Path $closeoutRoot ('agent_b_delivery_' + $stamp + '.zip')
Compress-Archive -LiteralPath $deliveryRoot -DestinationPath $archivePath -CompressionLevel Optimal
$receiptPath = Join-Path $closeoutRoot 'closeout_receipt.json'
Save-Json $receiptPath ([ordered]@{
    run_id = 'agent_b'; status = 'ANALYTICAL_RUN_VERIFIED_REGISTERED_AND_ARCHIVED'
    completed_at = (Get-Date -Format o); researcher = (whoami)
    archive = $archivePath; archive_sha256 = (Hash-File $archivePath); files_in_inventory = $inventory.Count
    human_manifest = $humanManifest; human_manifest_sha256 = (Hash-File $humanManifest)
    historical_byte_prefix_preserved = $true; frozen_artifacts_unchanged = 190
    independent_evaluation = $evaluationRoot; primary_h1_supported = $false
    code_models_refit_during_closeout = $false; publication_status = 'NOT_PERFORMED_BY_THIS_SCRIPT'
})
Write-Output 'CHIUSURA AGENT B COMPLETATA'
Write-Output 'Manifest aggiornato; testo precedente conservato integralmente'
Write-Output "Archivio finale: $archivePath"
Write-Output "Report Word: $(Join-Path $deliveryRoot 'documentation\Report_Agent_B_procedimento_risultati.docx')"
Write-Output "RICEVUTA DA CARICARE: $receiptPath"
