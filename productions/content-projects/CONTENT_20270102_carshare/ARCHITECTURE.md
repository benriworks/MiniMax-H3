# カーシェアの鍵、どこにある？　縦動画の制作構成

2027-01-02 ／ carshare_short v003。予約を済ませた人が三井のカーシェアーズのホンダ ヴェゼルを借りて返すまでを、1,296フレームで紹介する。工程の接続は[構成図](ARCHITECTURE_DIAGRAM.md)、時間の根拠は[編集レビュー](EDITING_REVIEW_JA.md)を参照。

## ファイルの責務

| 工程 | 入力と処理 | 残す結果 |
| --- | --- | --- |
| 素材選定 | 旧編集の参照先を手掛かりに、実写はカメラ原本、俯瞰は4K完パケから [ingest.py](ingest.py) で範囲を指定。元の音声と位置情報はプロキシに入れない | Cache/v001 の30fps、2880×1620のMJPEGと selection.json。原本の位置、容量、SHA-256はローカルの Source/v001/camera.json |
| 縦再編集 | [portrait.py](portrait.py) で焦点位置と幅を補間し16種類の文字画面と22カットを独立制御。共通の editorial_captions と実フォントで行と安全域を検査 | Renders/版/film.avi、layout.json、Exports/版/thumbnail.jpg |
| 音 | [当初の原稿と曲の指定](script.json)、[読みの訂正](pickup.json)、[採用区間](sound/edit.json)。Soundの日本語2テイクと曲1本に、実写から抽出した短い音を重ねる。[mix.py](sound/mix.py) が素材のハッシュを照合 | Audio/v001/mix.wav。3版共通。発話の最終形は [SRT](posting/japanese.srt) |
| 出力・検査 | [encode.py](encode.py) が映像と音を0秒から合わせてH.264/AAC化。映像はRec.709、音はステレオ48kHz。全コマ復号、音の相関、ffmpeg-skill、音量測定を実行 | Exports/版 の本編と軽量版。Renders/版 とその review 内に qc.json、shorts.json、確認シート |
| 付属品 | [stills.py](article/stills.py) で横長のまま切り出し、[package.py](package.py) で記事、画像3点、投稿文、字幕を照合 | Frames/v002/article、Exports/版/article.zip、Renders/版/delivery.json。記事は下書き、Driveは試写用の5点のみ |

## 同じ素材での再編集

Windows、Python 3.12.2、OpenCV 4.11.0、NumPy 1.26.4、Pillow 12.3.0、SciPy 1.13.0、BudouX 0.10.2、FFmpeg 8.1.2、NVDEC/NVENC、ffmpeg-skill。フォントはリポジトリ内の studio/public/template-assets/NotoSansJP-Variable.ttf。ソースだけのcloneには映像、WAV、非公開草稿は付属しない。

リポジトリ直下で、既存の E 上の Cache/v001 と Audio/v001/mix.wav を使う。v004 は未使用の場合の例。画を変更したらレビューをやり直し、版を再利用しない。軽量版の検査は新規の review ディレクトリで行う。

```powershell
$job='productions/content-projects/CONTENT_20270102_carshare'
$media='E:/CodexMedia/Projects/CarShareShort20270102'
$ver='v004'
if ((Test-Path "$media/Renders/$ver") -or (Test-Path "$media/Exports/$ver")) { throw '新しい版を選択' }
python -B "$job/portrait.py" $media $ver preview
python -B "$job/portrait.py" $media $ver render
python -B "$job/encode.py" $media $ver encode qc
python -B "$job/encode.py" $media $ver review encode qc
python -B "$job/package.py" $media $ver
```

最後の工程はローカルの article/mitsui-carshare-key.mdx と抽出済み画像が必要。再取込する場合は未使用の別メディア基点に Source/v001 を用意し、ingest.py に「カメラ原本のフォルダー」「4K完パケ」「新しい基点」の順で渡す。音の復元は[音声編集記録](sound/README.md)を参照。別環境での再レンダーは未検証。動画への反映や公開を自動で行う機能はない。
