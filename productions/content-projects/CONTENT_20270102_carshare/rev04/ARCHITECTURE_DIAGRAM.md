# カーシェア予約・解錠編の構成図

2027年1月3日　[制作構成と検証方法](ARCHITECTURE.md)

```mermaid
flowchart TD
    capture["既存の実写と俯瞰CG"] --> raw["Cache v001"]
    raw --> tracking["steady.py 固定部分の追跡"]
    tracking --> comp["tracks.json"]
    app["三井のカーシェアーズ 操作ガイド"] --> quote["Source v004 出典・部分引用"]
    quote --> edit["picture.py 字幕・静止画・動画"]
    raw --> edit
    comp --> edit
    text["読み原稿・演技指定"] --> voice["Gemini Aoede 3テイク"]
    voice --> selected["試聴後に2テイクから採用"]
    sound["既存のSoundオリジナル曲・撮影実音"] --> mix["score.py"]
    selected --> mix
    mix --> wav["Audio v004 mix.wav"]
    edit --> film["Renders v005 film.avi"]
    edit --> cover["縦カバー"]
    film --> enc["encode.py"]
    wav --> enc
    enc --> qc["全コマ・中央部・音声・同期・目視確認"]
    qc --> pack["package.py"]
    draft["記事草稿・写真・字幕・投稿文"] --> pack
    cover --> pack
    pack --> local["Exports v005"]
    local -. "試写MP4と投稿素材" .-> drive["非共有Google Drive"]
```
