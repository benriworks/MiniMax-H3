# 「光の、その先へ。」の構成と再現手順

[再開履歴](RESUME_AND_KNOWHOW_JA.md) ／ [処理図](ARCHITECTURE_DIAGRAM.md) ／ [素材台帳](manifest.json)

## 構成

横3840×2160、30 fps。映像の時刻は0番フレームを起点とする。Studioの共通機能は変更しない。企画・出典は[共通CLIの記録](brief.json)を参照。

- [aperture.py](aperture.py) と [aperture.glsl](aperture.glsl) はガラスと光線を描く。4サンプルを合成して4Kに縮小。フレーム0〜269。
- [vault.py](vault.py) と [vault.glsl](vault.glsl) はカメラが加速する光のトンネルを生成する。ローカルのフレーム60、150、210の発光を全体の330、420、480に割り当てる。フレーム270〜569。
- [cosmos.py](cosmos.py) と [星の処理](stars.glsl)・[合成処理](resolve.glsl) は3Dの粒子、光の散乱、文字を描く。独自の多角形で組んだIMAXの4文字を距離場にし、面と縁に別の反射を加える。最終画面は横長のまま、独自の惹句と非公式表記を表示。フレーム570〜899。
- [mix.py](mix.py) は[Soundに渡した指示](sound-prompts.json)に対応する原音7種を読み、速度、逆再生、左右の音量、編集点と余韻を調整し、ステレオのピークを制御する。作品に楽曲や音声読み上げは含まれない。[配置表](events-v02.json)のmarkは原音内の目印の秒数、placeは全体での時刻、speedは再生速度の百分率、pansは左右の移動。ファイルの先頭と打撃は一致しない。
- [assemble.py](assemble.py) はカウントダウンとカットのつなぎを調整し、NVENCとAACで出力する。日本語の文節と字体は共通字幕処理と実フォントの矩形で確認する。動画の表示文は「3」「2」「1」「IMAX」「光の、その先へ。」「UNOFFICIAL / FAN CONCEPT」。発話原稿は該当なし。字幕を重ねて鑑賞を妨げないよう最後の惹句以外に説明を入れない。
- [verify.py](verify.py) は出力の復号、フォーマット、鋭い音の立ち上がりと静寂、音量を検査し、抽出画像を作る。同期推定の読み方は[編集レビュー](EDITING_REVIEW_JA.md)を参照。[mobile.py](mobile.py) はv02からスマホ用を作り、圧縮音声を比較する。[kit.py](kit.py) はv02のサムネイルと投稿テキストを用意する。

## 作業環境と入力

Windows、Python 3.12、OpenGL 4.3以上、RTX 3070 Ti、ModernGL 5.13.0、glcontext 3.3.0、FFmpeg 8.1.2とffprobe、H.264 NVENC。前作のローカルライブラリー置場を探索パスへ加えた。新規環境では同じライブラリーをインストールしたPythonで実行可能な設計だが別PCの再現は未確認。WindowsのBahnschrift、リポジトリのNoto Sans JPを使用。前作の映像・音声は参照しない。

`outputs/content-projects/CONTENT_20261224_prism_theater/_private/` の7つの作業用WAVは48 kHz・ステレオ・16 bit。原本の継続情報を外部へ転送しない。音源、連番、動画本体は別cloneに含まれない。保存済み原音を作業名で配置し、素材台帳に照らして確認する。再生成で同じ音が得られるとは限らない。

## コマンド例

既存の連番を利用できる場合は最初の3行の描画を省く。下記はリポジトリのルートで実行する。出力先を新しくするときは、必ず未使用の版を指定する。旧版のファイルは保持する。

```powershell
$id = 'CONTENT_20261224_prism_theater'
$a = "productions/content-projects/$id"
$o = "outputs/content-projects/$id"
# 連番がなければ描画する
python -B "$a/aperture.py"
python -B "$a/vault.py"
python -B "$a/cosmos.py" --output "$o/_private/cosmos"
# 既存素材からの再編集
python -B "$a/mix.py" replay01
python -B "$a/assemble.py" replay01
python -B "$a/verify.py" "$o/replay01/prism-theater-replay01.mp4"
```

本件の出力名は初稿v01（assemble時に `--half`）、改訂v02。実行済みのv02用派生処理は `python -B "$a/mobile.py"` と `python -B "$a/kit.py"`。別版用にはこれらの入力・出力先も切り替えて使う。Gitの保存とDriveへの共有は別工程。


共有時の書き出しには [share.py](share.py) を使った。v02マスターは268,370,041バイトで、ファイル転送の上限100 MiBを超える。解像度を維持し、映像を23.5 Mbps目標で再圧縮した。AACトラックのハッシュを照合し、共有4Kの検査票は v02/review-4k/verification.json に分けた。3カットのハッシュは各連番JPEGを名前の昇順で連結して計算した。
