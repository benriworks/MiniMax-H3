# 『手前の湯のみ』制作記の引き渡し v002

2026年12月31日。既定の投稿先は `benriworks/blog`。絵コンテから縦型の物語を作りたい人向けの[開発記事草稿](temae-no-yunomi.mdx)。湯のみの配置、語りを休む4秒、夜から朝への切り替えを映像と音の実データで見比べる。記事の日付は2027年1月2日を仮置きした。予約や公開はしていない。

## 納品物

メディア案件 `YearTurn2026_2027` の `Exports/v002/article.zip` は1,945,615 bytes。SHA-256は `5AEB2D480C0B6F66DC763364B785B60298D405A1FCB9E66A2D76EFF4EBFAA4C6`。ZIPの4項目を再読込し、元ファイルとSHA-256を照合した。

| ファイル | 寸法 | bytes | SHA-256 |
| --- | --- | ---: | --- |
| temae-no-yunomi.mdx | draft | 11,112 | `CAEC8187363E353A9EC6A008CC31208525FC7C3147363F51DEDFFE1EF513CACD` |
| seat.jpg | 1600×1192 | 399,182 | `862F9D1F67E5821C5D4E93A1C7CD8643C0813B695215C558C418A0E39640775B` |
| timeline.png | 1600×1050 | 1,335,054 | `C501B6A5D4E31260FEAA8B767904F56BAE974168F277ADD4092B7ADA768CCA24` |
| match.jpg | 1600×1060 | 245,055 | `B26805C41FA969A20835403AE13408529459E41B428DB1C5801F75307BC575E8` |

記事はZIP内の `content/articles/temae-no-yunomi.mdx`、画像は `public/images/articles/temae-no-yunomi/`。各Figureに寸法、alt、説明と拡大指定を付けた。実写カバーはブログへの入稿時に別途確認する。作品の二人は映画の場面の引用として掲載し、ブログの案内役に転用しない。完全版動画のURLは公開後に確認する。私用の試写URLは含めない。

## 参照元と計測

- 「二人なのに、三つ？」と四季の小物は[初期案](../PLAN_JA.md)。[冬服の二人](https://github.com/benriworks/MiniMax-H3/blob/348b6fafdf2928d98082e190b6a5a0e1f490147f/productions/content-projects/CONTENT_20261219_skydive_windows/RESUME_AND_KNOWHOW_JA.md)は原型の解説役。[今回の人物確認](../studio/10-feedback.json)は年末年始企画に限る。読者に提案したスマートフォンでの試し撮りと音声の聴き比べは手順例。
- 夜の最後の二文の3.2秒は[v02原稿](../PLAN_JA_v02.md)の24.6〜27.8秒。23モーラを毎秒3.8モーラで読み、0.4秒を2回、0.8秒を1回加えると約7.7秒。[v03絵コンテ](../PLAN_JA_v03.md)で各編を42秒、36秒に改訂した。v002の編集上のN5は33.35〜40.21秒。声の素材は[収録記録](../voice/README.md)、生活音は[効果音記録](../foley/README.md)を参照。
- 3図とも `Renders/v002` の編集映像を使用。ffprobeで夜1008フレーム、朝864フレーム、各2160×3840、24fpsを確認した。番号は0始まり。夜の3.67秒、5.21秒、27.29秒にあたる88、125、655番を縮尺をそろえて並べた。最後の画で白い器の上下の中点が下から約14％、茶面が約20％なのは目視概測。計画上の25％、下端15％の余白とは区別した。
- 時間図は夜の380、486、605番を場面ごとに切り出し、実際のカットの時間幅に配置。12.5〜26.5秒を0.01秒ごとに区切り、ステレオの両チャンネルの絶対ピークを表示した。18.5〜22.5秒の96フレームに相当する48kHzのステレオPCMは、語りと音楽の最大絶対値がともに0、生活音のみ7507（16bit整数）。音声トラック別の確認であり、配信用の圧縮音声を分離したものではない。
- 茶面は夜の1007番と朝の0番を、各左上座標（0、1540）から2160×2160で切り出した。同じ映像素材の使用と朝の明度調整は[映像編集コード](../picture.py)を確認した。
- 3点とも試作を横715pxに縮小して目視し、納品版とのSHA-256一致を確認した。

## 再出力

WindowsのPowerShell 7、游ゴシック、FFmpegとffprobe 8.1.2。元データを同じ相対位置に置いた別のメディア案件ルートを `$mediaRoot` としてこのディレクトリから実行する。既存の成果物は上書きしない。

```powershell
./extract.ps1 -Media $mediaRoot
./figures.ps1 -Media $mediaRoot
./package.ps1 -Media $mediaRoot
```

[抽出](extract.ps1)で `Frames/v002/article/originals` に8枚を保存。[組版](figures.ps1)で3図を同階層の `figures` に描き、[梱包](package.ps1)で本文の3参照、画像実寸、draft指定を確認してからZIPを作る。編集元の照合値は次のとおり。

| Renders/v002 | bytes | SHA-256 |
| --- | ---: | --- |
| night-picture.mp4 | 220989523 | `12D50FCAF1B6426A67AD0DCE0F6DB19D7C18577FCBF488470D5471464C3E8281` |
| morning-picture.mp4 | 252969380 | `BD09873A77C6B640606AB66B12B83F0094D3D9CDC45CBEE25EC37EDAD183CAAC` |
| night-events.json | 3096 | `0DCC7BF32FF8A001090F6A635FD8DE66030581EE12FF57D7442AE4295BA31152` |
| night-cut.json | 2129 | `78AD828ABCA2E6BB14A5D04BE668D4D7B5CD976CA166D468431941ADD325465B` |
| night-voice.wav | 8064044 | `76638256B98541990622CC04071923742ED7B16F9318FA2D8DD5801327E7D780` |
| night-fx.wav | 8064044 | `09C1FAFA89251B25159338442F1C443EE0CDB2FF8E02D1B20B8123BDCF9672CB` |
| night-music.wav | 8064044 | `44172F8BA41B9E31342AF9E643940EA73E78F0DC7C009B010FA7BF4C28E3A62E` |

ローカルのブログ（2026年10月31日の作業先）でAGENTS.md、画像規定、文体指針、Figure、記事スキーマ、映像技術トピックを確認。記事スキーマでfrontmatterを解析し、MDX本文をコンパイルした。ローカルに同名のslugがないことと、video-techの存在を照合した。入稿時点のブログ規約の再確認、公開カバーの用意、ブログへの配置、ブログ全体の検査と配信は別工程。
