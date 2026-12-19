# Windows版Skydive ペイント実演の制作経路

[設計と再現手順](ARCHITECTURE.md)

```mermaid
flowchart TD
    Clip["指定の95秒抜粋のみ"] --> Verify["ファイル名・SHA-256・映像時刻"]
    Verify --> Main["ペイント画面と入力欄の切り出し"]
    Verify --> Stills["記事用の実フレーム"]
    Lines["表示文と読み原稿"] --> Timing["音声長と文節別の字幕"]
    Takes["照合済み12台詞"] --> Timing
    Takes --> Mix["ナレーションとBGMの合成"]
    Music["日々是好日"] --> Mix
    Guide["Windows向けガイドの引用"] --> Compose["実画面と同時刻の部分拡大・字幕"]
    Main --> Compose
    Timing --> Compose
    Compose --> MP4["版別のMP4とSRT"]
    Mix --> MP4
    MP4 --> QA["全編デコード・時刻・音・実フレームを照合"]
    QA -->|初稿の課題| Compose
    QA -->|音の調整| Mix
    QA -->|改訂版| Review["非公開の試写用6点"]
    Stills --> Post["投稿3点と縮小表示の確認"]
    Stills --> Blog["記事とWebP 6点・端末幅別の確認"]
    Post --> Review
    Blog --> Review
    Review --> Match["Driveの保存先・アクセス・ハッシュを照合"]
    Match --> Pending["本人の試聴と採用判断待ち"]
```

Gitに保存するのは台本・手順・制作コードと検証記録。映像、音声、記事ZIP、Driveの識別子と実行時の記録はローカル管理。
