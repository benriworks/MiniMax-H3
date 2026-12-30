# Compose diagrams from decoded 4K frames and the PCM stems used in the edit.
param([Parameter(Mandatory)][string]$Media,[ValidatePattern('^[a-z0-9-]+$')][string]$Edition='figures')
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
Add-Type -AssemblyName System.Drawing
$work=Join-Path $Media 'Frames/v002/article'
$render=Join-Path $Media 'Renders/v002'
$out=Join-Path $work $Edition
if(Test-Path -LiteralPath $out){throw "Already present: $out"}
$cuts=(Get-Content "$render/night-cut.json" -Raw -Encoding utf8|ConvertFrom-Json).cuts
$events=Get-Content "$render/night-events.json" -Raw -Encoding utf8|ConvertFrom-Json
$pause=$cuts[3]
if($pause.start -ne 18.5 -or $pause.end -ne 22.5 -or $cuts[2].start -ne 12.5){throw 'Timing changed'}
if(($events|Where-Object sound -eq N3).end -ne $pause.start -or ($events|Where-Object sound -eq N4).start -ne $pause.end){throw 'Event list changed'}
$src="$work/originals"
[void][IO.Directory]::CreateDirectory($out)
Add-Type -TypeDefinition @'
using System;
using System.IO;
public static class TeaAudio {
  public static int[] Peaks(string file) {
    byte[] raw=File.ReadAllBytes(file);
    int size=raw.Length-44;
    if(size!=42*48000*4 || BitConverter.ToInt32(raw,40)!=size ||
       BitConverter.ToInt32(raw,24)!=48000 || BitConverter.ToInt16(raw,22)!=2 ||
       BitConverter.ToInt16(raw,34)!=16 || BitConverter.ToInt16(raw,20)!=1)
        throw new InvalidDataException(file);
    int[] vals=new int[1400];
    for (int i=0;i<1400;++i) for(int j=0;j<960;++j)
        vals[i]=Math.Max(vals[i],Math.Abs((int)BitConverter.ToInt16(raw,44+2400000+i*1920+j*2)));
    return vals;
  }
}
'@
function Get-DiagramBrush([string]$color){ [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($color)) }
$ink=Get-DiagramBrush '#1f2937'
$sub=Get-DiagramBrush '#5b6b7b'
$red=Get-DiagramBrush '#b3543a'
$light=Get-DiagramBrush '#f7e9e0'
$grid=Get-DiagramBrush '#d8dee4'
$font=[Drawing.FontFamily]::new('Yu Gothic')
function New-Diagram([int]$h,[string]$title,[string]$chapter) {
    $script:canvas=[Drawing.Bitmap]::new(1600,$h,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
    $script:g=[Drawing.Graphics]::FromImage($canvas)
    $g.SmoothingMode='AntiAlias'
    $g.InterpolationMode='HighQualityBicubic'
    $g.PixelOffsetMode='HighQuality'
    $g.TextRenderingHint='AntiAliasGridFit'
    $g.Clear([Drawing.ColorTranslator]::FromHtml('#f4f6f8'))
    $g.DrawRectangle([Drawing.Pen]::new($grid,3),1,1,1597,($h-3))
    $g.FillRectangle($red,48,44,8,53)
    Write-Label $title 80 34 48 $ink
    Write-Label $chapter 1550 49 32 $sub 'Far'
    $g.FillRectangle($grid,48,126,1504,2)
}
function Write-Label([string]$txt,[int]$x,[int]$y,[int]$size,[Drawing.Brush]$inkBrush,[string]$align='Near'){
    $fmt=[Drawing.StringFormat]::GenericTypographic
    $fmt.Alignment=$align
    $face=[Drawing.Font]::new($font,$size,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel)
    $g.DrawString($txt,$face,$inkBrush,[Drawing.PointF]::new($x,$y),$fmt)
    $face.Dispose();$fmt.Dispose()
}
function Add-Frame([string]$name,[int]$x,[int]$y,[int]$w,[int]$h,[int]$top=0,[int]$height=3840){
    $im=[Drawing.Image]::FromFile("$src/$name.png")
    if($im.Width -ne 2160 -or $im.Height -ne 3840){throw $name}
    $g.DrawImage($im,[Drawing.Rectangle]::new($x,$y,$w,$h),[Drawing.Rectangle]::new(0,$top,2160,$height),[Drawing.GraphicsUnit]::Pixel)
    $im.Dispose()
}
function Write-Diagram([string]$name){
    if($name.EndsWith('.png')){ $canvas.Save("$out/$name",[Drawing.Imaging.ImageFormat]::Png) }
    else{
        $encoder=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()|Where-Object MimeType -eq 'image/jpeg'
        $settings=[Drawing.Imaging.EncoderParameters]::new(1)
        $settings.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]93)
        $canvas.Save("$out/$name",$encoder,$settings)
        $settings.Dispose()
    }
    $g.Dispose();$canvas.Dispose()
}
New-Diagram 1192 '白い湯のみが手を離れるまで' '01　大みそかの食卓'
$labels=@('3.67秒　指を添える','5.21秒　手が離れる','27.29秒　二人と乾杯')
$ids=@(88,125,655)
for($i=0;$i -lt 3;$i++){
    $x=48+512*$i
    Write-Label $labels[$i] $x 150 36 $ink
    Add-Frame "night-$($ids[$i])" $x 220 480 853
}
Write-Label '寄りでは器の動き、二人が入る引きの画では手前のお茶の位置に注目。' 48 1100 34 $sub
Write-Diagram 'seat.jpg'

New-Diagram 1060 '丸い光で夜と朝をつなぐ' '03　年越し完全版'
Write-Label '大みそか編の最後' 48 150 37 $ink
Write-Label '元日編の最初' 816 150 37 $ink
Add-Frame 'night-1007' 48 220 736 736 1540 2160
Add-Frame 'morning-0' 816 220 736 736 1540 2160
Write-Label '縦の画面から同じ位置を正方形で切り出し、茶面の光と器の縁を比較。' 48 977 34 $sub
Write-Diagram 'match.jpg'

New-Diagram 1050 '問いのあと、語りを休む4秒間' '02　大みそかの音'
$labels=@('問いかけ','湯気と秒針','ここまで来たね')
$xs=@(144,744,1144,1544)
for($i=0;$i -lt 3;$i++){
    $x=$xs[$i]
    $brush=if($i -eq 1){$red}else{$ink}
    Write-Label $labels[$i] $x 149 36 $brush
}
Add-Frame 'night-380' 144 210 600 360 1170 1296
Add-Frame 'night-486' 744 210 400 360 1710 1944
Add-Frame 'night-605' 1144 210 400 360 1060 1944
$g.FillRectangle($light,744,570,400,358)
$tracks=@('voice','fx','music')
$names=@('語り','生活音','音楽')
for($k=0;$k -lt 3;$k++){
    $name=$tracks[$k]
    $vals=[TeaAudio]::Peaks("$render/night-$name.wav")
    $peak=($vals|Measure-Object -Maximum).Maximum
    $gap=($vals[600..999]|Measure-Object -Maximum).Maximum
    if(($name -ne 'fx' -and $gap -ne 0) -or ($name -eq 'fx' -and $gap -eq 0)){throw "Gap mismatch: $name"}
    Write-Output "$name gap peak $gap"
    $y=690+90*$k
    Write-Label $names[$k] 18 ($y-21) 32 $ink
    $g.FillRectangle($grid,144,($y-1),1400,3)
    $brush=if($k -eq 1){$red}else{$ink}
    if($peak -gt 0){
        for($x=0;$x -lt 1400;$x++){
            if($vals[$x] -gt 0){
                $h=[math]::Max(1,[int](39*$vals[$x]/$peak))
                $g.FillRectangle($brush,(144+$x),($y-$h),1,(2*$h))
            }
        }
    }
}
for($i=0;$i -lt 4;$i++){
    $x=$xs[$i]
    $align=if($i -eq 3){'Far'}elseif($i -eq 0){'Near'}else{'Center'}
    $brush=if($i -eq 0 -or $i -eq 3){$sub}else{$red}
    Write-Label ('{0:0.0}秒' -f (12.5+($x-144)/100)) $x 586 33 $brush $align
    $g.FillRectangle($brush,($x-1),644,2,276)
}
Write-Label '各段は別々の縮尺。色の帯では語りと音楽が止まり、やかんと秒針が続く。' 48 953 34 $sub
Write-Diagram 'timeline.png'
foreach($obj in @($font,$ink,$sub,$red,$light,$grid)){ $obj.Dispose() }
