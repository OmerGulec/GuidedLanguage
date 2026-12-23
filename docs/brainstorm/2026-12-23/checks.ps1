# Runs the checks of CLAUDE.md side by side with the stick's own tools, the tests in five parts. Prints the end of each and its exit code.
$project = (Resolve-Path "$PSScriptRoot\..\..\..").Path
$tools = (Resolve-Path "$project\..\..\Tools").Path
$env:PYTHONUTF8 = '1'
$env:PATH = "$tools\Node;$tools\uv;$env:PATH"

# The simulator's tests take longest, so they get a part of their own.
$slow, $rest = (Get-ChildItem "$project\server\tests" -Recurse -Filter 'test_*.py').Where({ $_.Name -eq 'test_simulator.py' }, 'Split')
$parts = @(@(), @(), @(), @(), @($slow.FullName))
for ($n = 0; $n -lt $rest.Count; $n++) { $parts[$n % 4] += $rest[$n].FullName }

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
