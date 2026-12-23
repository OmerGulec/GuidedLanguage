param([string[]]$files)
# show.ps1 to.quote,tte.quote: prints lessons without header, blank lines and further reading. About three fit in one tool result.
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$grammar = (Resolve-Path "$PSScriptRoot\..\..\..\content\ja\grammar").Path
foreach ($f in $files) {
    "=== $f"
    [IO.File]::ReadAllText("$grammar\$f.md", [Text.Encoding]::UTF8) -replace '(?s)^\+\+\+.*?\+\+\+\r?\n', '' -replace '(?s)## Further reading.*', '' -replace '(\r?\n){2,}', "`n"
}
