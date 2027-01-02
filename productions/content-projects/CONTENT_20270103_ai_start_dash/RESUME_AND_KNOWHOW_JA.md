# AIでスタートダッシュ！　制作記録

2027-01-03　CONTENT_20270103_ai_start_dash ／ [制作索引](../../../docs/video-production/README.md) ／ [制作総覧](../../../docs/video-production/PRODUCTION_KNOWHOW_JA.md) ／ [構成・出典](PLAN_JA.md)

## 現在地と次の作業

| 動画ID・版 | 目的・見出し | 実尺・寸法 | 再利用と新規生成 | 検証・共有 | 採用・公開・次の作業 |
| --- | --- | --- | --- | --- | --- |
| start-dash-short v001 | AIでスタートダッシュ！　最初の作品までの5つの行動 | 59.000秒、1080×1920、24fps | 既存の冒頭と冬服4テイク。新録15台詞、オリジナル曲・効果音、実行可能なゲーム | cut01＋mix04。全復号・試聴・40時点の実フレーム、ローカルと非共有Driveで5点一致 | 構成採用。完成品の本人試聴・採用・投稿は未実施 |

本人の「1から5まで」に合わせ、①〜③に④試作・⑤プレイテストと修正を加えた企画 start-dash-v001 を採用。共通CLIの revision 7 に承認、8 に画面確認を保存。完成品は手元とGoogle Driveの「動画・ブログ制作レビュー」内で試写可能。本人による完成版の採用、スマホ実機での再生確認、公開は別。

## 依頼原文

> AIでスタートダッシュをテーマに、一つショートを作成したい。まずはアイキャッチ動画から始めて、テロップはAIでスタートダッシュ！にする
>
> そこからはいつもの男女のキャラクター。
> 1から5まで、スタートダッシュの仕方を提案する。1はClaudeやChatGPTのプロプランの契約。フロンティアモデルを扱えるものが良い。2はいつも起動しておけるローカルPCの準備。ゲーム開発や動画編集などクリエイティブ作業が捗る。3はChatGPTやClaudeのセミナーやアンバサダー企画のイベントに参加する。5と6は任せます。
>
> まずは構成を考えて。

## 企画・人物と物語・カット割り

[構成案 v001](PLAN_JA.md)のとおり、男性が質問し、自分で制作し、女性が最初のプレイヤーになる。[年末編の冬服](../CONTENT_20261231_ai_year/characters.json)と新春編までの声（男性Charon・女性Aoede）を継承。[試写・絵コンテ](EDITING_REVIEW_JA.md) ／ [再現](ARCHITECTURE.md) ／ [処理図](ARCHITECTURE_DIAGRAM.md)。

## 素材と音声

- [冒頭 v002](../../CHARACTERS_20270102_typing_mouse_opening/RESUME_AND_KNOWHOW_JA.md) の元は提供番号①②。E:/CodexMedia/Libraries/ShortsOpeners/20270102/Exports/v002/03-opener-clean-7s.mp4。8,535,433 bytes、SHA-256 `225e5fb4f55114f5fc277baacac8750918902e5ae08c88151743c27ecfe0f76b`。Source/v002/manifest.json と一致。7秒の案を参照済み。組み込み・使用済み処理は本編編集時。
- 上記素材は本編で使用済み。制作メディアは E:/CodexMedia/Projects/AIStartDash。Audio/v001/voice/selected02 は採用した収録15件、同階層のmanifest.jsonにPCM切り出し範囲・SHA-256。生成は19リクエスト・4,023 tokens、実際の料金は未確認。新規のSound BGMと効果音は Audio/v001、打鍵・クリックは冒頭映像から。explanation_v1 を適用し、短い無音でBGMが跳ねないよう抑制。

## 関連記事・検証と採用・納品

- [記事草稿](ARTICLE_JA.md) ／ [公式画面6点と切り出し記録](SOURCES_JA.md) ／ [投稿案](YOUTUBE_JA.md) ／ [検査結果](verification.json)。ブログ配置・スマホ実機確認・公開は未実施。
- Exports/v001 に AI-Start-Dash.mp4、AI-Start-Dash-thumbnail.jpg、AI-Start-Dash.ja.srt、YouTube-title.txt、YouTube-description.txt。Content ID登録なし。5点ともGoogle Driveの非共有フォルダーに保存済み。制作総覧に語尾の再収録時の確認点を追記。共通規約、Studioアプリ、重要ツールの使い方は変更なし。

## 初回と修正の履歴・再開メモ

- 2027-01-03　初回提案 start-dash-v001。台本確定前にプラン・イベントの表示と試作の撮影可否を確認する。クリック音が既にあるため、同じ位置に二重の音を置かない。冒頭と最後で同じランナーを使い、見出しとゲームをつなぐ。
- 2027-01-03　構成v001に「良いね。この構成でショート動画を作成してください。BGMと声、効果音もお願いします。」。本番へ反映。語尾の聞き取りにくい行を別収録し、操作音とBGMに重ねた。ゲームの結末を先に見せないよう②では冒頭の入力映像を編集中の素材に使った。検証済み試写版cut01。軽量資料とコードは個人forkの codex/ai-start-dash-20270103 が保存先。
- 2027-01-03　初回は外部転送の明示承認がなかったため自動審査で停止。その後の本人の依頼「GoogleDriveにアップしてほしい」を受け、既存の非共有フォルダー「2027-01-03　AIでスタートダッシュ！｜ショート v001」に本編、サムネイル、日本語字幕、概要欄、タイトルを保存した。5件のファイル名、親フォルダー、バイト数とSHA-256を手元の書き出しと照合。非共有を確認。動画は56,929,948 bytes。再編集やYouTube投稿は行っていない。
