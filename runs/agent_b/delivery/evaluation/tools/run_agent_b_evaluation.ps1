# Researcher-controlled independent evaluation. Does not train or generate probabilities.
param(
    [string]$FreezeRoot = 'C:\Users\carol\my-analysis\results\verification\agent_b_freeze_20261119_185725_337',
    [string]$ResearchRoot = 'C:\Users\carol\my-analysis'
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2.0
$utf8 = New-Object System.Text.UTF8Encoding($false)
function Save-Json([string]$Path, $Value) {
    [System.IO.File]::WriteAllText($Path, ($Value | ConvertTo-Json -Depth 12), $script:utf8)
}
function Hash-File([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256 -ErrorAction Stop).Hash
}
function Assert-FrozenFiles($Manifest) {
    $checked = 0
    foreach ($entry in $Manifest.files) {
        $actual = Hash-File (Join-Path $Manifest.bundle $entry.path)
        if ($actual -ne $entry.sha256) { throw "Artefatto congelato modificato: $($entry.path)" }
        $checked++
    }
    if ($checked -ne 190) { throw 'Numero di artefatti congelati inatteso.' }
}
function Invoke-LoggedPython([string[]]$ArgVector, [string]$LogBase) {
    $quoted = foreach ($argument in $ArgVector) {
        if ($argument.Contains('"')) { throw 'Virgolette inattese in un argomento.' }
        '"' + $argument + '"'
    }
    $info = New-Object System.Diagnostics.ProcessStartInfo
    $info.FileName = $script:pythonPath
    $info.Arguments = $quoted -join ' '
    $info.WorkingDirectory = $script:bundlePath
    $info.UseShellExecute = $false
    $info.CreateNoWindow = $true
    $info.RedirectStandardOutput = $true
    $info.RedirectStandardError = $true
    $info.StandardOutputEncoding = $script:utf8
    $info.StandardErrorEncoding = $script:utf8
    $info.EnvironmentVariables['PYTHONDONTWRITEBYTECODE'] = '1'
    $info.EnvironmentVariables['PYTHONIOENCODING'] = 'utf-8'
    $info.EnvironmentVariables['MPLCONFIGDIR'] = $script:plotCache
    $startedAt = Get-Date -Format o
    Save-Json ($LogBase + '.command.json') ([ordered]@{
        executable = $info.FileName; arguments = $ArgVector
        working_directory = $info.WorkingDirectory; started_at = $startedAt
    })
    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $info
    try {
        if (-not $process.Start()) { throw 'Avvio Python non riuscito.' }
        $stdoutTask = $process.StandardOutput.ReadToEndAsync()
        $stderrTask = $process.StandardError.ReadToEndAsync()
        $process.WaitForExit()
        $stdout = $stdoutTask.GetAwaiter().GetResult()
        $stderr = $stderrTask.GetAwaiter().GetResult()
        $exitCode = $process.ExitCode
        [System.IO.File]::WriteAllText(($LogBase + '.stdout.txt'), $stdout, $script:utf8)
        [System.IO.File]::WriteAllText(($LogBase + '.stderr.txt'), $stderr, $script:utf8)
        Save-Json ($LogBase + '.exit.json') ([ordered]@{
            started_at = $startedAt; ended_at = (Get-Date -Format o); exit_code = $exitCode
        })
        if ($exitCode -ne 0) {
            if ($stderr) { Write-Host $stderr }
            if ($stdout) { Write-Host $stdout }
            throw "Python terminato con codice $exitCode. Log: $LogBase"
        }
        return $stdout
    }
    finally { $process.Dispose() }
}

function Copy-VerifiedFile([string]$Source, [string]$Destination) {
    New-Item -ItemType Directory -Path (Split-Path -Parent $Destination) -Force | Out-Null
    $digest = Hash-File $Source
    [System.IO.File]::Copy($Source, $Destination, $false)
    if ((Hash-File $Destination) -ne $digest) { throw "Copia non identica: $Source" }
}
if ((whoami) -ne 'BELTRAMICV\carol') { throw 'Eseguire con account BELTRAMICV\carol.' }
$kitManifest = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'kit_manifest.json') -Raw | ConvertFrom-Json
foreach ($entry in $kitManifest.files) {
    if ((Hash-File (Join-Path $PSScriptRoot $entry.name)) -ne $entry.sha256) { throw "File del kit modificato: $($entry.name)" }
}
$freezeManifestPath = Join-Path $FreezeRoot 'freeze_manifest.json'
$freezeHash = Hash-File $freezeManifestPath
if ($freezeHash -ne 'C19D4600298B4FE3ED80CC3582A4A0EFC4009D70D649D2CF4D477F739441E7D8') {
    throw 'Manifest diverso dal freeze revisionato.'
}
$freezeRecord = Get-Content -LiteralPath $freezeManifestPath -Raw | ConvertFrom-Json
Assert-FrozenFiles $freezeRecord
$pythonPath = [string]$freezeRecord.python_interpreter
$bundlePath = $ResearchRoot
$predictionRecordPath = Join-Path $FreezeRoot 'frozen_predictions\prediction_run_record.json'
$predictionHash = Hash-File $predictionRecordPath
if ($predictionHash -ne '01C702F20FD9DAADA3E6BE4BA393E8592F77E09EF3166995B5D6B4028EAFA30B') {
    throw 'Registro delle predizioni diverso da quello revisionato.'
}
$predictionRecord = Get-Content -LiteralPath $predictionRecordPath -Raw | ConvertFrom-Json
if ($predictionRecord.status -ne 'PREDICTIONS_FROZEN_AND_FORMAT_VALIDATED' -or @($predictionRecord.results).Count -ne 3) {
    throw 'Predizioni non pronte per la valutazione.'
}
$releaseRecordPath = Join-Path $FreezeRoot 'controlled_test_inputs\release_record.json'
if ((Hash-File $releaseRecordPath) -ne $predictionRecord.release_record_sha256 -or
    (Hash-File $predictionRecord.features) -ne $predictionRecord.features_sha256) {
    throw 'Registro di rilascio o feature modificati.'
}
foreach ($item in $predictionRecord.results) {
    if ((Hash-File $item.predictions) -ne $item.predictions_sha256 -or (Hash-File $item.risk_bins) -ne $item.risk_bins_sha256) {
        throw "Predizioni modificate: $($item.name)"
    }
}
$engineSource = Join-Path $ResearchRoot 'src\verification\evaluate.py'
$validatorSource = Join-Path $ResearchRoot 'src\verification\validate_predictions.py'
if ((Hash-File $engineSource) -ne '253CAC6975FA9DA9FADA93E782A717229D4E14B9DEF1D7F78CAE2887FF93380A' -or
    (Hash-File $validatorSource) -ne 'B13D98E7079CE8A9C313618360A9776C3C8EC92FC1FF7606E2935F0EE7CE7E32') {
    throw 'Motore o validatore diversi dalle versioni revisionate.'
}
$sp500Path = Join-Path $ResearchRoot 'data\raw\sp500.xls'
$vixPath = Join-Path $ResearchRoot 'data\raw\VIX_History.csv'
$sp500Hash = Hash-File $sp500Path
$vixHash = Hash-File $vixPath
if ($sp500Hash -ne 'CDF569FF50B57F31A5EA15EB14C0447452953D63C9BD4C21B215D652E5F58958' -or
    $vixHash -ne '89D2C4F6015903FA1C86F0ACE7D37393D2EB9FD037183688EB35BDEB25B2F0B7') {
    throw 'Dati originali diversi da quelli del manifest di preparazione.'
}

$stamp = Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$evaluationRoot = Join-Path $ResearchRoot ('results\verification\agent_b_evaluation_' + $stamp)
if (Test-Path -LiteralPath $evaluationRoot) { throw 'Destinazione di valutazione gia presente.' }
New-Item -ItemType Directory -Path $evaluationRoot | Out-Null
$logsPath = Join-Path $evaluationRoot 'logs'
New-Item -ItemType Directory -Path $logsPath | Out-Null
$plotCache = Join-Path $evaluationRoot 'matplotlib_cache'
$toolsPath = Join-Path $evaluationRoot 'tools'
$adapterPath = Join-Path $toolsPath 'evaluate_agent_b.py'
Copy-VerifiedFile (Join-Path $PSScriptRoot 'evaluate_agent_b.py') $adapterPath
Copy-VerifiedFile $engineSource (Join-Path $toolsPath 'engine\evaluate.py')
Copy-VerifiedFile $validatorSource (Join-Path $toolsPath 'engine\validate_predictions.py')
foreach ($name in @('run_agent_b_evaluation.ps1', 'kit_manifest.json', 'verification_summary.json', 'README.txt')) {
    Copy-VerifiedFile (Join-Path $PSScriptRoot $name) (Join-Path $toolsPath $name)
}
Copy-VerifiedFile $freezeManifestPath (Join-Path $evaluationRoot 'provenance\freeze_manifest.json')
Copy-VerifiedFile $releaseRecordPath (Join-Path $evaluationRoot 'provenance\release_record.json')
Copy-VerifiedFile $predictionRecordPath (Join-Path $evaluationRoot 'provenance\prediction_run_record.json')
$watchedSources = [ordered]@{}
foreach ($path in @($freezeManifestPath, $predictionRecordPath, $releaseRecordPath,
    $predictionRecord.features, $engineSource, $validatorSource, $sp500Path, $vixPath)) {
    $watchedSources[$path] = Hash-File $path
}
$runRecordPath = Join-Path $evaluationRoot 'evaluation_run_record.json'
$runRecord = [ordered]@{
    run_id = 'agent_b'; status = 'STARTED'; started_at = (Get-Date -Format o)
    researcher = (whoami); freeze_record_sha256 = $freezeHash; prediction_record_sha256 = $predictionHash
    python_interpreter = $pythonPath; original_input_hashes = $watchedSources
    primary_threshold = '-0.02'; bootstrap_block = 20; bootstrap_draws = 2000; seed = 20595
    exploratory_blocks = @(10, 40); stage = 'independent evaluation; no fitting or selection'
    results = @()
}
Save-Json $runRecordPath $runRecord
try {
    $runtimeCode = @'
import json, platform, importlib.metadata as m
names = ('numpy','pandas','scikit-learn','matplotlib','statsmodels','scipy','joblib')
print(json.dumps({'python':platform.python_version(),'packages':{name:m.version(name) for name in names}}))
'@
    $runtimeText = Invoke-LoggedPython -ArgVector @('-B', '-c', $runtimeCode) -LogBase (Join-Path $logsPath 'runtime')
    $actualRuntime = $runtimeText | ConvertFrom-Json
    if ($actualRuntime.python -ne $freezeRecord.runtime.python) { throw 'Versione Python diversa dal freeze.' }
    foreach ($package in $freezeRecord.runtime.packages.PSObject.Properties) {
        if ($actualRuntime.packages.PSObject.Properties[$package.Name].Value -ne $package.Value) {
            throw "Versione diversa dal freeze: $($package.Name)"
        }
    }
    $runRecord['runtime'] = $actualRuntime
    Save-Json $runRecordPath $runRecord
    # Snapshot every probability file and frozen diagnostic choice BEFORE outcomes are read.
    foreach ($item in $predictionRecord.results) {
        $inputDir = Join-Path $evaluationRoot ('inputs\' + $item.name)
        $sourceDir = Join-Path $freezeRecord.bundle 'results\agent_b'
        if ($item.name -ne 'primary') { $sourceDir = Join-Path $sourceDir ('thresholds\' + $item.name) }
        Copy-VerifiedFile $item.predictions (Join-Path $inputDir 'predictions_frozen.csv')
        Copy-VerifiedFile $item.risk_bins (Join-Path $inputDir 'risk_bin_assignments_frozen.csv')
        foreach ($name in @('pipeline_config.json', 'risk_bins_frozen.json', 'alert_threshold_frozen.json', 'validation_predictions.csv')) {
            Copy-VerifiedFile (Join-Path $sourceDir $name) (Join-Path $inputDir $name)
        }
    }
    foreach ($item in $predictionRecord.results) {
        Write-Output "Valutazione indipendente: $($item.name), soglia $($item.threshold)..."
        $inputDir = Join-Path $evaluationRoot ('inputs\' + $item.name)
        $outputDir = Join-Path $evaluationRoot $item.name
        $argumentVector = @('-B', $adapterPath, '--engine', (Join-Path $toolsPath 'engine\evaluate.py'),
            '--frozen', (Join-Path $inputDir 'predictions_frozen.csv'), '--sha256', $item.predictions_sha256,
            '--assignments', (Join-Path $inputDir 'risk_bin_assignments_frozen.csv'),
            '--config', (Join-Path $inputDir 'pipeline_config.json'), '--risk-bins', (Join-Path $inputDir 'risk_bins_frozen.json'),
            '--alerts', (Join-Path $inputDir 'alert_threshold_frozen.json'),
            '--validation-predictions', (Join-Path $inputDir 'validation_predictions.csv'),
            '--threshold', $item.threshold, '--sp500', $sp500Path, '--vix', $vixPath, '--output', $outputDir)
        $stdout = Invoke-LoggedPython -ArgVector $argumentVector -LogBase (Join-Path $logsPath $item.name)
        Write-Output $stdout.Trim()
        $summary = Get-Content -LiteralPath (Join-Path $outputDir 'evaluation_manifest.json') -Raw | ConvertFrom-Json
        $runRecord.results += [ordered]@{
            name = $item.name; threshold = $item.threshold; output = $outputDir
            predictions_sha256 = $item.predictions_sha256; n_test = $summary.n_test; events = $summary.test_events
            strong_support_under_same_criterion = $summary.strong_H1_support
            role = $(if ($item.name -eq 'primary') { 'primary confirmatory' } else { 'pre-specified robustness diagnostic' })
        }
        Save-Json $runRecordPath $runRecord
    }
    Assert-FrozenFiles $freezeRecord
    foreach ($path in $watchedSources.Keys) {
        if ((Hash-File $path) -ne $watchedSources[$path]) { throw "Sorgente modificata: $path" }
    }
    foreach ($item in $predictionRecord.results) {
        if ((Hash-File $item.predictions) -ne $item.predictions_sha256 -or (Hash-File $item.risk_bins) -ne $item.risk_bins_sha256) {
            throw "Probabilita o gruppi congelati modificati: $($item.name)"
        }
    }
    $runRecord['status'] = 'INDEPENDENT_EVALUATION_COMPLETE'
    $runRecord['completed_at'] = Get-Date -Format o
    $runRecord['frozen_artifacts_unchanged'] = 190
    Save-Json $runRecordPath $runRecord
    $inventory = @(Get-ChildItem -LiteralPath $evaluationRoot -File -Recurse |
        Where-Object { $_.FullName -notlike ($plotCache + '\*') } |
        ForEach-Object { [pscustomobject]@{
            path = $_.FullName.Substring($evaluationRoot.Length).TrimStart([char[]]'\/')
            sha256 = (Hash-File $_.FullName); bytes = $_.Length
        } })
    $inventory | Export-Csv -LiteralPath (Join-Path $evaluationRoot 'evaluation_inventory.csv') -NoTypeInformation -Encoding UTF8
    $recordHash = Hash-File $runRecordPath
    [System.IO.File]::WriteAllText((Join-Path $evaluationRoot 'evaluation_run_record.sha256.txt'),
        ($recordHash + '  evaluation_run_record.json' + [Environment]::NewLine), $utf8)
    (Get-Item -LiteralPath $runRecordPath).IsReadOnly = $true
    $reviewZip = $evaluationRoot + '_review.zip'
    $archiveEntries = @(Get-ChildItem -LiteralPath $evaluationRoot | Where-Object { $_.Name -ne 'matplotlib_cache' } | ForEach-Object { $_.FullName })
    Compress-Archive -LiteralPath $archiveEntries -DestinationPath $reviewZip -CompressionLevel Optimal
    Write-Output 'VALUTAZIONE INDIPENDENTE COMPLETATA: 3/3 soglie'
    Write-Output 'Modelli e artefatti congelati: 190/190 identici'
    Write-Output "Cartella risultati: $evaluationRoot"
    Write-Output "ZIP DA CARICARE: $reviewZip"
    Write-Output "SHA256 ZIP: $(Hash-File $reviewZip)"
}
catch {
    if (-not (Get-Item -LiteralPath $runRecordPath).IsReadOnly) {
        $runRecord['status'] = 'STOPPED_WITH_ERROR'
        $runRecord['stopped_at'] = Get-Date -Format o
        $runRecord['error'] = $_.Exception.Message
        Save-Json $runRecordPath $runRecord
    }
    throw
}

