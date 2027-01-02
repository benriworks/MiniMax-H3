# AIでスタートダッシュ！　ショート制作の構成図

```mermaid
flowchart TD
  A["承認済みの構成 v001"] --> B["表示原稿と読み原稿"]
  B --> C["既存の二人の声で個別収録と再収録"]
  C --> D["voice_select.py で15発話を照合"]
  D --> E["soundtrack.py で台詞と字幕時刻を決定"]
  O["7秒のキー入力とマウス操作"] --> E
  S["Sound のBGMと効果音"] --> E
  E --> F["共通の減音処理とラウドネス調整"]
  E --> G["art.py で画面と話者を切り替え"]
  O --> G
  Q["公式4ページの必要部分"] --> G
  H["冬服の人物4テイクと口位置"] --> G
  I["game.py のジャンプと着地判定"] --> G
  I --> J["遊べるミニゲーム"]
  G --> K["render.py で縦型MP4を作成"]
  F --> K
  G --> L["cover.py の縦型表紙"]
  L --> M["verify.py と試聴と画面確認"]
  K --> M
  M --> N["Eドライブに試写5点を保存"]
  Q --> P["記事草稿と出典"]
```

[再現手順](ARCHITECTURE.md) ／ [試写記録](EDITING_REVIEW_JA.md)
