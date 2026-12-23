# Runs the checks of CLAUDE.md side by side with the stick's own tools, the tests in five parts. Prints the end of each and its exit code.
$project = (Resolve-Path "$PSScriptRoot\..\..\..").Path
$tools = (Resolve-Path "$project\..\..\Tools").Path
$env:PYTHONUTF8 = '1'
$env:PATH = "$tools\Node;$tools\uv;$env:PATH"

$tests = @(Get-ChildItem "$project\server\tests" -Recurse -Filter 'test_*.py' | ForEach-Object { $_.FullName })
$parts = @(@(), @(), @(), @(), @())
for ($n = 0; $n -lt $tests.Count; $n++) { $parts[$n % $parts.Count] += $tests[$n] }

$check = {
    param($server, $line, $files)
    Set-Location $server
    $out = & uv.exe run --offline @line @files
    [pscustomobject]@{ Name = ($line -join ' '); Exit = $LASTEXITCODE; Out = $out }
}
$server = "$project\server"
$jobs = @()
$jobs += Start-Job $check -ArgumentList $server, @('ruff', 'check', '.'), @()
$jobs += Start-Job $check -ArgumentList $server, @('ruff', 'format', '--check', '.'), @()
$jobs += Start-Job $check -ArgumentList $server, @('pyright'), @()
$jobs += Start-Job $check -ArgumentList $server, @('lint-imports'), @()
foreach ($part in $parts) { $jobs += Start-Job $check -ArgumentList $server, @('python', '-X', 'warn_default_encoding', '-m', 'pytest', '-q'), $part }

$null = $jobs | Wait-Job -Timeout 540
foreach ($job in $jobs) {
    $result = Receive-Job $job
    "--- $($result.Name) -> exit $($result.Exit)"
    $result.Out | Select-Object -Last 3
}
$jobs | Remove-Job -Force
