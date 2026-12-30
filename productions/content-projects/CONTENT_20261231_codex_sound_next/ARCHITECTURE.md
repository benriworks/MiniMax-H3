# 「このボタン、何が起きる？」制作構成

[流れの図](ARCHITECTURE_DIAGRAM.md) ／ [履歴と状態](RESUME_AND_KNOWHOW_JA.md) ／ [映像再編集](film/README.md)

## 境界

この案件で作ったPythonとGLSLは、保存済みの6音から映像と試聴資料を組み立てるオフライン工程である。Studioの共通処理から企画CLI、字幕の保護語、文節とフォントを参照する。アプリ本体、外部サービスの設定、配信処理は変更しない。生成モデルに音を依頼する工程は初回の素材準備で完了し、原音があれば以後のAPI呼び出しは不要。

- 企画は [studio](studio/README.md)。タイトルと説明は [posting](posting/) に分ける。採用・公開の状態は案件履歴に記載。
- 効果音の発注内容、発音位置と原音のハッシュは [sound](sound/README.md)。WAV・プロジェクト継続用ファイルはE上で保持し、編集は48 kHzステレオWAVを読み取る。
- [buttons.py](film/buttons.py) と switch.glsl は発光、押し込み量、材質、カメラを時刻から求める。同じ72枚をA/B/Cに利用。v002の俯瞰で2回押す場面だけ追加の連番を作成した。
- [vehicle.py](film/launch/vehicle.py) は船体・主翼・尾翼・コックピットと3基のノズルを三角形へ変換。[render.py](film/launch/render.py) が星空・惑星と機体をHDRバッファに描画。投影したノズル位置とカメラ方向から炎を置き、ブルーム、発光、階調変換後に縦1080×1920へ縮小する。カット先頭は本編の648コマ目、点火は60コマ先。コマは0始まり。
- [mix.py](film/mix.py) は1コマ1,600サンプルで発音を配置し、マスター・発進の3トラック・配置台帳を出力。[edit.py](film/edit.py) はマスターの実波形を参照し、ヘッドラインと説明、合成、MP4化を担う。字幕の表示文字列と枠は各版の captions.json に出力。発話原稿は空。
- [thumbnail.py](film/thumbnail.py) は最初のボタンから投稿画像を独立して作成する。[記事用スクリプト](article/prepare_listening.py) はWAVとトラック、記事草稿を入力にして波形図、単音試聴、トラックの聞き比べを用意する。
- [check_release.py](film/check_release.py) は完成MP4と編集台帳を読み、全フレームのデコード、比較区間の画差、発光フレーム、音声の相関と音量を検査する。目視と試聴は別に行う。

## 保存と再実行

メディアルートは E:/CodexMedia/Projects/CodexSoundNext20261231。Source、Audio、Frames、Renders、Exports 内で版を区別する。v001の原音・連番をv002でも使い、変更したカットを別のパスへ追加する。公開可能なコードと検証値だけをGit管理する。作り直す際は原音のコピーを持つ空の別ルートを用意し、同じ版構成で実行する。素材はcloneに付属しない。音声再生成や別PCでのGPU出力のビット一致は保証していない。
