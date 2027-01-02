# カーシェアの鍵、どこにある？　制作構成図

2027-01-02 ／ carshare_short v003。入出力と実行条件は[制作構成](ARCHITECTURE.md)に記載。

```mermaid
flowchart TD
    old["旧編集の参照情報"] -.-> raw["撮影原本"]
    old -.-> master["4K完パケの俯瞰CG"]
    raw --> ingest["ingest.py / 区間抽出"]
    master --> ingest
    ingest --> proxy["Cache v001"]
    proxy --> edit["portrait.py / 縦構図・字幕・図形"]
    guide["現行の公式案内"] -.-> edit
    edit --> avi["film.avi / 1296コマ"]
    edit --> thumb["縦サムネイル"]
    sound["Sound / 声2本・曲1本"] --> mix["sound/mix.py"]
    raw --> fx["撮影実音"] --> mix
    mix --> wav["mix.wav / 48 kHz"]
    avi --> output["encode.py"]
    wav --> output
    output --> mp["本編と試写用MP4"]
    mp --> verify["全コマ復号・音量同期・実画と音の確認"]
    proxy --> still["article/stills.py / 横長3枚"]
    still --> package["package.py"]
    article["記事草稿・出典"] --> package
    meta["投稿文・日本語SRT"] --> package
    verify --> package
    package --> local["E / Exports v003"]
    thumb --> local
    local -. "試写版・カバー・タイトル・概要・字幕" .-> private["非共有のDrive"]
```
