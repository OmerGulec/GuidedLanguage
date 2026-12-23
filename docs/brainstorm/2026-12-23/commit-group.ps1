param([int[]]$groups, [string]$message, [string[]]$files)
# commit-group.ps1 -groups 7 -message '...' -files to.quote,tte.quote: runs the checks, marks the groups done in docs/lessons.md and commits their files with it.
$r = (Resolve-Path "$PSScriptRoot\..\..\..").Path; $git = (Resolve-Path "$r\..\..\Tools\Git\cmd\git.exe").Path; $enc = New-Object Text.UTF8Encoding($false)
$out = & "$r\docs\brainstorm\2026-12-23\checks.ps1"
$bad = @($out | Where-Object { $_ -match '-> exit (?!0$)' })
if ($bad.Count -gt 0) { $out; throw 'checks failed, nothing committed' }
"checks: $(@($out -match '-> exit 0').Count) of $(@($out -match '-> exit ').Count) pass; $(($out | Select-String '(\d+) passed' | ForEach-Object { [int]$_.Matches[0].Groups[1].Value } | Measure-Object -Sum).Sum) tests"
$p = "$r\docs\lessons.md"; $t = [IO.File]::ReadAllText($p, $enc)
foreach ($n in $groups) { $t = [regex]::Replace($t, "(?m)^(\| $n \| .*?\|) \|$", { param($m) $m.Groups[1].Value + " $((Get-Date).ToString('d MMM',[Globalization.CultureInfo]::InvariantCulture))".TrimEnd() + ' |' }) }
[IO.File]::WriteAllText($p, $t, $enc)
$paths = @('docs/lessons.md') + ($files | ForEach-Object { if ($_ -like '*/*') { $_ } else { "content/ja/grammar/$_.md" } })
& $git -c safe.directory=* -C $r add -- $paths
& $git -c safe.directory=* -C $r -c user.name=Claude -c user.email=noreply@anthropic.com commit -q -m $message -- $paths
& $git -c safe.directory=* -C $r log -1 --stat --format='%h %s'
