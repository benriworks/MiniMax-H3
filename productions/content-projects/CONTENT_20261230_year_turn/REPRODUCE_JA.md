# 保存原本からの再編集

2026-12-31。対象は v002。 [構成](ARCHITECTURE.md) と [照合値](manifest-v002.json) を参照。Windows、Python 3.12、OpenCV 4.11、NumPy 1.26.4、Pillow 12.3、SciPy 1.13、BudouX、游明朝、FFmpeg・ffprobeとNVIDIA h264_nvencを使用した。

## 素材

メディアの起点は E:\CodexMedia\Projects\YearTurn2026_2027。Git単独では映像を再合成できない。Source/v001 の原画と9カット、Audio/v001 の voice 直下9本、fx 直下17本を [音声記録](voice/qc.json) と [生活音記録](foley/sound-v001.json) と照合する。過去の解説の四つのモーションは参照確認だけに使用した。

新規の生成と再編集は分離してある。9カットは MiniMax H3 2K、入力は開始画各1枚。受付結果で出力合計70秒。12月31日に確認した[公開単価](https://platform.minimax.io/docs/pricing/overview)で70秒×0.13米ドルの概算は9.10米ドル。実際の請求額は未確認。音源と画像の費用はこの概算に含まない。タスク照会にはローカルの各 generation.json を使う。再編集にAPI呼び出しは不要。

## 同じ版を別の作業先で再現する場合

素材フォルダーだけを相対位置を保って複製した未使用の作業先を使う。下の例では TEMP と TMP もジョブ用の存在する作業先とし、既存の完成版には書き込まない。永続的な環境設定の変更は不要。

```powershell
$a = 'productions/content-projects/CONTENT_20261230_year_turn'
$b = 'E:\CodexMedia\Projects\YearTurn2026_2027-Recheck'
$env:TEMP = 'E:\CodexMedia\Scratch\YearTurn2026_2027\2026-12-31'
$env:TMP = $env:TEMP
python -B "$a/rushes.py" $b
python -B "$a/picture.py" $b v002 night 2160
python -B "$a/picture.py" $b v002 morning 2160
python -B "$a/soundtrack.py" $b v002
python -B "$a/assemble.py" $b v002
python -B "$a/screening.py" $b
python -B "$a/inspect_film.py" $b v002 master
python -B "$a/inspect_film.py" $b v002 screening
```

事前に Frames/v001 を用意する。サムネイルは [投稿画像](posting/THUMBNAILS_JA.md)、ブログ用実画は [図版と草稿](article/ASSETS_JA.md) に従う。初稿の原本は別保存。改訂の過程で音量やタイトル描画を調整しており、現行コードによる初稿の完全再現は対象外。別PCでの再現は未検証。
