# 『灰の街』3DCG 版の再編集と再現手順

対象は HAI-CG v01 と同じ時刻を左・右に並べる HAI-AB v01。作品側の意図・改訂理由・不採用テイクは[制作記録](RESUME_AND_KNOWHOW_JA.md)、実装は[設計](ARCHITECTURE.md)と[構成図](ARCHITECTURE_DIAGRAM.md)で確認する。

## どこから再開するか

| 目的 | 開くもの | 必要な素材 |
|---|---|---|
| 同じ表情で比較する | `Exports/v001/START_HERE.html` をEdgeで開く | 同じ階層のフォルダーごと保持する。「人物造形」は別撮りを57方向で表示。「映像」の「重ねる」は原作と本編の同じコマを表示 |
| 見る | `Exports/v001/01_MOVIE/` の MP4 | 動画単体。字幕は投稿用フォルダーの SRT を別途読み込める |
| 尺やつなぎを試す | `02_BLENDER/Edit/Hai-no-Machi_Timeline_v01.blend` | 同じ場所の `Media/` と `Edit.json`。36本の色調整済み映像と通しの原音。3Dシーンを編集してもこの映像は自動では更新されない |
| 人物、光、レンズ、動きを直す | `02_BLENDER/Shots/C番号_版.blend` | `02_BLENDER` を階層ごと保持。静止画はパック。煙のある7カットでは `FX/` の連番も使う |
| 元の割り付けで再合成する | `cg/reel.py` と `cg/finish.py` | 作業シーン、検査済み連番、版別台帳、原作 v08 と文字素材5点。比較版には左右とも原寸の動画を使う |
| 旧モデルから測り直す | `cg/actor_capture.py`、`cg/read_performance.py`、各カットの補正処理 | 原作、旧テイク、計測モデル、私有のトラック・参照点・生成済みの3D素材。下記は処理順の例 |

編集用の複製からは Blender 5.1.2 だけでシーンを開ける。アドオン、ネットワーク接続、スクリプトの自動実行は再生に不要。1カットの範囲は1〜120、C33だけ1〜96。カメラ表示はテンキー0。タイムラインの1フレーム目は原作の時刻0に対応する。範囲は24 fps、画面は1080×1920、横並びは1920×1080。3Dシーンには原音やニュースの後載せテロップを焼き込んでいない。

顔や手の動きの多くは形状キーに記録している。アウトライナーから `Reconstructed skull • OpenCV`、`Performance • skin`、`Sclera and cornea`、`Eyelashes`、`Rig • articulated cloth` などを探す。名前や有無はカットごとに異なる。顔全体を動かすなら子メッシュ個別の位置を変更する前に親と装着物を確認する。形状キーを持つメッシュは先に複製し、頂点順を変えずに編集する。アクションやドライバーの元になった推定値は編集映像に反映済みで、元動画のストリームを投射して再生する仕組みは使わない。

## 版、依存関係、実行環境

- 映像・音声の基準は旧案件 `CONTENT_20261112_hooded_rooftop_landing` の `review/full-179s-v08-lastwords/haino-machi-full-179s-v08-lastwords-score.mp4`。長さ179.000秒、4,296フレーム、144,556,264 bytes。SHA-256 は `4f63b370dffa574c6bfcbc0b45c35124c1334be92809b4734fe22ba5506f806f`。メール版と混同しない。
- 本編音は同じ原版のAACをストリームコピーする。圧縮音声ペイロードのSHA-256は `74fe449c1a4ce805b30bea119d9099839a29b1aa282f132af57f531ee2758444`。比較版にも同じ音を1回だけ載せる。編集用のみ48 kHzステレオの浮動小数点PCMへ展開し、各チャンネル8,592,000サンプルに合わせる。
- Windows x64、Blender 5.1.2、Cycles。[本番の36カット](REVIEW_v01.json)のうち34カットはGeForce RTX 3070 Tiを使用。C20（橋）とC21（避難施設）はCPUで描画した。配布用シーンを開き直して検査した各1コマもCPUを使用。FFmpeg/ffprobe 8.1.2。OSのフォントは游明朝 Demibold、游ゴシック Medium・Bold、Segoe UI Black、Consolas Bold。フォントは同梱しない。
- 通常は Python 3.12.2、OpenCV 4.11.0、NumPy 1.26.4、SciPy 1.13.0、Pillow 12.3.0。人物計測用の別環境は Python 3.12.2、OpenCV 5.0.0、MediaPipe 1.1.1、NumPy 2.5.4、SciPy 1.18.1、PyTorch 2.6.0+cu124。MediaPipeのタスクは計測環境直下 `models/face_landmarker.task` など。頭部・姿勢や接触の制約付き最適化の一部でPyTorchをCPU実行した。
- 3Dシーン処理はBlender内蔵Python。解析用環境と切り分けて `-b --factory-startup --disable-autoexec` で別プロセスにする。開いている他の制作シーンは触らない。
- 本案件の相対的な位置は `productions/content-projects/CONTENT_20261227_haino_machi_cg/cg`。下記はそのフォルダーをカレントにしたPowerShellの例。作業環境が変わった場合はパスと解析用の実行ファイルを照合する。原作は旧案件の素材を持つ作業ツリーにある。Gitの複製だけでは付属しない。

```powershell
$env:HAI_ROOT = 'E:\HainoMachi_CG_20261227'
$env:HAI_PROJECT = 'E:\CodexMedia\Projects\HainoMachi_CG_20261227'
$env:HAI_VERSION = 'v001'
$env:HAI_REPO = Join-Path $HOME 'MiniMaxH3'
$env:HAI_ASSETS = Join-Path $HOME 'Documents\BlenderAssets'
$env:HAI_BLENDER = 'E:\Blender Foundation\Blender 5.1\blender.exe'
$env:HAI_FACEPY = Join-Path $HOME 'Blender_Asset2\.venv_mica\Scripts\python.exe'
$env:TEMP = Join-Path 'E:\CodexMedia\Scratch\HainoMachi_CG_20261227' (Get-Date -Format 'yyyy-MM-dd')
New-Item -ItemType Directory -Path $env:TEMP -Force | Out-Null
$env:TMP = $env:TEMP
$env:CUDA_CACHE_PATH = Join-Path $env:TEMP 'cuda'
$env:BLENDER_USER_RESOURCES = Join-Path $env:TEMP 'resources'
$env:BLENDER_USER_CONFIG = Join-Path $env:TEMP 'config'
$env:BLENDER_USER_SCRIPTS = Join-Path $env:TEMP 'scripts'
$env:XDG_CACHE_HOME = Join-Path $env:TEMP 'cache'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:OMP_NUM_THREADS = '5'
$env:OPENBLAS_NUM_THREADS = '3'
function Invoke-HaiScene([string]$scriptName, [string[]]$values) {
    & $env:HAI_BLENDER -b --factory-startup --disable-autoexec -t 8 --python-exit-code 1 -P "$scriptName.py" -- @values
    if ($LASTEXITCODE -ne 0) { throw "Blender $scriptName" }
}
python -B reel.py
```

`HAI_ROOT` は既存の `source`、`qa`、`logs` と一部旧テイクの起点。`HAI_PROJECT` 以下は `Source`、`Blender`、`Frames`、`Renders`、`Cache`、`Exports` ごとに `v001` を設けた。`config.Editions` は各テイク単位で旧領域と新領域を使い分ける。同じ版が二重にある場合は停止する。改訂は別名で保存し、旧連番、既存の映画、作業者の原本、解析点群を残す。公開用Gitにはコード、文章と軽量な検証要約を置き、作品、音、非公開モデル、測定データ、Driveの共有情報は持ち出さない。

## 既存のシーンから映画へ

1. `reel.py` の PLAN は `カット:テイク:サンプル数`。`python -B reel.py` で現在の36カットと連番の有無を確認する。新規テイクを描画するときは複製したシーンと別名の台帳を使い、選択表も同じ版にする。`film.py --open` は保存済みのシーンを使用する。`--open` を外すと初期演出を組み立て直すため、後から付けた顔・服・照明補正は反映されない。
2. `film.py` の `-w` は横幅。`--region` は左上原点で正規化した左、上、右、下。`renderbatch.py` は既存の正常なフレームを保ち、`render.json` に機器・サンプル・シーンのハッシュ・検査結果を記録する。
3. 各テイクを `finish.py parts` で調色・合成する。各MP4の識別子にはシーン、重ね素材、フィルターとエンコード設定が入る。ニュースは19〜21、時間表示は13と25。`picture` は36カットがそろった時点で通す。CG本編はH.264 High、YUV 4:2:0、BT.709、24fps、CRF14。比較用の並置とタイトルは `parallel_edit.py` が担当する。色指定のない見出しと映像を結合した直後に `setparams` で限定レンジ、原色・伝達特性・行列をBT.709と指定する。出力オプションにも同じ指定を入れて、MP4を確定する前に `ffprobe` で４項目を照合する。
4. 書き出し先は `Exports/v001`。書き出しを再試行する時は `cg` の別作業ツリーで `reel.JOB` を別名にし、新しい `HAI_VERSION` へ必要素材と依存テイクをそろえる。出力が既にある場合は同じ名前で書き直さない。下記は当該版を制作した順番を示す。新しいショットの位置を決めるまでは一括実行しない。

```powershell
# 顔の1フレームを試写する例。初回は空のプレビュー領域を用意する
Invoke-HaiScene film @('7','turn9','--open','-w','540','-s','12','-e','cpu','-f','116')
# 本番は各テイクを選んで描画。PLAN一式を指定するときの例
$jobs = (python -B -c "from reel import PLAN;print(' '.join(PLAN.split()))") -split ' '
python -B -u renderbatch.py @jobs
python -B -u finish.py parts all
python -B -u finish.py picture
python -B -u parallel_edit.py final
python -B audit.py both
python -B parallel_check.py
python -B match.py final --full
```

### 編集用のシーンと音

```powershell
python -B portable_cache.py
Invoke-HaiScene delivery_scene @('--volume','1-36')
python -B edit_bin.py
python -B frame_match.py
Invoke-HaiScene timeline @('all','--check')
python -B edit_check.py
& $env:HAI_BLENDER -b --factory-startup --disable-autoexec -noaudio -t 8 --python-exit-code 1 -P mixdown_check.py -- all
if ($LASTEXITCODE -ne 0) { throw 'Blender audio check' }
```

`mixdown_check.py` はタイムラインを開き直し、Blenderの音声書き出しを使って32ビット浮動小数点のWAVを作業用キャッシュへ保存する。検査対象は左右とも最初の8,592,000サンプル。出力末尾に128サンプル以下の余りがある場合は、同じ長さの直前の音声と照合し、一致しなければ止める。ゼロの符号が異なる場合は数値の一致とバイト列の違いを記録する。これは検査用WAV。MP4は原版のAAC、編集用WAVは原版を実尺で復号したものを使う。

`portable_cache.py` で5種類×120枚のVDBを依存ファイルとして照合し、動作資料のライセンスも同梱する。`delivery_scene.py` は新しく保存したシーンを別途読み込み、パック・外部参照を検査。`timeline.py` はBlenderのビデオシーケンサーで画像と原音を編集するためのシーンを作り、各カットの最初と最後をレンダーする。`edit_check.py` でその72枚を対応する映像フレームと照合する。編集用の音を再エンコードした場合、原版とバイト単位で一致する保証はなくなる。


## OpenCV による造形のやり直し

元の v08 を24 fpsで読む。`source/mapping.json` でカットインは0始まり、終了位置は含めず計算する。Blender のキーとPNGの番号は1始まり。各カットの旧シーンから、元の立体メッシュ、フィルムバック、投影中心、カメラ空間への変換を保存する。追加で処理の必要なカットだけに絞り、元の `npz` を保存した別の領域で実行する。

```powershell
& $env:HAI_FACEPY -B actor_capture.py
Invoke-HaiScene read_performance @('4:r48f','7:r47f','8:r50c','9:r51f','11:r53d','13:r55e','16:r58e','18:r60g','19:r61h','22:r44j','26:r67j','28:r69f','30:r39e','31:r40f','32:r40f','33:r41g','34:r41g','35:r42i')
python -B cv_features.py 4 7 8 9 11 13 16 18 19 22 26 28 30 31 32 33 34 35
python -B reconstruction.py 7 22 35
```

- 人物計測は21カットを走査した。`features_NN.npz` の `used` は検出できたコマを表す。478点の候補のうち、遮蔽、向き、映る大きさ、検出の安定性がカットによって違う。18カットを往復のLucas–Kanade法や虹彩の推定へ渡した。24・25の後ろ向きと29の極端な目の寄りは別工程。全4,296コマで両目を検出できたという意味ではない。
- `reconstruction.py` では468点のうち遮蔽の少ない位置を使って頭の向きと奥行きを推定。複数フレームの凹凸、口・まぶた・眉の相対変位を頭部座標で合成する。`wrap_NN.npz`、輪郭の追加点、UVと顔色の参照から `cvplayer.py` を経て立体の顔・眼球・指・髪・衣装を作る。`read_performance.py` の入力版が複数残っている場合は測定版を明示する。
- フルのシーンを作るには、旧カット、キャラクターの設定画、顔の参照色、手作業の補助点、衣服と小道具の接触形状、姿勢キャッシュが要る。測定値は顔や姿勢の完全な正解データではない。隠れた手、後頭部、マスク内側の形状、布の裏側は立体として補った。モデルの編集・再描画には計測のやり直しは要らない。

### アップと手の演技

以下は制作中のテイクと依存順を追うための抜粋。標準 `python`、`$env:HAI_FACEPY`（下記の `fit`）、`Invoke-HaiScene`（下記の `scene`）を使い分ける。`scene` の後の名前は `.py` を省略。実行時には先に紹介したPowerShell関数に引数を配列で渡す。データを作り直す段階と、保存済みのテイクを開いて検査する段階を区別する。

| 対象 | 前提と処理順 | 保存後の確認 |
|---|---|---|
| C11 跳躍 | `scene read_dive roofA`、`scene read_tailoring roofA 11`、`python cv_dive.py roofA`、`python wind_jump.py a3`、`scene leap_gust leap7 a3` | `scene read_dive leap7`、`python dive_check.py leap7`、`python cv_dive.py leap7` |
| C19 ニュース | desk4 → `python cv_broadcast.py desk4`、`scene on_air read8`、read8の描画、`python cv_broadcast.py read8`、`scene broadcast_return read14 .938 .701 1.17 1.235` | `scene desk_probe read14 1`、`scene hand_probe 19:read14:1`、`python cv_broadcast.py read14` |
| C22 スマートフォン | stay7 → `scene read_hideout stay7`、`python cv_press.py skylight1`、`fit weigh_fingers.py s0 1 1 5`、`python knuckle_flow.py s0 flow3 24.8 .043 4 1.03 5.24 4.57 1.98`、`scene knuckle_probe flow3 1`、`scene weight_of_news press10 skylight1 .858 1.07 flow3` | 指と端末、親指と衣服を含む接触検査。原版だけでは隠れた指の位置は確定しない |
| C26 工場通路 | sideH → `scene hall_wash drain7 26:44:edge` | `scene passage_probe drain7 1`、`scene hand_probe 26:drain7:1` と照明・投影の比較。実行形式は各スクリプト末尾を確認 |
| C35 涙 | griefL → `scene read_valve griefL`、手動の `source/valve-marks.json`、`python cv_valve.py read`、`scene valve_fit still7`、`scene read_valve still7`、still7の描画、`scene read_farewell still7`、`python cv_tearful.py source still7`、`python cv_glints.py source still7 solve`、`scene last_blink weep5 .604 1.28 1.09 5` | `scene read_farewell 35:weep5`、`scene read_valve weep5`、`python cv_valve.py weep5`、`python cv_tearful.py weep5`、`python cv_glints.py weep5` |

### C31〜32の連続する動作とマスク

C31の水しぶきの中で立ち上がる手前からC32の発砲・まばたきまでの2カットをつないだ。フレームごとに手先だけを移動すると、袖や小物と体が交差する。肘、膝、靴の向きをまとめて合わせた後に、縫い代や装具を乗せる。`joint6` が腕と足を修正する前の共通の起点。装着物の目印は、頭部を動かした後にもカメラで測り直す。

```text
scene read_skeleton 31:joint6 32:joint6 26:sideH
scene read_brace 31:joint6 32:joint6
python cv_brace.py lift1
fit brace_fit.py reach2 1.21 1.26
scene hall_wash drain2 31:54 32:54
scene brace_shapes 31:drain2 32:drain2
fit brace_relax.py arc3 32,31 reach2 .25 79 11 1.51 1.073
fit brace_relax.py arc4 31 reach2 .25 73 11 1.713 .827 10.73
scene read_balance 31:joint6 32:joint6
python cv_footfall.py base1
fit balance_fit.py step4 275 10 .9 97
scene hall_wash stand2 31:54:arc4:water:edge:step4 32:54:arc3:water:edge:step4
scene brace_shapes 31:stand2
python cv_heave.py lift2
fit brace_relax.py arc8 31 reach2 .25 102 12 1.71 .89 10.16 1.33 -.375 -1.674 2.11 4
fit brace_relax.py arc10 31 reach2 .25 128 12 1.71 .89 10.16 1.33 .001 -3.1 2.38 8 5.16
fit balance_fit.py step5 291 10 .96 106 1. 10
scene hall_wash stand3 31:54:arc10:water:edge:step5 32:54:arc3:water:edge:step5
scene brace_shapes 31:stand3 32:stand3
scene shirt_pattern 31:joint6 32:joint6
python wet_fold.py cuff1 step5 stand3 7.1
python gathered.py knit1 cuff1 12.37
scene hall_wash stand6 31:54:arc10:water:edge:step5:cuff1:knit1:pool1 32:54:arc3:water:edge:step5:cuff1:knit1:pool1
scene brace_shapes 31:stand6
fit arm_gesture.py sweep1 131 12 1.04 1.18 1.08
fit arm_gesture.py sweep2 128 11 1.16 1.03 1.11 1 .738 1.23
python wet_fold.py cuff4 step5 stand3 7.1 63 14.9 64
python gathered.py knit4 cuff4 12.37 7.36 22.37
scene hall_wash stand9 31:54:sweep2:water:edge:step5:cuff4:knit4:pool4 32:54:arc3:water:edge:step5:cuff4:knit4:pool4
scene read_rim 31:stand9 32:stand9
python cv_rim.py 31 32
fit rim_fit.py b2 3.72 .634 1.95
scene hall_wash stand10 31:54:sweep2:water:edge:step5:cuff4:knit4:pool5 32:54:arc3:water:edge:step5:cuff4:knit4:pool5
scene read_farewell 31:stand10 32:stand10
scene under_steam stand13 stand10 8 31
python cv_flare.py source
python cv_catchlight.py source
```

- `cv_rim.py` の `source/filter-pattern-v1.json` は両カットの手動の基準点。小型フィルターや鼻の金具が隠れるコマでは観察できる点だけを使った。元映像上の推定点はGitに含めない。
- `cv_flare.py` は一瞬光る薬きょうを色と連結領域から抽出し、主成分で角度を測る。`cv_catchlight.py` は虹彩の小さな反射と下まぶたの光の分布を別に扱う。差を測るときは原版とCGのそれぞれのまぶた位置を参照する。
- `read_rim.py` は保存した実物のメッシュと金具を投影する。`read_farewell.py` はまぶたの間隔、`arc_probe.py` は動く反射物の位置、接触、床との距離と顔の再投影を検査する。`brace_probe`、`pleat_probe`、`floor_probe`、`cuff_probe`、`hand_probe`、`action_probe` には `カット:版:1` を指定。1は全整数フレーム。服の縫い合わせ部分と実際に避けたい交差を分け、保護した縫い代の外を検査する。これらは対象にした面・頂点の検査で、全オブジェクトとフレーム間補間の無干渉証明にはならない。


### マスクの縁、まばたきと肩の動きの仕上げ

C32 は最終カメラで、目とマスクを独立に追跡する。同じ場面でもカメラを寄せた後は、古いカメラで計算した腕や表情をそのまま使えない。`stand17` のシーンから、マスクのパーツ、頭の表面と撮影行列を読み取った。角度の異なる試作を経て、`arc19` を初期値に `arc20` を求める。視線に小道具が重なる区間は、目尻側に斜めの境界を設けて姿勢を解き直す。前に出た肩を服が覆うように袖の付け根を調整した。

```text
scene under_steam stand17 stand10 12 32
scene read_farewell 32:stand17
scene read_rim 32:stand17
scene frame_support stand17
fit brace_relax.py arc19 32 reach2 .25 102 11 1.61 .873 .72 0 0 0 1 5 1 2.158 1.25 .834 0 .261 1.59 13.47 1.027 31.1
fit brace_relax.py arc20 32 reach2 .25 99 12 1.61 .873 .72 0 0 0 1 5 1 2.15 1.41 .846 0 .221 1.612 13.41 1.171 18.81 13.4
scene hall_wash angle22 32:54:arc20:water:edge:step5:cuff4:knit4:pool5
scene under_steam stand22 angle22 14 32
scene read_farewell 32:stand22
scene sight_probe stand22
scene arc_probe stand22
```

- `sight_probe` は、目を開いているコマで、カメラから左右の目の表面の細分化後の頂点へ向かう線分と手に持つ小物の三角形の交差を調べる。まばたきの判定と、開いたときの遮蔽判定は別。光の拡散、髪や煙による遮蔽までの試験ではない。
- `stitch_probe` は上着と袖の取り付け部分で面が接続するかを調べる。肩と袖は別メッシュで重ねてある。袖口と小道具の交差を避ける検査とは目的が異なる。
- `cv_rim.py` の再投影差は濃淡と手で指定した基準点に対する距離。原版に写っていない物の奥行きや、画面外の姿を確定するデータではない。演技や質感は必ず試写も照合する。

C32 の `stand24` では同じ `angle22` の肩位置で、古いフードを非表示にして襟の上端を作り直し、肘の内側のひだと手首のリブ編みを調整した。`cv_hall_light.py` は対象のシーンから再取得した領域マスクを使う。次の例では、`cv_rim.py` まではシーンを保存した後に実行できる。最後の3行は対応する連番の描画と `finish.py parts` の後に実行する。

```text
scene under_steam stand24 angle22 16 32
scene read_farewell 32:stand24
scene read_rim 31:stand13 32:stand24
scene sight_probe stand24
scene stitch_probe 32:stand24:1
scene arc_probe stand24
scene plant_masks 26:drain7 31:stand13 32:stand24
python cv_rim.py 31:stand13 32:stand24
python cv_hall_light.py 26:drain7:44 31:stand13:54 32:stand24:54
python cv_flare.py stand24
python cv_catchlight.py stand24
```

### 編集用に移すときの版名の検査

C26 `drain7` と C35 `weep5` の初回の描画シーンは、シーン内の版名がそれぞれ `sideH`、`still7` のままだった。`delivery_scene.py` では該当する2ファイルに限り、シーン全体の既知のSHA-256、描画台帳のハッシュ、描画依頼のカットと版、検査済みの状態、参照元のシーンのハッシュを照合する。すべて一致した場合に限って、新しい編集用コピーのみに元のラベルと今回の版を両方記録する。後続の新規生成では保存時点で版を明記する。未知の組合せで停止した場合は版名を強制変更せず、どれを描画したか再確認する。

## 煙の再利用と再計算

5種類の120枚のOpenVDBを `02_BLENDER/FX` にまとめる。使われている煙は同じ番号のものを複数カットで参照できる。編集時は納品先の `Shots` と `FX` の相対位置を保つ。`portable_cache.py` が元の連番とコピーを照合し、`delivery_scene.py --volume` は各ファイルを参照した実際のシーンを開いて検査する。末端の1フレームでも欠けたら元キャッシュから復旧する。

再実験が目的の場合のみ計算する。元キャッシュのない空の作業領域を指定する。WindowsのVisual Studio 2019 C++ x64 ツールセット14.29、C++17、OpenMP、/MT。`TEMP` フォルダー内のソースハッシュ別フォルダーに自作のDLLを作る。Gitの改行コードによってビルド先が変わる。DLLや書き出したVDBはGit管理しない。

```text
python -B build_flow.py
python -B build_flow.py silhouette
python -B build_flow.py contacts
scene flow sm02 .00245 3 --threads 7
scene flow sm04 .00205 4 --threads 5 --model 2
scene flow sm05 .0575 2 --preroll 108 --threads 6 --model 3
scene flow sm07 .040 3 --preroll 138 --threads 7 --model 5
scene stack_wind sm07 sm08
scene flow sm09 .0071 3 --preroll 0 --threads 7 --model 6
```

計算時の `vortex.cpp` は段階で異なる。`flow.json` の値を優先する。sm02は開発中の版（ソースハッシュ先頭486ced1d6446、元VDBを保持）、sm04は `30b30f7`、sm05は `0d1031b`、sm07は `b70a15f`、sm09は `52f5942` 時点の実装。sm08はsm07を屋外の風に合わせて3Dで移流したもの。現行ソース一式で過去のすべてのVDBとバイト単位で一致する保証はない。

## YouTube用の素材

```powershell
python -B posters.py final
Invoke-HaiScene film @('7','turn9','--open','-w','2160','-s','84','-e','cpu','-f','116','--output',"$env:HAI_PROJECT/Renders/v001/poster-uhd-01/07")
python -B posters.py uhd
python -B publish_materials.py
python -B publish_materials.py --check --final
python -B mixcheck.py final
```

本編の高解像度表紙はC07の116コマ目を2160×3840で再描画。比較版の左右は本編と原作の同一コマを同じ範囲で切り出し、3840×2160の台紙へ配置。比較版の元映像の解像度は1080×1920。投稿案と字幕は `04_YOUTUBE`。表示の倍率、見出しと被写体、字幕の切れ、動画と字幕の終端を確認する。`--final` はファイルを検査し、YouTubeへの投稿操作は行わない。

`mixcheck.py original` は原音とこの字幕を使って先に確認するときの指定。`mixcheck.py final` は `audit.py both` と字幕の検査後に、原音と両方のMP4で同じ測定を行う。FFmpegの `ebur128` フィルターを使い、提示する8,592,000サンプルの範囲でラウドネス、レンジ、トゥルーピークを記録。次に左右を等分で足した場合の平均二乗値を、左右個別の平均二乗値の平均と比較する。対象は全編、１秒単位と台詞字幕の22〜27、41〜44。環境音や音楽を含む。音声の加工や会話だけの分離は行っていない。`qa/v01/stereo-check.json` を技術検査メモと検査要約に使う。

## 科学者の手、姿勢と白衣を再計算する場合

C30は机からスイッチを持ち上げる場面、C33とC34は壁にもたれる同じ人物を別のカメラで捉えた場面。`scene` は上記の `Invoke-HaiScene` の略。保存済みの `chemE` と `carve5`、その時点の映像、原作、ローカルの人物データ、C++ ツールセットを使う。既存キャッシュを消さず、計算をやり直す場合は作業領域を分ける。出力先を空けるために旧版を削除しない。

```text
scene white_slots 34:carve5 30:chemE 33:carve5
python -B cv_smock.py 30:chemE 34:carve5 33:carve5
python -B cv_fiber.py 34:carve5:linen1 30:chemE:linen1
scene read_switchbox chemE
python -B cv_pendant.py original silver1
python -B cv_pendant.py chemE silver1
python -B hand_rise.py silver1 lift2
scene grab_sample topology
python -B build_flow.py cloth_solid
python -B rubber_grip.py lift2 grab3 1.037 10.107
python -B fold_latex.py lift2 grab3 pad4 0 246 .09 .152 .901 7
python -B round_knuckles.py pad4 pad6 1.86 1.313 .832 1.277 .87 .886
python -B palmar_roll.py pad6 pad15 30.76 5.2 1.564 1.694 .84 .174 .496
python -B moulded_rubber.py pad15 pad17 5.17 2.127 8.216 5.371 .694
scene grab_sample pad17
scene oil_stains 30:oil12:8:linen1:pad17 34:oil10:7 33:oil10:7
scene read_switchbox oil12
python -B cv_pendant.py oil12 silver1
scene grasp_probe oil12:30:1 oil10:33:1 oil10:34:1
scene bench_probe 30:oil12:1:1
scene rest_probe 33:oil10:1:1 34:oil10:1:1
scene junction_probe 30:oil12:1 33:oil10:1 34:oil10:1
python -B speech_check.py
scene glass_probe 30:oil12 33:oil10 34:oil10
scene white_slots 30:oil12 33:oil10 34:oil10
```

- C34の袖のしわは、原作の縫い目候補38点の追跡と、カメラから見える白衣の面に対応させた。動きが読み取れない部分は周囲から補間。C33ではこの同じ立体上の変位を利用。C30は別に計算する。
- 赤いボタンと外装のねじは見える区間でのみ基準点にする。ねじは89〜120コマ。計測結果に手首と卓上の条件を加え、持ち上げる速さ、ケースの傾きと手の位置を決める。指と手の甲の折れを抑えるため、目標形状から手の内側への回り込みと指先の厚みを順に解く。`grab3` は力を加えるための目安で、そのまま表示しない。
- `cloth_solid.cpp` の初期解を受け取れる版（SHA-256先頭 `83fd1de47e53`）で、上記5段階の各出力名を `chk03`、`chk04`、`chk06`、`chk15`、`chk17` に置換して別に再計算。各 `Cache/v001/cast/glove_*.npz` の `hand` と、存在する場合は `wrist_change` を比較した。この環境では元のデータを再現。圧縮ファイルの日時や別環境の浮動小数点計算結果は一致しないことがある。
- 手、腕、装具、衣服の継ぎ目、床と机の接触は保存されたシーンを開き直して検査する。手袋単体の自己交差検査と、細分化後の別部品との干渉検査では対象の面が異なる。`glass_probe` は透明レンズと髪の交差を調べる。
- 本描画と各カットの色調整後に `python -B cv_smock.py 30:oil12 33:oil10 34:oil10`。CGの深度と部品に基づく領域を原作にも当てて測るため、姿勢や重なりの違いで別素材の色が混ざる場合がある。顔・手・白衣の実画面も並べて確認する。

## 人物を別の角度から確認する

- `02_BLENDER/Portraits/Hai-no-Machi_Nagi_v01.blend` と `Hai-no-Machi_Scientist_v01.blend`。凪の116コマ目と科学者の45コマ目を基準にする。顔を右から84度、42度、正面、左から42度、84度で撮影する5台のカメラを `01   Five camera angles` 内に置く。
- カメラを切り替えるときはアウトライナーで該当カメラを選択し、3Dビューにカーソルを置いて Ctrl＋テンキー0。F12で描画。SOLID表示では材質の見え方が異なる。各カメラは顔の移動に追従し、顔を振る演技は残す。120コマのシェイプキーと照明を保っている。
- 人物確認用のシーンでは頬や髪の裏側、フードの合わせを補い、設定画の肌と新しい照明で撮影する。人物を基準にした別撮りで、本編の色やセットを再現するには `Shots` 側を使う。汎用アバターとしての他ソフトへの移植、任意のポーズや全天周の見え方は未検証。

```text
scene actor_studio pack release 7,34 10
scene actor_studio verify release 7,34
scene actor_studio render release 7,34 keylight 1200 40 cpu ref 0,-42,42,-84,84
python -B portrait_sheet.py
python -B model_book.py final34 7,34
python -B article_assets.py
```

`actor_studio pack` は出力が存在すると停止する。試作時は `release` の代わりに空いている英数字のラベルを指定し、作業キャッシュ内で行う。目や肌の起伏を撮った `model_plate.py` のC07、C34の表面と陰影は `model_book.py` で本編の同じ時刻と並べる。`article_assets.py` は同じ版の確認用カメラ3台、最初の制作時のr47fとr44jの連番、C07の別撮り、原作、現行連番を使う。記事の挿絵4枚の入力、時刻、寸法、ハッシュは `05_ARTICLE/asset-manifest.json`。単体で見るには草稿と同じ場所に `assets` を置く。

### 顔を回して確認できるようにする

`START_HERE.html` の「人物造形」で凪または科学者を選び、顔をドラッグするか、下のスライダーを動かす。「質感」「形状」「メッシュ」は同じ向きのまま切り替わる。右上の拡大ボタンで現在の向きの絵を原寸で開ける。「本編のこのコマを見る」は凪なら07の116コマ目、科学者なら34の45コマ目に移動する。

`actor_studio verify` の後、次の手順で作る。両方のシーンにある正面と左右42度、84度のカメラを基準に、3度刻みで位置と向きを計算する。人物は固定し、900×1098で質感40、形状24、メッシュ26サンプル。凪と科学者それぞれに57方向×3種類の絵を描く。色用のCPUと他の2種類用のGPUは別のフォルダーを使う。途中から再開する場合、端末、入力と撮影条件が同じときだけ各PNGを再利用する。

```text
scene arc_study studio01 render cpu 7,34 color all
scene arc_study studio01 render gpu 7,34 clay,wire all
python -B arc_gallery.py pack
python -B arc_gallery.py check
```

作業先は `Cache/v001/cast/views/studio01`。閲覧用には `03_GUIDE/Views` のWebPを使う。変換前後の画像と隣り合う角度を照合し、試写ページの作成後に `viewer_check.py --extended` で各方向を実際に表示して確認する。人物の背面や、任意の新しい表情を表示する機能は含まない。

## 編集画面とレンダーの差

`preview_visibility.py` が旧パーツの残りと表示時刻を照合する。時間変化のある部品は1コマずつ両方の値を評価する。元のレンダー可否、形状キー、3D座標は維持し、編集用の保存時だけビューの非表示とキーを同期する。画質の比較とは別に、表示の修正が既存のレンダーへ影響しないかを確認した。

```text
scene preview_visibility editor1 1 36
scene editor_proof view2 2,4,7,8,11,15,16,18,21,22,31,35
scene delivery_scene --read --volume 1-36
```

`editor_proof.py` は初回書き出しのコピーと台帳がある場合の一度限りの比較検査。シーンを入れ替えた後に実行する必要はない。修正版は別ディレクトリで開き直し、画角と時刻を固定してCPUで各コマを描画し、ピクセルを照合する。現行版は `delivery_scene.py` 内の検査で表示設定を確認できる。チェック後の旧版は `Blender/v001/Legacy_delivery` の下に、必要なVDBを相対位置を保って保存する。

## 04 フードを押し上げる姿勢の追加調整

`grip14` の保存シーンを入力とする。手と衣装を計測済みなら `read_drape04` は再実行しない。`Cache/v001/cast/bend04_grip14.npz` の版を照合する。次の例の `bias06` は作成済みのため、新たに解き直すときは別の名を付ける。`--measure` は保存した手直し後の形状を読み直す。

```text
scene read_drape04
python -B cv_drape04.py bias06
python -B cv_drape04.py bias06 --measure
scene drape04 bias06 1,45,70,103 504 10
scene elbow_probe bias06 all
scene hand_probe 4:bias06:1
scene hood_probe bias06 1
scene raglan_probe bias06 1
scene junction_probe 4:bias06:1
```

外縁の誤差は、原作の縁が見えている前屈時間だけを対象に、右の袖の1〜36、左の袖の1〜49コマで算出した。各断面から外端の投影点を取り、その高さにある原作の輪郭と比べた。面の交差は120コマを対象とし、フードと指、手と膝、袖と体などを確認する。マスキングや見え方の問題は別途原作と並べて確認する。


## 19 キャスターの口元と机上の手

`wrap_19.npz` の全120コマの特徴点を使う。初めに原版と `read14` の計測用データを作成する。顎と唇の元の動きは保ち、見える歯の高さ、唇の内側の色と、下唇より奥で動く舌の面を調整する。目の反射光と首の陰影もスタジオの照明に合わせる。

```text
python -B cv_anchor_mouth.py read14
scene on_mic radio4 .81 .14 .391 .557 .177
scene film 19 radio4 -w 1080 -s 30 -e cpu -f 10,32,58,87,93,117 --open --region 0.134,0.363,0.41,0.538
python -B cv_anchor_mouth.py radio4 0.134,0.363,0.41,0.538
scene desk_rest wire02 6.5 7.23 2.838 1.77
scene speech_probe wire02
scene hand_probe 19:wire02:1
scene desk_probe wire02 1
python -B renderbatch.py 19:wire02:46
python -B finish.py parts 19
python -B cv_broadcast.py wire02
python -B cv_anchor_mouth.py wire02
```

`radio4` の全画面を見た段階で指の間隔と手首の細さが残ったため、`desk_rest.py` で両手の指を寄せ、手首の厚さと手のひらが紙に届く高さを補正した。計測では左右ごとに手の最下点を基準にし、7.1 mm 上までの候補を取る。手全体が持ち上がる場合に、固定の高さを下回る頂点がないことを接地成功と扱わない。

`desk_check.py` は初回の演技用の検査で、非表示の旧パーツを含む改訂後のシーンには適用できない。`desk_probe.py` は本編に映る袖、手指と原稿の間隔を確認する。口元の濃度は唇の上下の特徴点から補間した領域で採る。狭い口の開きを数画素で測るため、計測を発音や台詞の意味の正しさに読み替えない。

## 36 扉から差す光

`ebb5` から歩行・扉の軌道を引き継ぎ、足元と戸口の逆光を変更。床と靴底、敷居、左右の扉と体の最短距離を計測する。扉の開きは原版と完成映像の同じ列・高さで得た光の帯の幅を比較する。以下の最後のコマンドは本編の全編書き出し後に実行する。

```text
scene daybreak36 gilt09 113,47,28,63,81,15,93 342 14 10.5 .291 .189 2.37 4760 .742
scene threshold_probe gilt09
python -B aperture_track.py
python -B aperture_track.py gilt09
python -B aperture_track.py final
```

## 隣接コマと発光の確認

`motion_review.py` は原版と本編を別々に復号して計測する。フレームの変化量は288×512へ縮小した結果。表の `burst` は近傍との相対差、`flash19` は一度変わってすぐ戻る部分を19×19画素でならした局所差。着地の手、金網、照明と文字の切り替えでも数値は大きくなる。カット内の前後の実画面で理由を調べ、原作にもある変化や演出を誤って補間で消さない。カット番号は1から、通しの `abs0` は0から数える。

```powershell
python -B motion_review.py source
python -B motion_review.py final
python -B cv_burst.py final
```

## オフライン試写ページ

2本の映像と編集用データを作り、`audit.py both`、`parallel_check.py`、`edit_check.py`、`mixdown_check.py`、`motion_review.py final`、`publish_materials.py --check --final`、`mixcheck.py final` とシーンの再読込検査を済ませる。人物比較・投稿用ファイル・記事の配置後に次の順で実行する。

```powershell
python -B concordance.py
python -B screening_room.py
python -B viewer_check.py --extended
```

- `concordance.py` が原版、動画とシーンのハッシュを検査記録へ照合。`README.txt`、Blenderの編集手順、技術検査の要約とCSVを作る。カット表はExcelで開けるUTF-8のBOM付き。終了時刻の境界には次のカットの先頭を記載した。両端を含む先頭・末尾の番号と混同しない。
- `screening_room.py` は完成映像からカット別の静止画を1枚ずつ選び、一覧用の画像ファイルを作る。元のテンプレートは `cg/screening_room.html`。試写するファイルは `Exports/v001/START_HERE.html`。このファイルと5つのフォルダーを同じ階層に保つ。一部のみをコピーした場合はMP4を直接開く。
- 「重ねる」は比較版の左右を同じ位置に表示する。Bで左右表示と行き来できる。境界を左右にドラッグするか、境界にフォーカスを置いて矢印で1%、Shiftと矢印で10%ずつ動かす。原作だけにするには「原作」、CGだけにするには「3DCG」。再度押すか境界をダブルクリックすると中央に戻る。キーボードではHome、End、Enterで0%、100%、50%に移動する。
- ブラウザー検査はPythonのPlaywrightとMicrosoft Edgeを使用する。検査中のブラウザーだけを消音・オフラインとする。画面幅は320〜1,440ピクセル、コピーのテストは試験用のメモリーだけを使う。キー操作、最終カットのループ、字幕、端末サイズの切り替えにも対応。実機のスピーカーやGoogle Driveのストリーミングは検証対象外。
- `viewer_check.py --extended` は人物2人×3種について全角度の表示先、各1方向の表示画素、隣の角度、本編への移動先を調べる。追加の `python -B viewer_arc_proof.py` は同じHTMLの検査記録を読み、342枚すべての表示画素を照合する。さらに、1回8操作で角度を連続して変え、最後に指定した絵を確かめる。検査結果は配布先の外の `qa/v01/output/playwright/START_HERE-<ハッシュ先頭12桁>/arc-check-*.json` へ別保存する。
- 表示倍率1倍で画面全体を撮り、キャンバスの上下左右をそれぞれ最も近い整数に丸めて切り出す。CSSの小数座標を外側に丸めると細かい線模様がずれるため。対応するWebPを表示寸法に縮小し、幅・高さの中央約3分の2で色の平均絶対差が7階調未満、かつ前後3度のどの隣接画像よりも小さいことを確認する。端の角度では隣は一つ。オフライン画面での検査であり、顔の類似度の判定には使わない。
- 試運転は `--rehearsal` に試写ページ生成では作業用Scratchフォルダー、ブラウザー検証では試写HTMLの位置を渡す。試運転用のページは旧カットと絶対パスを含むので配布しない。一般向けのサイト公開も自動アップロードもない。


## 第32カットの発光・手袋・左手

stand24 のシーン、色調整済みのカットと記録から出発する。前の指定にある stand24 は比較対象として残し、今回の編集には `reel.py` の ember05 を使う。以下の `BL` は本書のバックグラウンド起動で当該スクリプトを指定し、`--` の後に引数を渡す操作の略記。

```text
python -B cv_burst.py source stand24
python -B cv_pad.py measure source stand24
BL read_thumb.py stand24
python -B cv_pad.py pose bind1 6 7.25 3.0 2.95 .86 17 1.13
BL two_beats.py ember05 - 456 11 184.5 16.3 1.013 5.421 1.376 1.277 7.216 bind1 .956 .87 .85
BL hand_probe.py 32:ember05:1
BL action_probe.py 32:ember05:1
BL brace_probe.py 32:ember05:1
BL cuff_probe.py 32:ember05:1
BL pad_probe.py ember05 1
BL read_farewell.py 32:ember05
BL sight_probe.py ember05
BL read_rim.py 32:ember05
BL arc_probe.py ember05
BL plant_masks.py 32:ember05
BL stitch_probe.py 32:ember05:1
BL floor_probe.py 32:ember05:1
python -B renderbatch.py 32:ember05:54
python -B finish.py parts 32
python -B cv_burst.py ember05
python -B cv_pad.py measure ember05
```

`bind1` は親指の形状と適用対象の識別子。使用済みなら生成済みのソースとハッシュを確認し、計算を変えるときは新しい識別子を採番する。閃光のある2コマは指の比較対象に含めない。`cv_pad.py` は画像内の指先の長軸を測定し、`support_pad.py` がその差と元の断面を使った立体形状を適用する。`glove_panel.py` が手袋に布、縫い目としわを補う。調整値の選択はこの場面に限り、他の手袋や指の角度に転用しない。全編の合成後には `python -B cv_burst.py final` で同じ発光を再確認する。

## 第30カットの手指と手袋を仕上げる

上の白衣とスイッチで作成した `oil12`、`pad17` が必要。以下の `scene` もバックグラウンドの Blender で同名の .py を実行する表記。`span7` を適用して手首まで連続した `satin06` を作る。先に作った比較用シーンと各測定ファイルは残す。

```text
python -B cv_splay.py
python -B cv_mitten.py oil12
python -B thenar.py pad17 loft2 .837 .582 .723 .495 .25
python -B pincer.py loft2 span7 .917 1.039 11.7 7.3 .063 .24 .184 12.84 3.7 49.89 6.47 6.282
scene grab_sample span7
scene mitt satin06 span7 5.847 .254 .439 1.289 .948 1.076 .823 .962 2.661 7.282 12.71 5.468
scene grasp_probe satin06:30:1
scene casing_probe satin06 1
scene bench_probe 30:satin06:1:1
scene junction_probe 30:satin06:1
scene glass_probe 30:satin06
scene read_switchbox satin06
scene white_slots 30:satin06
python -B cv_pendant.py satin06 silver1
python -B cv_splay.py oil12 satin06
python -B renderbatch.py 30:satin06:54
python -B finish.py parts 30
python -B cv_smock.py 30:satin06
python -B cv_mitten.py satin06
```

`cv_splay.py` の画面内の目印は、元の黒い指の先が見える小領域を探すためのもの。画像から輪郭を抽出できたコマに限り、立体の制御点を投影した座標との差を測る。`cv_mitten.py` の幅には重なった指も入るので、先端の位置が一致したかを幅だけで判断しない。袖の折り返しの重なりと、手袋の指が同じ手に食い込む不具合は別々に検査する。

## 第25カットの留め具から柵をくぐる姿勢まで

元の `sideJ` のシーンを残してある。次は新しい作業領域での組み立て順。`Invoke-HaiScene` は上記のBlender起動用関数。動きの最適化には Visual Studio の x64 C++ ビルド環境が必要。測定に使った手の形状、腕の変換、観測結果はローカルに置く。既存のキャッシュと書き出しを変更しない。

```powershell
Invoke-HaiScene read_unclip @('sideJ')
python -B cv_unclip.py
python -B cv_unclip.py sideJ
python -B cinch_route.py thread1
Invoke-HaiScene cinch_scene @('thread1','thread1','raw')
Invoke-HaiScene read_straps @('thread1')
python -B press_cinch.py thread5 .687 .84 19
Invoke-HaiScene cinch_scene @('thread5','thread5')
Invoke-HaiScene waist_probe @('thread5')
Invoke-HaiScene inseam25 @('woven02','thread5')
Invoke-HaiScene waist_probe @('woven02')
Invoke-HaiScene cinch_probe @('woven02','1','120')
Invoke-HaiScene cinch_sleeve @('woven02','1','54','1')
Invoke-HaiScene chute_probe @('woven02','1')
Invoke-HaiScene wire_probe @('woven02','1')
Invoke-HaiScene hand_probe @('25:woven02:1')
Invoke-HaiScene read_unclip @('woven02')
Invoke-HaiScene read_straps @('woven02')
python -B cv_unclip.py sideJ woven02
python -B press_cinch.py --check woven02 thread5
python -B renderbatch.py 25:woven02:44
python -B finish.py parts 25
```

- `cv_unclip.py` の探索枠は原作を見て決め、各枠内の暗い布の重心をOpenCVで測る。1〜39コマ目のうち手が隠れたりコントラストが不足したりした箇所は除いた。右と左は演者から見た側。手のひらと指を投影した代表点との距離には、指の曲げ方による差も含まれる。
- `cinch_probe.py` で両手と留め具・帯など12組の部品群の交差を調べる。`press_cinch.py --check` の間隔は、同じ側の部品を指定方向へ投影して0.24mm間隔で計測した近似値。握りを保つ1〜12コマ、留め具を離す13〜18コマ、肩ひもを引く19〜34コマ、指を離す35〜39コマに分ける。
- `waist_probe.py` の最後の値は、最初の姿勢に戻した上着の面の高さで比較する。裾の底が約−35mm。ズボンが袖や柵に触れないかは `wire_probe.py` 、肩ひもと接触しないかは `chute_probe.py` で別々に見る。`woven02` では両者とも120コマを調べる。服を縫い合わせる部分や意図した重ねを含めて、全身のすべての面の交差がゼロという意味ではない。

## 納品フォルダーの検査

`python -B receipt.py --inspect` は書きかけの版でも使える。最終検査には本編・比較、編集タイムライン、全シーン、投稿用資料、記事素材に加え、`concordance.py` と `screening_room.py` の出力、`viewer_check.py --extended` の成功が必要。

```text
python -B receipt.py --seal
python -B receipt.py --check
```

前者は納品先に `SHA256SUMS.txt` を一度だけ保存する。後者は実体を読み直し、一覧自体を除いたすべてのファイル名、サイズとSHA-256を検査用の記録にも照合する。出所不明のファイルを含む場合や、リンクや再解析ポイントが置かれた場合は先へ進まない。検査後の別版には新しい保存先を使う。

## 手と衣装の比較と技術検査の記録

書き出し前に `python -B release_report.py --preflight` を実行すると、描画とファイルの検査まで進んだカット数とコマ数が分かる。完成時には、全カットを描画してから試写ページを作る前に `python -B portrait_board.py final actions` を実行する。04、25、30、32の5時点で比較するため、調整前の grip14、sideJ、oil12、stand24 の本番解像度のコマが必要。

編集用の各シーンを本当に編集先から再描画できるか、次のコマンドで試す。設定は起動中のBlender内だけで変更される。カット単位で指定してもよい。試写画像、検査値と3枚の比較表は `qa/v01/render-from-edit` に置く。同じPCでの色調整前の小さな試写であり、別PCの動作や全コマの一致を検証するものではない。

```powershell
python -B portable_proof.py (1..36)
python -B portable_proof.py check
```

`match.py final --full`、`motion_review.py final`、`parallel_check.py`、`audit.py both`、編集・再生検査と `receipt.py --seal`、`receipt.py --check` を終えた後、`python -B release_report.py` で軽量な検査要約を出力する。検査対象の動画や編集シーンと同じ版であることを確かめ、公開範囲に入れない原素材と検査中の一時ファイルはローカルに保つ。

## 01〜03　空の光、跳躍と着地

旧シーンは順に `r45e`、`fold8`、`rise8`。OpenCVを利用する通常のPythonに加え、空の色の変換にOpenColorIOを使う。Blender 5.1の `datafiles/colormanagement/config.ocio` と同じ環境を参照する。検証環境では `python -m pip install --no-deps --target "$env:HAI_PROJECT/Cache/v001/tools/ocio" opencolorio==2.6.0` で制作先に分けた。既存の環境でモジュールが読める場合は追加不要。

```powershell
Invoke-HaiScene rooftop_view @('1','2','3')
Invoke-HaiScene cuff_geometry @('survey','2:fold8','3:rise8')
python -B cv_twilight.py fit glow1
Invoke-HaiScene reknit @('1:eve04:sky','2:eve06:sky','3:eve06:sky')
Invoke-HaiScene launch_probe @('eve04')
Invoke-HaiScene rooftop_view @('1:eve04','2:eve06','3:eve06')
Invoke-HaiScene cuff_geometry @('1','3:eve06','2:eve06')
Invoke-HaiScene pov_probe @('eve06','1')
python -B renderbatch.py 1:eve04:34 2:eve06:39 3:eve06:36
python -B finish.py parts 1 2 3
python -B cv_twilight.py compare glow1 1 2 3
```

形状や照明を再調整する際は新しいテイク名を使う。`Cache/v001/rooftop` の手首とカメラの計測結果を保存し、シーンの識別子を検証する。空の比較には新旧両方の色調整済みファイルが必要。推定とは別のコマを復号し、原作と新旧テイクの3点で共通して空が見える位置に限定する。帯の測定結果から画面全体や人物の再現度を推定しない。

## 10　屋上を走る凪の輪郭

`view5` のシーンと色調整済みカット、`cloth_10_r52e.npz`、`profile_10_x1.npz` を保存してから調整した。顔の小さな横走りで、目の位置を基準にする。髪と一緒にフードや建物まで測らないよう、目より上で帯を2つに分ける。先端の位置と毛束の太さは異なる指標なので、試写でも判断する。

```powershell
Invoke-HaiScene dash_read @('view5','show')
python -B cv_updraft.py measure
Invoke-HaiScene rooftop_view @('10:view5')
python -B cv_twilight.py dash glow2
Invoke-HaiScene crosswind @('wind06')
Invoke-HaiScene hand_probe @('10:wind06:1')
Invoke-HaiScene air_probe @('10:wind06:1')
Invoke-HaiScene stride_probe @('wind06')
Invoke-HaiScene dash_read @('wind06')
Invoke-HaiScene rooftop_view @('10:wind06')
python -B renderbatch.py 10:wind06:49
python -B finish.py parts 10
python -B cv_updraft.py check
python -B cv_twilight.py compare glow2 10
```

風による後ろ髪と前髪の曲がり、リュックの金具やベルト、握りから跳躍に移る親指の開き、足首の見え方を変更。足の接地と顔位置に使う関節は引き継ぐ。`wind06` では手の内側や左右の交差、荷物・腕・脚など25組の重なりを確認する。最後の2つの確認は映像化の後に行う。髪の長さは原版から取った同じ目の座標を起点にする。動きに合わせて毛束を調整したため、未知のカットでの精度を示す値にはならない。


## 28　科学者のゴーグルと口元

ゴーグルと顔の位置を選び直すと、光源の測定も変わる。初めに `lens14` のシーンと調色後の映像を保存し、その版で光線と原作の対応を取る。頭を伏せるときに反射する発光部の係数を33時点で推定し、残りを滑らかにつなぐ。レンズ面上の3,025点を同じ順序で扱う。図面はシーン内にあるものを引き継ぐ。次の例は新しいフォルダーでの作業順。保存済みのファイルを再確認するなら、造形と描画を省く。

```powershell
Invoke-HaiScene visor_rays @('lens14','show')
python -B cv_visor.py show
python -B cv_visor.py fit
Invoke-HaiScene glasswork @('mica03')
Invoke-HaiScene visor_rays @('mica03')
Invoke-HaiScene visor_probe @('28:mica03:1')
Invoke-HaiScene junction_probe @('28:mica03:1')
Invoke-HaiScene smile_check @('mica03','1')
Invoke-HaiScene switch_probe @('mica03')
Invoke-HaiScene bench_probe @('28:mica03:1:1')
Invoke-HaiScene latex_probe @('mica03','1','1')
python -B renderbatch.py 28:mica03:54
python -B finish.py parts 28
python -B cv_visor.py check
```

`smile_check.py` が調べるのは歯列と口の外側、奥の面、歯列の接続していない面同士の交差。`cv_visor.py check` が比べるのは同じ光線に対応する位置で色がしきい値を満たすかどうか。光る箇所を画面上で均一に数えた面積とは異なる。係数を直接求めなかった87コマも、同じ動作内で補間した結果である。

## 06　追手の視線とマスク

`r50b` のBlenderシーンと調色済みカットを保存した状態で、新しい解析先に対して実施する。原作と同じ縦1,920px。正面寄りの3コマ（1、63、120）のレンズの縁を目視で合わせ、間を双方向追跡する。計測対象には瞳そのものを含めない。

```powershell
python -B cv_patrol.py follow
python -B cv_patrol.py reflection
Invoke-HaiScene patrol_probe @('r50b')
python -B cv_patrol.py before
Invoke-HaiScene crosslight @('amber06')
Invoke-HaiScene breach_probe @('amber06','1','6')
Invoke-HaiScene patrol_probe @('amber06')
Invoke-HaiScene patrol_clearance @('amber06')
python -B renderbatch.py 6:amber06:42
python -B finish.py parts 6
python -B cv_patrol.py check
```

解析値と各版の照合は `Cache/v001/cast/crosslight01`。旧モデルで小道具が目を遮るコマを特定し、腕と手先、目の周りの形とレンズの表面を作り直す。カメラから4つの瞳までの光線で透明な窓を除外した検査と、同じコマで保護面が目元の9部品に食い込まないかの検査を分ける。後者には眉のカーブを厚み付きの面に変換して含める。`breach_probe` は扉・壁・足元を調べる。最終的な反射の強さは映像の目視と各窓内の輝度で確認する。

`amber06` では `finish.py` が空と人物の間で調色を変える。固定の位置と勾配を使い、まばたきで周囲の明るさが変わるのを避けた。`cv_patrol.py check` は調色済みMP4のSHA-256をファイル名に含めて検査結果を保存する。配布時に `model_readback.py` が同じダイジェストの計測を参照する。

## 24　髪、襟足、振り向く肩

`sideI` のBlenderシーンと調色済みカット、`cv_profile.py` の横顔の追跡結果 `profile_24.npz`、煙の `sm08` が必要。既存の観測ファイルがあれば別の素材を同じ場所に置かない。中間シーンは `gale01`。肩と袖の断面を接ぐときは一周48点の対応を左右別々に合わせる。

```powershell
python -B cv_nape.py show
python -B cv_nape.py drive
Invoke-HaiScene look_back @('gale01')
Invoke-HaiScene read_tailoring @('gale01','24')
Invoke-HaiScene read_yoke @()
Invoke-HaiScene rain_yoke @('gale07')
Invoke-HaiScene horizon_probe @('gale07','1')
Invoke-HaiScene hand_probe @('24:gale07:1')
Invoke-HaiScene junction_probe @('24:gale07:1')
python -B renderbatch.py 24:gale07:44
python -B -c "from finish import Cut,render_cut;render_cut(Cut(24,'gale07',44))"
Invoke-HaiScene read_drape24 @('sideI','gale07')
python -B cv_drape24.py drive
Invoke-HaiScene coast_knit @('mist03')
Invoke-HaiScene coast_detail @('mist04')
Invoke-HaiScene read_drape24 @('mist04')
Invoke-HaiScene horizon_probe @('mist04','1')
python -B renderbatch.py 24:mist04:48
python -B -c "from finish import Cut,render_cut;render_cut(Cut(24,'mist04',48))"
python -B cv_jersey24.py read
Invoke-HaiScene read_hold @()
python -B cv_hold.py
Invoke-HaiScene salt_air @('harbor03')
Invoke-HaiScene read_drape24 @('harbor03')
python -B cv_jersey24.py fold
Invoke-HaiScene sea_fold @('harbor06')
Invoke-HaiScene read_drape24 @('harbor06')
Invoke-HaiScene horizon_probe @('harbor06','1')
Invoke-HaiScene hand_probe @('24:harbor06:1')
Invoke-HaiScene junction_probe @('24:harbor06:1')
python -B renderbatch.py 24:harbor06:48
python -B finish.py parts 24
python -B cv_drape24.py check
python -B cv_jersey24.py check
python -B cv_hold.py check
```

`read_yoke.py` は手首の位置と上着の下のズボンを取得し、`look_back02/clearance.npz` を確認する。31と32のマスクを測る `read_rim.py` とは別の処理。服が腕の内側で交差したら袖の起点を見直す。装飾の縫い目が古い袖の位置に残ることもある。画像の肩・袖・髪の誤差は原作の同じ帯を調整にも利用した結果であり、未使用のカットへの適用精度は測っていない。

`sideI` と `gale07` に加えて、いったん袖の形を合わせた `mist04` も残す。`look-back.json` は当時の明るさによる推定記録。`cv_nape.py check` は当時の記録を書き換えるため、現行版は上記の３検査で確認する。カット別の `sleeve-…` は同じ高さの三角形を投影した外縁、`knit-…` は服の６領域における色の違い、`cuff-…` は袖の下に見える手の高さを記録する。肌色推定が働かないコマを高さ０にしない。カット別フォルダーで元の観測を作り直す場合は、同じ名前で異なる入力を混ぜず、依存するハッシュを確認する。

## 26　倒れた警備兵の頭と装具

`drain7` の本番シーンと調色済みカット、`sm09` の煙、原作を保存した状態で行う。`read_guard26.py` は警備兵の親子関係を使って目、耳、鋲、留め具を取り出す。原作の最初のコマで指定した４点を双方向に追い、近くに似た反射がある鋲は原寸に戻して再確認する。投影位置は本人の特徴や奥行きの正解を与えない。

```powershell
Invoke-HaiScene read_guard26 @('drain7')
python -B cv_guard26.py
Invoke-HaiScene buckle @('resin06')
Invoke-HaiScene read_guard26 @('resin06')
Invoke-HaiScene passage_probe @('resin06','1')
Invoke-HaiScene hand_probe @('26:resin06:1')
Invoke-HaiScene plant_masks @('26:resin06')
python -B renderbatch.py 26:resin06:44
python -B finish.py parts 26
python -B cv_hall_light.py 26:resin06:44
python -B cv_guard26.py check
```

編集用シーンをこの後に再作成するときは、旧シーンと相対参照する煙の組を保持する。`delivery_scene.py --volume` で保存したシーンを開き直し、再生位置によって各フレームのVDBが読まれることを確認する。`portable_proof.py` の対象にも24・26を再指定する。

## 本編と編集用素材の全コマの照合

`edit_bin.py` の後で `frame_match.py` を実行する。本編は頭から通して、編集用のカットは1つずつ復号する。FFmpegの `framehash` で横1,080×縦1,920、YUV 4:2:0の3平面、1コマ3,110,400バイトのSHA-256を出し、同じ時刻のデータを全4,296コマで照合する。フレーム自体は保存しない。結果は作業領域の `qa/v01/presentation.json` に出る。相違があれば先頭の該当カットと1始まりのコマ番号を確認する。BlenderがRGBに変換した編集タイムラインの両端72枚は別途 `edit_check.py` で調べる。

## 本編の造形検査を読み戻す

`speech_check.py` は33・34の開口と閉口を台詞の区切りで検査する。検査結果は2つのテイク名を含む `qa/v01/face/words-33_oil10-34_oil10.json` に保存し、旧版を残す。口の上下の制御点の距離を画面上で測るため、歯や影を含む映像や音声の聞き取りは別に確認する。

06、10、24、28の比較計測を終え、本編を音付きで連結してから次を実行する。カット29の推定瞳中心は、`gaze_track.py` を引数なしで実行して得た原作の観測表も必要。計測表はローカルの `qa/gaze` に残す。

```powershell
python -B gaze_track.py final
python -B model_readback.py
```

左右の目を個別に測って120コマの表にする。原作と完成映像を再度復号し、保存した表と照合する。距離は横405pxに縮小した時の値。06、10、24では横1,080pxで測る。28は曲面の同じ点で光っているかを比較する。`concordance.py` が案内用の検査メモを、`release_report.py` が検査要約を作る際に、同じ処理で数値を読み直す。

## 技術検査後に見る比較資料

原作・旧テイク・本編用の連番を用意し、`reel.py` の版を照合する。次のコマンドは本編解像度の連番を使う。調色後の仕上がりは動画で確認する。試作時の仮画像をここに流用しない。

```powershell
python -B portrait_board.py final actions
python -B portrait_board.py final rooftop
python -B portrait_board.py final optics
python -B portrait_board.py final glance
python -B portrait_board.py final scientist
```

`03_GUIDE` の `Action_Comparison.jpg`、`Rooftop_Comparison.jpg`、`Visor_Comparison.jpg` は各5時点。最初の2枚は手、衣装、髪と姿勢、3枚目はゴーグルと口の動きを確認する。`Glance_Comparison.jpg` は追手の目元、振り向く凪の髪と袖、通路の警備兵の7時点を比べる。`Scientist_Current_Comparison.jpg` は発話のカットも含む。試写ページの人物資料にある画像と対応させる。
