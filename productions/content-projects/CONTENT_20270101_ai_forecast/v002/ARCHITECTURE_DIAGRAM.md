# 新春ショート v002 の構成図

```mermaid
flowchart TD
  Request["修正依頼と一次資料"] --> Proposal["revise.py / Studio revision 6–8"]
  Request --> Script["script.json / retake.json"]
  Script --> Voice["voice.py / 男女の6発話と再録1件"]
  A["v001 音声8件とSoundのBGM・和太鼓"] --> Edit
  Voice --> Edit["edit.py / mix02"]
  Edit --> Timing["edit.json / 24 fps / 字幕28件"]
  Edit --> Sound["48 kHz / ステレオ"]
  Cuts["cuts の3プロンプト"] --> Motion["generate.py / motion.py"]
  Motion --> H3["富士山・自律型実験室・おせち"]
  H3 --> Comp["art.py"]
  Old["v001 和装の男女"] --> Comp
  CG["globalcast.py / singularity.py"] --> Comp
  Timing --> Comp
  Comp --> Encode["encode.py / 変更した6区間"]
  Preserve["v001 固定8区間 / SHA-256照合"] --> Mux
  Encode --> Mux["14区間を結合"]
  Sound --> Mux
  Mux --> Out["posting.py / 縦動画・表紙・タイトル・概要欄・字幕"]
  Timing --> Out
  Old --> Out
  Out --> QA["verify.py / FFmpeg / 画面・音の確認"]
  QA --> Review["非公開Driveに5点 / 再照合"]
  Request --> Article["ARTICLE_JA.md / SOURCES_JA.md"]
```

元の人物・音声・中間映像は v001 から読み取る。図の非公開Driveへの保存と台帳記入は制作時の個別工程。YouTube・記事の投稿は別途判断する。
