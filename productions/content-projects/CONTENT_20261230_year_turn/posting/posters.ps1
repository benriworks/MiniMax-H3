# PowerShell 7, Windows, System.Drawing. Layout only: source PNGs are read-only.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Media,
    [ValidatePattern('^v[0-9]{3}$')][string]$Version='v002',
    [ValidatePattern('^v[0-9]{3}$')][string]$FrameVersion='v001',
    [ValidatePattern('^proof-[0-9]{2}$')][string]$Proof
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
Add-Type -AssemblyName System.Drawing
$root = (Resolve-Path -LiteralPath $Media).Path
$source = Join-Path $root 'Source/v001'
$frames = Join-Path $root "Frames/$FrameVersion"
$folder = Join-Path $root "Exports/$Version"
if ($Proof) { $frames = Join-Path $frames $Proof; $folder = $frames }
foreach ($dir in @($frames,$folder)) {
    if (!(Test-Path -LiteralPath $dir)) { [void][IO.Directory]::CreateDirectory($dir) }
}
$editions = @('night','morning','full')
$paths = @($editions | ForEach-Object { Join-Path $folder "$_-thumbnail.jpg" })
$sheet = Join-Path $frames 'thumbs.jpg'
foreach ($name in ($paths + @($sheet))) {
    if (Test-Path -LiteralPath $name) { throw "Use another output version. Already present: $name" }
}
$duo = Get-Content -LiteralPath "$PSScriptRoot/../studio/duo-v001.json" -Raw -Encoding utf8 | ConvertFrom-Json
foreach($item in $duo.visual_references) {
    $digest = (Get-FileHash -LiteralPath (Join-Path $root $item.path) -Algorithm SHA256).Hash
    if ($digest -ne $item.sha256) { throw "Artwork differs from reference: $($item.path)" }
}
$mincho = [Drawing.FontFamily]::new('Yu Mincho Demibold')
$roman = [Drawing.FontFamily]::new('Garamond')
$format = [Drawing.StringFormat]::GenericTypographic
$night = [Drawing.Image]::FromFile((Join-Path $source 'night.png'))
$day = [Drawing.Image]::FromFile((Join-Path $source 'morning.png'))
$encoder = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
$settings = [Drawing.Imaging.EncoderParameters]::new(1)
$settings.Param[0] = [Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]95)

function Write-PosterJpeg([Drawing.Bitmap]$bitmap, [string]$dest) {
    $stream = [IO.File]::Open($dest,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write)
    try { $bitmap.Save($stream,$encoder,$settings) } finally { $stream.Dispose() }
}
function New-PosterGraphics([Drawing.Bitmap]$bitmap) {
    $ctx = [Drawing.Graphics]::FromImage($bitmap)
    $ctx.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $ctx.PixelOffsetMode = [Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    $ctx.SmoothingMode = [Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $ctx.TextRenderingHint = [Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    return $ctx
}
function New-PosterInk([string]$hex) { return [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($hex)) }
function Add-PosterLine([string]$text, [int]$size, [float]$y, [float]$tracking, [Drawing.Brush]$ink, [float]$x=540, [switch]$Numeric) {
    $glyphs = [Drawing.Drawing2D.GraphicsPath]::new()
    try {
        $offset = 0.0
        foreach ($ch in $text.ToCharArray()) {
            $pt = [Drawing.PointF]::new([float]$offset,0)
            if ($Numeric) {
                $glyphs.AddString([string]$ch,$roman,1,$size,$pt,$format)
                $factor = if ($ch -eq '.') {0.29} else {0.51}
            } else {
                $glyphs.AddString([string]$ch,$mincho,0,$size,$pt,$format)
                $factor = if ('、。'.Contains([string]$ch)) {0.58} else {1.0}
            }
            $offset += $factor*$size + $tracking
        }
        $box = $glyphs.GetBounds()
        $dx = $x - ($box.X + $box.Width/2)
        $dy = $y - ($box.Y + $box.Height/2)
        if ($box.Width -gt 965 -or $box.Top+$dy -lt 25 -or $box.Bottom+$dy -gt 460) {
            throw "Line outside safe header: $text"
        }
        $state = $g.Save()
        $g.TranslateTransform($dx,$dy)
        $g.FillPath($ink,$glyphs)
        $g.Restore($state)
    } finally { $glyphs.Dispose() }
}
function Add-PosterDate([string]$date, [int]$y, [Drawing.Brush]$ink) {
    $pen = [Drawing.Pen]::new($ink,1.6)
    try {
        $g.DrawLine($pen,242,$y,378,$y)
        $g.DrawLine($pen,702,$y,838,$y)
        Add-PosterLine $date 43 $y 5 $ink -Numeric
    } finally { $pen.Dispose() }
}
function Add-PosterHalf([bool]$left, [Drawing.Brush]$titleInk, [Drawing.Brush]$smallInk) {
    $state = $g.Save()
    $leftX = if ($left) {0} else {540}
    $g.SetClip([Drawing.Rectangle]::new($leftX,0,540,1920))
    if ($left) {
        $g.DrawImage($night,[Drawing.Rectangle]::new(0,0,1080,1920))
        Add-PosterLine '2026' 46 72 6 $smallInk 361 -Numeric
    } else {
        # The tea bowl in the morning artwork sits 46 source pixels higher.
        # Offset the panel by that amount at the same scale as the night.
        # Use normal mirrored bleed outside the upper edge (only blue sky).
        $bleed = [Drawing.Imaging.ImageAttributes]::new()
        try {
            $bleed.SetWrapMode([Drawing.Drawing2D.WrapMode]::TileFlipXY)
            $g.DrawImage($day,[Drawing.Rectangle]::new(0,0,1080,1920),0,-46,$day.Width,$day.Height,[Drawing.GraphicsUnit]::Pixel,$bleed)
        } finally { $bleed.Dispose() }
        Add-PosterLine '2027' 46 72 6 $smallInk 719 -Numeric
    }
    $pen = [Drawing.Pen]::new($smallInk,2.2)
    try {
        $g.DrawLine($pen,451,72,523,72)
        $g.DrawLine($pen,557,72,629,72)
        $g.FillEllipse($smallInk,527,59,26,26)
    } finally { $pen.Dispose() }
    Add-PosterLine $lines[0] 134 192 11 $titleInk
    Add-PosterLine $lines[1] 67 319 5 $titleInk
    $g.Restore($state)
}
$cream = New-PosterInk '#FFF4DA'
$gold = New-PosterInk '#F7C88A'
$navy = New-PosterInk '#19233F'
$rust = New-PosterInk '#72311E'
try {
    for ($i=0; $i -lt $editions.Length; $i++) {
        $key = $editions[$i]
        $lines = @(Get-Content -Encoding utf8 -LiteralPath (Join-Path $PSScriptRoot "$key-thumbnail.txt"))
        if ($lines.Length -ne 2) { throw "Expected two title lines: $key" }
        $image = [Drawing.Bitmap]::new(1080,1920,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
        $g = New-PosterGraphics $image
        try {
            switch ($key) {
                'night' {
                    $g.DrawImage($night,[Drawing.Rectangle]::new(0,0,1080,1920))
                    Add-PosterDate '2026.12.31' 91 $gold
                    Add-PosterLine $lines[0] 105 216 5 $cream
                    Add-PosterLine $lines[1] 105 363 5 $cream
                }
                'morning' {
                    $g.DrawImage($day,[Drawing.Rectangle]::new(0,0,1080,1920))
                    Add-PosterDate '2027.01.01' 55 $rust
                    Add-PosterLine $lines[0] 87 146 6 $navy
                    Add-PosterLine $lines[1] 113 263 6 $navy
                }
                'full' {
                    Add-PosterHalf $true $cream $gold
                    Add-PosterHalf $false $navy $rust
                }
            }
            Write-PosterJpeg $image $paths[$i]
        } finally { $g.Dispose(); $image.Dispose() }
    }
    # Read back the actual compressed posters, not the sources, for review.
    $strip = [Drawing.Bitmap]::new(1036,608,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
    $ctx = New-PosterGraphics $strip
    try {
        $ctx.Clear([Drawing.ColorTranslator]::FromHtml('#151920'))
        for ($i=0; $i -lt $editions.Length; $i++) {
            $poster = [Drawing.Image]::FromFile($paths[$i])
            try {
                if ($poster.Width -ne 1080 -or $poster.Height -ne 1920) { throw 'Incorrect JPEG dimensions' }
                $ctx.DrawImage($poster,[Drawing.Rectangle]::new((16+340*$i),16,324,576))
            } finally { $poster.Dispose() }
        }
        Write-PosterJpeg $strip $sheet
    } finally { $ctx.Dispose(); $strip.Dispose() }
} finally {
    foreach ($resource in @($night,$day,$mincho,$roman,$format,$settings,$cream,$gold,$navy,$rust)) {
        $resource.Dispose()
    }
}
foreach ($name in ($paths + @($sheet))) {
    Get-Item -LiteralPath $name | Select-Object FullName,Length
}
