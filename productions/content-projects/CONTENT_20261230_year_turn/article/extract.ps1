# Windows PowerShell 7, ffmpeg, ffprobe. Frame indexes are zero-based.
param([Parameter(Mandatory)][string]$Media)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$root=(Resolve-Path -LiteralPath $Media).Path
$render=Join-Path $root 'Renders/v002'
$src=Join-Path $root 'Frames/v002/article/originals'
[void][IO.Directory]::CreateDirectory($src)
$cuts=[ordered]@{night=@(88,125,380,486,605,655,1007);morning=@(0)}
foreach($part in $cuts.Keys){
    $file="$render/$part-picture.mp4"
    $cut=Get-Content "$render/$part-cut.json" -Raw -Encoding utf8 | ConvertFrom-Json
    $probe=ffprobe -v error -select_streams v:0 -show_entries 'stream=width,height,r_frame_rate,duration,nb_frames' -of json $file | ConvertFrom-Json
    if($LASTEXITCODE -ne 0){throw "Incomplete picture: $part"}
    $stream=$probe.streams[0]
    if($stream.width -ne 2160 -or $stream.height -ne 3840 -or $stream.r_frame_rate -ne '24/1' -or
        [int]$stream.nb_frames -ne $cut.frames -or [double]$stream.duration*24 -ne $cut.frames){throw "Picture mismatch: $part"}
    $expr=($cuts[$part]|ForEach-Object {"eq(n\,$_)"}) -join '+'
    $count=$cuts[$part].Length
    ffmpeg -nostdin -loglevel error -n -threads 3 -i $file -vf "select=$expr" -fps_mode passthrough -frames:v $count -threads 2 -compression_level 2 "$src/$part-%02d.png"
    if($LASTEXITCODE -ne 0){throw "Failed to extract: $part"}
    for($i=0;$i -lt $count;$i++){
        $path=Join-Path $src ('{0}-{1:00}.png' -f $part,($i+1))
        if(!(Test-Path -LiteralPath $path)){throw "Missing frame $i"}
        Move-Item -LiteralPath $path -Destination "$src/$part-$($cuts[$part][$i]).png"
    }
    Write-Output "$part $count frames"
}
