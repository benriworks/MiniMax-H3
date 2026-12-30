# Package only the MDX draft and its exact three published-layout figures.
param([Parameter(Mandatory)][string]$Media)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.IO.Compression
$slug='temae-no-yunomi'
$draft=Join-Path $PSScriptRoot "$slug.mdx"
$article=Get-Content -LiteralPath $draft -Raw -Encoding utf8
if($article -notmatch '(?m)^draft: true\s*$' -or $article -match 'TODO|[A-Za-z]:\\|https?://|_private|API_KEY'){throw 'Unexpected draft content'}
$parts=[ordered]@{}
$parts["content/articles/$slug.mdx"]=$draft
$figures=@([regex]::Matches($article,'<Figure src="(/images/articles/temae-no-yunomi/(seat\.jpg|timeline\.png|match\.jpg))" width=\{(1600)\} height=\{(\d+)\} zoom alt="[^"]+" caption="[^"]+" />'))
if ($figures.Length -ne 3){ throw 'Expected three accessible figures' }
foreach($fig in $figures){
    $path=Join-Path $Media ('Frames/v002/article/figures/'+$fig.Groups[2].Value)
    $im=[Drawing.Image]::FromFile($path)
    try {
        if($im.Width -ne [int]$fig.Groups[3].Value -or $im.Height -ne [int]$fig.Groups[4].Value){throw $path}
    } finally { $im.Dispose() }
    $parts['public'+$fig.Groups[1].Value]=$path
}
if ($parts.Count -ne 4){ throw 'Duplicate figure' }
$dest=Join-Path $Media 'Exports/v002/article.zip'
if(Test-Path -LiteralPath $dest){throw "Already present: $dest"}
$zip=[IO.Compression.ZipFile]::Open($dest,[IO.Compression.ZipArchiveMode]::Create)
try{
    foreach($item in $parts.GetEnumerator()){
        [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip,$item.Value,$item.Key,[IO.Compression.CompressionLevel]::Optimal)
    }
} finally { $zip.Dispose() }
$verify=[IO.Compression.ZipFile]::OpenRead($dest)
try{
    if($verify.Entries.Count -ne 4){throw 'Zip entry count'}
    foreach($entry in $verify.Entries){
        $stream=$entry.Open()
        try{ $sum=(Get-FileHash -InputStream $stream -Algorithm SHA256).Hash }finally{ $stream.Dispose() }
        if($sum -ne (Get-FileHash -LiteralPath $parts[$entry.FullName] -Algorithm SHA256).Hash){throw $entry.FullName}
        Write-Output "$($entry.FullName) $($entry.Length) $sum"
    }
} finally { $verify.Dispose() }
Write-Output "article.zip $((Get-Item -LiteralPath $dest).Length) $((Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash)"
