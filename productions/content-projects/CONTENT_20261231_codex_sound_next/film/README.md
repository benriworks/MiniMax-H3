# 「このボタン、何が起きる？」の映像・編集再現手順

2026-12-31にこのPCで作成。v001は初稿、v002は初稿を試聴・目視後に修正したレビュー候補。公開や採用の状況は[再開記録](../RESUME_AND_KNOWHOW_JA.md)で扱う。

## 画と音の対応

1フレームは30分の1秒、48 kHzでは1,600サンプル。開始を0として、終了時刻のコマは次のカットに含める。比較用のA・B・Cは同じ72枚を同じ大きさで3回表示し、答えは押下から13フレーム後に出す。波形はミックス済み音声から表示区間を等分し、区間ごとに左右の最大絶対振幅を求めた。波形ごとに高さを正規化しているため、異なる音の音量比を示す表示には使わない。

| 秒 | v002の画 | 音の配置 |
| --- | --- | --- |
| 0–7.2 | 押すと光る同じボタン。A・B・Cを順番に提示 | 0.60 シャッター、3.00 ゲームの決定、5.40 噴射の単音 |
| 7.2–10.5 | 同じボタンを俯瞰し、2回押す | 7.90と9.50にA・Bを再掲 |
| 10.5–19.6 | 3段の実波形と指示の要約。13、16秒で選択行を変更 | 11.10 金属、13.50 動力、16.50 噴射を順に単独で鳴らす |
| 19.6–21.6 | 押す瞬間に見出しが消え、ボタンに寄る | 21.10 金属 |
| 21.6–28.6 | 機体の後ろへ回り込む。点火後に加速し、星だけを残す | 21.80 動力のファイル先頭。22.04233付近で振幅が閾値を超え、23.60 噴射の発音が点火に一致 |
| 28.6–33.4 | 電源マークが肉球に変わり「猫、起動。」 | 30.20に猫の一声。音楽・語り・他の音を重ねない |

v001を通しで聴くと、7.2～11.1秒の説明で音が止まる時間が長い。v002は7.2～10.5秒を別のカメラ位置で再レンダーして2音を再掲した。初稿の640～647フレームで光る縁が見出しの背後を通るため、v002では押下した633フレームで見出しを消す。押下前後と点火・猫を含む両版のMP4抽出画、初稿のPCMミックス、v002のMP4音声のモノラル試聴を確認した。視聴者の反応や人による実機試聴はこの検査の対象外。

## 正本と実行環境

- 媒体ルートは `E:\CodexMedia\Projects\CodexSoundNext20261231`。本書の媒体パスはここからの相対。素材・WAV・MP4はGitに含めない。生成した6種の音のファイル名・bytes・SHA-256・発音基準は [cues-v001.json](../sound/cues-v001.json)、実際の英語指示と表示用の日本語例は [sound-prompts.json](../sound/sound-prompts.json)を参照。
- 編集は保存済み `Audio/v001/*.wav` のステレオPCM16を使用。`mix.py` が原本のハッシュを照合し、左右のいずれかでピークの5%に到達する位置に基づいて配置する。カメラと金属の短いピークには左右共通のソフトクリップを適用。全体のリミッターや自動音量調整、ピッチ変更は行わない。
- `Renders/<版>/events.json` に素材の読み始め・切り終わり・発音・音量・フェード・合成上の位置をサンプル単位で保存。`mix.wav` がPCM正本。`lock-stem.wav`、`charge-stem.wav`、`launch-stem.wav` は19.6～28.6秒に対応する各9秒。開始位置を揃え、等倍で足して確認する。整数化のため最大1カウントの丸め誤差を許容する。
- Windows、Python 3.12.2、NumPy 1.26.4、SciPy 1.13.0、Pillow 12.3.0、OpenCV 4.11.0、BudouX 0.10.2、ModernGL 5.13.0、OpenGL 4.3以上、GeForce RTX 3070 Ti、FFmpeg/ffprobe 8.1.2。`h264_nvenc` の使える環境で本編を書き出した。サムネはPlaywright 1.58.0とChromiumを使用した。
- ModernGLは前作のローカル環境 `outputs/content-projects/CONTENT_20261224_codex_sound/_private/stage/deps` を優先する。ここがないPCでは実行するPython環境にModernGLと依存を用意する。前作の映像・音源は読み込まない。
- 本編・サムネのフォントは `studio/public/template-assets/NotoSansJP-Variable.ttf`。SHA-256は `c2f3b4d463500a2ddcd3849cded1fceeb9fd6d1c32e6cbecd568453ba50fc68f`。本編は `tools/studio/editorial_captions.py` の `phrase_lines` と実際の描画枠で37種類を検査し、`Renders/<版>/captions.json` にまとめた。優先するディスプレイ原稿を記録し、語りのない本編で読み上げ欄は空値とした。

### 連番入力の照合

`Frames/` 以下でファイル名を昇順に並べ、各JPEGをバイト列のまま順次SHA-256に渡した値。対象は `0000.jpg` からの連番。`v001/button/reveal/0098.jpg` は両版で波形画面の背景にも使用。

| フォルダー | 枚数 | bytes合計 | 連結SHA-256 |
| --- | ---: | ---: | --- |
| v001/button/same | 72 | 59686224 | `6d77b3a891aaa5eaf961c9eda81eb27190b4daf499476217f3988488f5ff553e` |
| v001/button/reveal | 99 | 80537949 | `14030cdc2d0ce8721e4497c86d8916edeccaed7feac24e8bfdcdb2ee67195876` |
| v001/extended/plunge | 60 | 49882226 | `2f38563a89529828fc5fdc3e6137d1f6de08bcd1cf4ec91aea10a65ae69b9bfc` |
| v001/extended/finale | 144 | 121200620 | `d1102e0be8d555dc8bb8e965bb7aab868842981cd786ebf9d25d5f40d1f158b0` |
| v001/launch | 210 | 200586520 | `ce8144176fd70d4ad844fe5c34638095d59e36faa9a9f735bedb8cbe40d52b6e` |
| v002/button/reprise | 99 | 83433216 | `a4aba724ede859d10457f54d860f956eb61305dffc485e4475a3c7032ceb4e9b` |

## 再編集

リポジトリのルートでPowerShellを実行する。既存版を残すため、次の例はE上で新規の再現ディレクトリを作り、そこに原本と必要な連番を複製する。通常の再編集では「CGの再計算」は省く。CGや音声の再生成APIは不要。先にEの空き容量と `E:\CodexMedia\README.md` を確認する。

```powershell
$film = 'productions/content-projects/CONTENT_20261231_codex_sound_next/film'
$source = 'E:/CodexMedia/Projects/CodexSoundNext20261231'
$media = 'E:/CodexMedia/Scratch/CodexSoundNext20261231/2026-12-31/rebuild-01'
if (Test-Path -LiteralPath $media) { throw '未使用の再現先を指定してください' }
New-Item -ItemType Directory -Path "$media/Audio/v001","$media/temp" -Force
$env:TMP = "$media/temp"
$env:TEMP = $env:TMP
Copy-Item -Path "$source/Audio/v001/*.wav" -Destination "$media/Audio/v001"
```

既存連番を使う場合の準備。下記の「CGの再計算」と同じ保存先で併用しない。

```powershell
foreach ($take in 'v001/button/same','v001/button/reveal','v001/extended/plunge','v001/extended/finale','v001/launch','v002/button/reprise') {
    New-Item -ItemType Directory -Path "$media/Frames/$take" -Force
    Copy-Item -Path "$source/Frames/$take/*.jpg" -Destination "$media/Frames/$take"
}
```

### CGの再計算

空の `Frames` から新しく絵を作るときだけ実行する。v001のCGは改訂版にも必要。v002用の追加レンダーは4行目。`buttons.py` の初回実行で出る `dive` と `paw` は尺の検討用で、本編は `extended` 側の押下と接写を使用している。

```powershell
python -B "$film/buttons.py" "$media/Frames/v001/button"
python -B "$film/buttons.py" "$media/Frames/v001/extended" --second-unit
python -B "$film/launch/render.py" "$media/Frames/v001/launch"
python -B "$film/buttons.py" "$media/Frames/v002/button" --reprise
```

### 初稿と改訂版のコマンド

初稿を省いて改訂版だけ実行可能。`--preview` は指定した新しいフォルダーへ縮小画を出力する。MP4や静止画の既存ファイルに上書きしない。

```powershell
python -B "$film/mix.py" $media v001
python -B "$film/edit.py" $media v001 --preview review01
python -B "$film/edit.py" $media v001
python -B "$film/check_release.py" $media v001
```

```powershell
python -B "$film/mix.py" $media v002
python -B "$film/edit.py" $media v002 --preview review02
python -B "$film/edit.py" $media v002
python -B "$film/thumbnail.py" --root $media --version v002 --scratch "$media/temp"
python -B "$film/check_release.py" $media v002
```

検査のみの場合は `check_release.py` の第1引数を `$source` に変える。全フレームの読込、比較区間の画の差、点火のピーク、文字枠、尺・色空間・音量、AACと各打点との時間差、3音の和を調べる。実際のフレームで押下と文字、発進時の重なり、猫の声を再確認する。

| MP4 | bytes | SHA-256 |
| --- | ---: | --- |
| `Exports/v001/codex-button-v01.mp4` | 53114051 | `61f341dbe5040943d5875fa2a09e683facd02218ab3a376c24d2cd4c4c74f5d1` |
| `Exports/v002/codex-button-v02.mp4` | 53149151 | `99bb30a98f908c314a49bd55b953ffe640139ef467ccdda913768cb44d2f31aa` |

両版とも1,002フレーム、33.4秒、1080×1920、H.264、BT.709、AAC 48 kHzステレオ。サムネイルは `Exports/v002/thumbnail.jpg`。上のハッシュは元の出力の照合用。別のGPU、ドライバー、フォント、エンコーダーでのバイト一致や他PCでの再現は未検証。
