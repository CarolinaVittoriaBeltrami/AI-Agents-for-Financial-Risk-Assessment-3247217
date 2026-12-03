$ver = "C:\Users\carol\my-analysis\results\verification\agent_a_prefreeze_20261117_163107"
$pre = Import-Csv (Join-Path $ver "pre_correction_hashes.csv")
$post = Import-Csv (Join-Path $ver "post_maintenance_hashes.csv")
$preH = @{}
foreach ($r in $pre) { $preH[$r.relative_path] = $r.sha256 }
$postH = @{}
foreach ($r in $post) { $postH[$r.relative_path] = $r.sha256 }
$names = @("fit_and_predict.py", "audit_and_build.py", "develop_models.py", "model_lib.py")
$rows = foreach ($n in $names) {
  $rel = "src\agent_a\" + $n
  [pscustomobject]@{
    script = $rel
    sha256_before = $preH[$rel]
    sha256_after = $postH[$rel]
    changed = $(if ($preH[$rel] -ne $postH[$rel]) { "YES" } else { "NO" })
  }
}
$rows | Export-Csv -NoTypeInformation (Join-Path $ver "script_hashes_before_after.csv")
$rows | Format-Table -AutoSize | Out-String -Width 260
