# Windows PowerShell 5.1. Invoke with a JSON array of {id,voice,rate,text}.
param([Parameter(Mandatory=$true)][string]$List,[Parameter(Mandatory=$true)][string]$Folder)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null=[Windows.Media.SpeechSynthesis.SpeechSynthesizer,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
$null=[Windows.Media.SpeechSynthesis.SpeechSynthesisStream,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
$await=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Length -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation' + [char]96 + '1' } | Select-Object -First 1
$asSpeechTask=$await.MakeGenericMethod([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
$synth=[Windows.Media.SpeechSynthesis.SpeechSynthesizer]::new()
$voices=[Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices
$rows=Get-Content -Raw -Encoding UTF8 -LiteralPath $List | ConvertFrom-Json
$null=[IO.Directory]::CreateDirectory($Folder)
try {
    foreach($row in $rows){
        $dest=[IO.Path]::Combine($Folder,"$($row.id).wav")
        if(Test-Path -LiteralPath $dest){throw "Output exists: $dest"}
        $voice=$voices | Where-Object { $_.DisplayName -eq "Microsoft $($row.voice)" -and $_.Language -eq 'ja-JP' }
        if(!$voice){throw 'No local ja-JP voice'}
        $synth.Voice=$voice
        $synth.Options.SpeakingRate=[double]$row.rate
        $synth.Options.AudioPitch=if ($row.pitch){[double]$row.pitch}else{1.0}
        $operation=$synth.SynthesizeTextToStreamAsync([string]$row.text)
        $t=$asSpeechTask.Invoke($null,@($operation))
        $speech=$t.GetAwaiter().GetResult()
        $stream=[System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($speech)
        $file=[IO.File]::Open($dest,[System.IO.FileMode]::CreateNew)
        try{$stream.CopyTo($file)} finally {$file.Dispose(); $stream.Dispose(); $speech.Dispose()}
        Write-Output "$($row.id) $($voice.DisplayName) $((Get-Item -LiteralPath $dest).Length)"
    }
} finally { $synth.Dispose() }
