# 次回冒頭素材 v002 の構成図

```mermaid
flowchart LR
    A["① キー入力"] -->|120コマ| A1["単独5秒"]
    B["② マウス操作"] -->|120コマ| B1["単独5秒"]
    A -->|90コマ| Pair["等速で連結"]
    B -->|78コマ| Pair
    Sound["v001 操作音"] --> Mix["打鍵とクリックを配置"]
    Pair --> Clean["文字なし7秒"]
    Mix --> Clean
    Pair --> Sample["仮テロップ付き7秒"]
    Mix --> Sample
    Text["見出し幅の確認"] --> Overlay["透過レイヤー"]
    Overlay --> Sample
    A1 --> QC["全編復号・画面と音の確認"]
    B1 --> QC
    Clean --> QC
    Sample --> QC
```
