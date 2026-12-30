# 「このボタン、何が起きる？」工程図

[構成と依存関係](ARCHITECTURE.md)

```mermaid
flowchart TD
    Plan[企画 button_v01] --> Cues[Soundへの指示6件]
    Cues --> Orig[原音 WAV v001]
    Orig --> Time[発音位置とハッシュ]
    Time --> Mix[mix.py 配置と音量]
    Orig --> Mix
    Mix --> PCM[マスターと配置台帳]
    Mix --> Stems[発進の3トラック]
    Mesh[vehicle.py 船体形状] --> Space[render.py 星と船と噴射 210枚]
    Button[buttons.py 押しボタン] --> Reuse[聞き比べ用の共通72枚]
    Button --> Other[俯瞰と接写と終幕]
    Button --> Extra[v002で追加した2回押す画]
    Reuse --> Poster[thumbnail.py 縦サムネイル]
    Reuse --> Edit[edit.py 合成と実波形]
    Other --> Edit
    Extra --> Edit
    Space --> Edit
    PCM --> Edit
    Captions[共通字幕処理とフォント] --> Edit
    Edit --> MP4[縦MP4と字幕記録]
    MP4 --> QC[check_release.py]
    PCM --> QC
    Stems --> QC
    QC --> Review[画面と音を確認]
    Poster --> Review
    Orig --> Listen[prepare_listening.py]
    Stems --> Listen
    Draft[記事草稿と試聴HTML] --> Listen
    Listen --> Article[記事用パッケージ]
    Article --> Review
    Review --> Drive[非公開のレビュー用フォルダー]
    Posting[投稿タイトルと概要欄] --> Drive
```
