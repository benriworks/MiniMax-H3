# PHP 12月解説のデータの流れ

```mermaid
flowchart TD
    Pages[PHP公式・開発元・Red Hat・Remi] --> Capture[Chromeでの撮影と出典の照合]
    Capture --> Counts[5系列を比較し15件を確認]
    Capture --> Quote[引用5点と矩形の記録]
    Counts --> Script[会話の表示原稿と読み原稿]
    Script --> Speech[話者別の既存PCMと受付確認]
    Script --> Edit[章順と字幕]
    Speech --> Edit
    Edit --> TL[実尺のタイムライン]
    Library[既存の冬服映像と曲] --> Input[ハッシュ確認]
    Input --> Art[人物と図解と字幕の描画]
    Quote --> Art
    TL --> Art
    TL --> Mix[ナレーションとBGM]
    Input --> Mix
    Art --> Cut[版別のMP4]
    Mix --> Cut
    Cut --> QC[全デコードと音量・画面の検査]
    QC --> Review[実フレームと音声の確認]
    Review -->|修正箇所のみ別版へ| Script
    QC --> SRT[字幕ファイル]
    Review --> YouTube[v03投稿文と画像]
    Cut -->|v02の比較図| Blog[記事v01と画像4点]
    Quote --> Blog
    Blog --> Studio[共通企画台帳]
    Counts --> Studio
    TL --> Studio
    SRT --> Verify[ローカル照合]
    YouTube --> Verify
    Blog --> Verify
    Cut --> Verify
    Verify --> Drive[非公開Driveの動画と資料6点]
```

[制作構成](ARCHITECTURE.md)と[検証範囲](EDITING_REVIEW_JA.md)。改訂判断とDriveへの保存は制作時の作業。人の採用や媒体への投稿は図の範囲外。
