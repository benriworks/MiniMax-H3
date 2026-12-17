# PHP 12月解説の検証と別出力での再編集

対象は2026年12月18日に制作したv01、v02とレビュー候補v03。コードは個人forkの `codex/php-dec-20261218` にこの文書と一緒に保存した版を使う。分岐元は `a511022f61ccccba08fd02d1d90e371e78041935`。媒体側は無視対象のため、cloneのみでは再編集できない。

## 準備

- Windows、Python 3.12.2、FFmpegとffprobe 8.1.2、書き出し時はH.264 NVENCを使用。OpenCV 4.11.0、Pillow 12.3.0、NumPy 1.26.4、BudouX 0.10.2、Playwright 1.58.0、markdown-it-py 4.0.0。実行時の版とNoto Sans JPのパス・SHA-256は[検査記録](qc-v03.json)にある。テキストはWindowsのチェックアウト時の改行でハッシュを取得した。共通コードの照合で差が出た場合は版と改行を確認する。
- [入力台帳](media.json)は冬服デュオの既存MP4と音楽を提供する作業ツリーからの相対パス。女性の案内と懸念、男性の質問v02と納得の4本、各124フレーム。人物映像の新規生成はない。音楽は explanation_v1、Content ID登録なし。
- [引用台帳](captures.json)の原本と抜粋、[依存記録](dependencies.json)の変更履歴原本と音声31本を媒体側で保持する。音声は `voice/台詞ID/` ごとに音声だけでなく受付と検証用ファイルも必要。音声入力は24kHz、出力は48kHzステレオ。`common` の相対パスはコードルートから。`article-qc.json` の画像パスは `blog-handoff/review-v01/` から。
- 実行例はコード作業ツリーのルートから。媒体とライブラリは実在する別のルートを指定する。下例は制作時のフォルダー名。検査でassertを使うため最適化オプションは付けない。

```powershell
$p = 'productions/content-projects/CONTENT_20261218_php_december'
$env:PYTHONUTF8 = '1'
$env:PHP_MEDIA_ROOT = Join-Path $HOME 'MiniMaxH3'
$env:WINTER_LIBRARY = Join-Path $HOME 'MiniMaxH3-worktrees/japan-ai-usage-20261117'
python -B "$p/voice.py"
python -B "$p/verify_bundle.py"
python -B -m unittest discover -s tests -p 'test_editorial_captions.py'
```

検証済み。3版の台本再計算・本編とSRTのハッシュ・31本の原音・投稿素材2組・記事ZIP内12ファイルを照合した。共通字幕テストは8件成功。これは保存結果の検査。映像・音声の検査は制作時に別途全版で行った。

## 再編集

1. 新しいコード用作業ツリーと空の媒体ルートを用意し、`PHP_MEDIA_ROOT` をその新しいルートに設定する。既存媒体の `outputs/content-projects/CONTENT_20261218_php_december/` 下から `captures/` と `voice/` を同じ相対位置へ複製する。`WINTER_LIBRARY` は原本側のままにする。コード用作業ツリーの共通台本処理も同じ版とする。別媒体では古い `studio-operations/` を引き継がない。
2. 下例は既存原音でv03を別の場所へ再出力する。元のレビュー環境で繰り返さない。書き出しは同名の版を拒否するが、検査・投稿準備は記録や派生画像を書き直す。新規の改訂では章順ファイルを新しい版名にし、該当版の描画分岐と台詞の指定も確認する。

```powershell
python -B "$p/inputs.py"
python -B "$p/voice.py"
python -B "$p/edit.py" v03
python -B "$p/produce.py" v03 --render
python -B "$p/check.py" v03
python -B "$p/publish.py" v03
```

3. FFmpegの全デコード、音声・映像の差、AAC後の音量、字幕全ページと台詞両端、SRT、縮小サムネイルを確認する。`v03/review/sample.jpg` と個別フレーム、完成音声で見出し、掛け合い、分類の戻り、公式図の可読性と発音を再確認。任意の `listen.py v03` は `PHP_ASR_MODEL` に取得済みの faster-whisper-small のディレクトリを指定する。必要時に `PHP_ASR_LIB` で依存ライブラリの親を指定。CPU int8での補助検査で、試聴の代替にはしない。
4. 記事はv02の48、67、81秒の画が入力。v02の本編がある状態で `python -B "$p/article.py"` を使う。抜粋と図2点を加えた4点が `blog-handoff/review-v01/` に入る。`index.html` とMarkdownはZIPを展開して開く。共通CLIによる `blog-handoff/v01/` は引用2点の受け渡し用で、記事パッケージは別に保存する。

## 外部アクセスと登録は別工程

`capture.py` はChrome、公開ページ、GitHub CLIを用いた新規確認用。既存原本は読み飛ばす。別のフォルダーで実行し、変更履歴、リリース日の対象、引用範囲と版別の共通集合を再確認する。ページの更新で座標や撮影結果は変わり得る。初回のTTSはGemini 2.5 Flash Preview TTS、AoedeとCharon、`conversational_v3`。`voice.py --generate` は外部利用を伴うため新規台詞のIDを限定する。既存音声の照合には不要。`studio.py` は共通CLIの企画台帳に書き込むため、単なる再生確認では実行しない。承認や公開は行わない。

実績はこのPCでの各版の生成・検査と、保存済み素材からの時刻の再計算。別PCでの再書き出し、再合成音声の同一性、エンコーダー差を含むバイト単位の再現、スマホでの視聴は未検証。
