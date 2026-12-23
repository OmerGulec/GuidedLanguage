param([string[]]$files, [string]$before, [switch]$save)
# changes.ps1 yori,hodo -before FOLDER -save: copies the lessons to FOLDER, before the checker corrects them.
# changes.ps1 yori,hodo -before FOLDER: prints only what has changed in them since. About three lessons fit in one tool result.
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$grammar = (Resolve-Path "$PSScriptRoot\..\..\..\content\ja\grammar").Path
$git = (Resolve-Path "$PSScriptRoot\..\..\..\..\..\Tools\Git\cmd\git.exe").Path
if ($save) {
    $null = New-Item -ItemType Directory -Force $before
    foreach ($f in $files) { Copy-Item "$grammar\$f.md" "$before\$f.md" }
    "saved $($files.Count)"
    exit 0
}
foreach ($f in $files) {
    "=== $f"
    & $git diff --no-index -U1 --no-color --ignore-blank-lines "$before\$f.md" "$grammar\$f.md" |
        Where-Object { $_ -notmatch '^(diff|index|---|\+\+\+) ' -and $_.Trim(' ', '+', '-') -ne '' } |
        ForEach-Object { $_ -replace '^@@.*@@.*$', '@@' }
}
exit 0  # git diff says 1 when files differ
