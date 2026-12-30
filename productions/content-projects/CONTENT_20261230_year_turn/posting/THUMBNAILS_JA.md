# 『手前の湯のみ』投稿用サムネイル v002

2026年12月31日。保存先はメディア案件 `YearTurn2026_2027` の `Exports/v002/`。各1080×1920、JPEG品質95。投稿時の画像候補で、公開操作はしていない。

| ファイル | bytes | SHA-256 |
| --- | ---: | --- |
| night-thumbnail.jpg | 597131 | `0bc2efffca95c148149106909322c0b315c9c7598efe1d395f8ea3b4e1632023` |
| morning-thumbnail.jpg | 670975 | `0ae3faf52b5a89567cc60b06e1ade48fdb30c8d03a992515034a1b1d49690b21` |
| full-thumbnail.jpg | 626007 | `77ee0e2fcb759d106e679b411505d285206c8a196d5e63e69ca73e9d472172b7` |

[二人の基準画](../studio/duo-v001.json)と各 `*-thumbnail.txt` を[組版スクリプト](posters.ps1)へ渡した。夜は生成り、朝は濃紺の游明朝 Demibold、日付にGaramondを使用。完全版は左の夜と右の朝で手前の湯のみが一つに見えるようにした。初校の空の線と再校の器の底のずれを受け、三校で原画の縮尺をそろえ、朝の配置を原画換算で46px下げた。上端の空の余白は折り返しで補った。原画2枚のSHA-256は保存前後で一致。

原寸で見出しと完全版の器の継ぎ目を点検した。JPEGから再読込した縮小比較 `Frames/v001/thumbs.jpg`（各324×576）で、見出し、顔、手元、器が重ならないことを確認した。三校と出力の4ファイルはSHA-256が一致した。実機の投稿画面は未確認。

再出力はWindows上のPowerShell 7で、案件ルートを `$mediaRoot` とし、このフォルダーから空き版を指定する。例は `./posters.ps1 -Media $mediaRoot -Version v003 -FrameVersion v002`。既存のファイル名が一つでも重なる場合は書き出さない。
