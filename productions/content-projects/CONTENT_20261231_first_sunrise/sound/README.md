# 初日の出編　29秒の語りと効果音

2026-12-31　[再開記録](../RESUME_AND_KNOWHOW_JA.md) ／ [表示原稿と読み原稿](take-03.json) ／ [音声検査の結果](verified.json)

## このPCで収録した音

読み上げはWindowsの日本語音声 **Microsoft Haruka**。Windows.Media.SpeechSynthesis をローカルで呼び出した。外部API・既存音源・音楽を使っていない。BGMは今回の指定で入れなかった。もとの読み上げは16kHzモノラル、編集した音声は48kHzステレオ16bit。声は中央に固定し、効果音だけに広がりをつけた。

- 最初の [3声の試聴](audition.json) では、Ayumi、Haruka、Ichiroとも「初日の出」を「しょにちので」と読んだ。画面の漢字を残し、音声用の読みだけを「はつひので」に変更。「そのあいだに」「がんじつ」も読みを指定。
- [Harukaの早めの読み](take-01.json) と [Ayumiの読み](take-02.json) を全7行で比較。Harukaは問いと締めを少しゆっくりにできた。Ayumiは5行目が約5.38秒になり、表示枠5.30秒を超えた。第三テイクではHarukaの速度と高さを行別に設定し、全編を試聴して原本にした。
- 効果音は [mix.py](mix.py) で白色雑音を周波数帯に分け、うねり、波が崩れる音、砂に引いていく泡の細かな音を重ねた。2秒付近の引き画と二つの光路に短い空気音。青が散るときは左右に異なる短い微音、結びには再び海の音。乱数の種は20270101。曲、旋律、既存の録音は含めていない。
- **v001** の試聴では、冒頭と末尾の波音がやや声に重なり、問いの語尾が下がって聞こえた。**v002** では最初と最後の発話中、波を含む効果音を最大4.25dB下げ、直前・直後の波は残した。「どうして赤いの？」の最後の母音だけを、周期に合わせた波形の重ね合わせで上向きに調整した。全7行の位置と長さは固定。初稿と改訂をそれぞれモノラルで全編試聴し、冒頭の読み、語尾、間と終わりの余韻を確認した。

## 検査

| 量 | 初稿 v001 | 改訂 v002 |
| --- | ---: | ---: |
| 全体の統合ラウドネス | −15.15 LUFS | −15.10 LUFS |
| 真のピーク | −2.30 dBTP | −2.30 dBTP |
| 一行目の声と効果音の平均レベル差 | 9.42dB | 13.67dB |
| 最後の声と効果音の平均レベル差 | 10.92dB | 15.17dB |
| 声と効果音を足した値とミックスとの差 | 最大1LSB | 最大1LSB |

2版とも1,392,000サンプル。全体の音量をFFmpegのloudnormの入力値で測定。2トラックの平均レベル差は該当発話区間におけるRMSの差。先頭・末尾のサンプル値は0。完成MP4のAAC復号後の数値や実機での再生はこの表の対象外。

| 行 | 声のトラックから測った発話区間（秒） | 画面での説明 |
| --- | --- | --- |
| 1 | 0.201〜2.324 | 初日の出への疑問 |
| 2 | 2.840〜4.902 | 光の通り道の比較 |
| 3 | 5.520〜8.796 | 太陽が高い昼 |
| 4 | 9.363〜12.149 | 日の出の長い光路 |
| 5 | 13.054〜17.996 | 青い光の散乱 |
| 6 | 18.604〜22.690 | 直接届く光の赤み |
| 7 | 23.455〜27.513 | 元日以外と夕日のこと |

各発話の最大絶対振幅の0.5%を超えた最初から最後までを測定。語尾の後には約1.49秒の波の余韻が残る。各版の timeline.json はミックス前の区間、[verified.json](verified.json) の actual_pcm_s は書き出した声のトラックを測った値。丸めや微小な音量制御で測定点がわずかに変わる。

## 再編集

原本は E:/CodexMedia/Projects/FirstSunrise2027/Audio/v001。audition と take-01〜03 配下の原音は保存する。v001、v002 にそれぞれ mix.wav（映像用の音声）、voice.wav（語り）、effects.wav（効果音）、timeline.json。WAVはGitに含めない。Windows PowerShell 5.1、Python 3.12.2、NumPy 1.26.4、SciPy 1.13.0、FFmpeg 8.1.2 を使用。

```powershell
$src = 'productions/content-projects/CONTENT_20261231_first_sunrise/sound'
$old = 'E:/CodexMedia/Projects/FirstSunrise2027/Audio'
$dest = 'E:/CodexMedia/Scratch/FirstSunrise2027/2026-12-31/sound-check-01'
if (Test-Path -LiteralPath $dest) { throw '新しい再編集フォルダーを指定してください' }
New-Item -ItemType Directory -Path "$dest/v001" -Force
$env:TMP = $dest
$env:TEMP = $dest
Copy-Item -LiteralPath "$old/v001/take-03" -Destination "$dest/v001" -Recurse
python -B "$src/mix.py" $dest v001
python -B "$src/mix.py" $dest v002
python -B "$src/check_audio.py" $dest
```

原本を録り直す場合だけ、上のコピー行を次で置き換える。読み上げが更新されている場合、語尾の位置と周期は変わるので再調整と再試聴を行う。take-03.json の display は台詞の表記、text は合成用の読み。短縮した画面字幕は本編の編集側で管理する。

```powershell
powershell.exe -NoProfile -NonInteractive -File "$src/speak.ps1" "$src/take-03.json" "$dest/v001/take-03"
```
