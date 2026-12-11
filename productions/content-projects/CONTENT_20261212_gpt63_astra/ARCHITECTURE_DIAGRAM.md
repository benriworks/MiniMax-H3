# GPT-6.3 Astra v01 の処理図

```mermaid
flowchart TD
  A[日本語の公式発表とAPI仕様] --> B[共通企画CLI]
  A --> C[公式図の引用と時刻の照合]
  B --> D[台詞と読みの台本]
  D --> E[VOICEVOX Nemo / 台詞単位]
  E --> F[24 fpsの区間表と字幕]
  F --> G[音声とBGMと自作効果音]
  C --> H[3Dコートと時刻の図解]
  I[過去作の人物領域] --> J[縦と横の画面設計]
  H --> J
  K[自作の6秒の課題] --> J
  K --> L[練習用MP4]
  F --> J
  J --> M[FFmpeg]
  G --> M
  M --> N[ショートとフルのMP4]
  N --> O[再デコードと実フレーム確認]
  F --> P[投稿素材]
  C --> Q[記事の出典と素材]
  K --> Q
  O --> R[検証記録]
  R --> S[個人フォークの軽量記録]
```

[設計本文](ARCHITECTURE.md) ／ [実行手順](REPRODUCTION_JA.md)

```mermaid
flowchart LR
  A[公式図と撮影記録] --> B[Studio CLI の記事用書き出し]
  B --> C[HTMLとMDX草稿]
  D[共通の6秒動画とSVG] --> C
  C --> E[オフライン確認用ページ]
  F[完成したMP4と投稿セット] --> E
  E --> G[ZIPのCRC検査とファイル照合]
  G --> H[軽量な検証台帳]
```
