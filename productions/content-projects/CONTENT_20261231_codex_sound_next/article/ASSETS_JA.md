# 発進の音を組み立てる試聴版と記事草稿

2026年12月31日、ショート v002 のレビュー用。[出典と撮影状況](SOURCES_JA.md)・[記事草稿](codex-sound-button.mdx)・[計測値と全ファイルの照合結果](verified-v002.json)。

メディア基点は `E:/CodexMedia/Projects/CodexSoundNext20261231`。配布候補の `Exports/v002/article.zip` は6,084,868 bytes。ZIP内の12ファイルを読み直し、出力値と全バイトを照合した。投稿用の[題名](../posting/youtube-title.txt)と[概要欄](../posting/youtube-description.txt)はZIPと同じ階層に別途置き、転記前後のSHA-256を照合した。記事と動画の採用・公開は未確定。

## 聴き比べるには

解凍して `article/review.html` をブラウザーで開く。音量を小さめにし、A・B・Cの順で赤いボタンを押したら、答えを開く。「3音で発進」で9秒間を聴き、次は「充電」だけ外して再生する。チェックは再生中にも切り替えられる。最後のボタンの下に制作記を収録した。画像と試聴音を埋め込んであり、単体で動く。

- `article/listen/` に比較用WAVを7個収録。camera・game・launch は各2.4秒で押し込み後の音が始まる目印を0.6秒に、lock は0.18秒に置いた。launch の末尾は0.18秒でフェード。charge・cat は生成した全区間。6種の単音は最大振幅を−8 dBFSにそろえた試聴用の派生ファイル。
- departure は本編の19.6〜28.6秒。独立したスイッチ・充電・噴射の各9秒を同じ配置とゲインで加算した。16ビットPCMで本編ミックスとの差は最大1段階。各音のチェックを外しても残りの音の音量を変えない。
- ブログ用は `content/articles/codex-sound-button.mdx` と `public/images/articles/codex-sound-button/` の図版3点。原音冒頭と発進時の波形はベクター図、`keyframes.jpg` は本編に使ったボタンと点火前後の3Dレンダーを並べた1440×854の画像。MDXに試聴機能は埋め込んでいない。

## 照合と再試験

ローカルのブログ用スキーマとMDXコンパイルを確認。Edge 159.0.4402.78をオフラインにして幅360・820pxで表示。360pxの冒頭見出しを1行に調整して再検査し、図版3枚・全ボタンの収まり、全6種類の再生開始、3音の個別ミュートと9秒完走を確認した。試験した `Frames/v002/article/proof-03/article/review.html` と最終ZIP内のHTMLはSHA-256一致。原音6本は別途聴取した。ブラウザー検査は消音で、実機スマホ再生と人による最終試聴は未実施。

入力は `Audio/v001/` の[原音6種](../sound/cues-v001.json)、`Renders/v002/` の events.json、mix.wav と3つの *-stem.wav、[記録](verified-v002.json)にある3Dレンダー3枚。Python 3.12.2、NumPy 1.26.4、markdown-it-py、FFmpeg 8.1.2、Playwright 1.58.0 とEdgeを使った。再検査はこのディレクトリで、未使用の番号を選ぶ。

```powershell
$media = 'E:/CodexMedia/Projects/CodexSoundNext20261231'
$env:TEMP = "$media/Cache/v001"
$env:TMP = $env:TEMP
python -B prepare_listening.py $media --edition v002 --proof proof-04
python -B check_listening.py $media --edition v002 --folder proof-04
```

初回の配布用生成では `--proof proof-04` の代わりに `--package` を指定した。既存の final とZIPは上書きできない。検査には別番号の試作を使う。ブログの公開環境への配置、カバー、読者向けの音の提供形態は別途判断する。
