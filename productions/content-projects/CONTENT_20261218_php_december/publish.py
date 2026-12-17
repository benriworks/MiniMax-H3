"""Prepare review-only YouTube copy and a frame composition from the winter takes."""
from base import OUT,HERE,write,record,data,read
from art import Image,ImageDraw,portrait,label,box,arrow,pill,WHITE,INK,MINT,GOLD,NIGHT,BLUE
from edit import plan
from pathlib import Path
import sys

TITLE="【PHP脆弱性】11月に更新したのに、また必要？ 12月17日の修正版とApache・PHP-FPMの確認点"
DESCRIPTIONS=["11月に更新済みでも確認する理由","15件のうちCriticalは5件。Apacheでの違い","エラーページの例で見る修正前と修正後","PHP-FPMで一時ファイルが残る問題","JITと文字コードに関わる3件","稼働中のPHPと配布元を確認","レンタルサーバーに聞く一言"]
def copy(tl,ed):
    chapters=[(c["first"]//24,s) for c,s in zip(tl["chapters"],DESCRIPTIONS,strict=True)]
    assert chapters[0][0]==0 and all(b[0]-a[0]>=10 for a,b in zip(chapters,chapters[1:]))
    assert tl["seconds"]-chapters[-1][0]>=10
    stamps="\n".join(f"{sec//60:02d}:{sec%60:02d} {s}" for sec,s in chapters)
    src=data(HERE/"sources.json")
    urls="\n\n".join(src[k]["title"]+"\n"+src[k]["url"] for k in
           ["release","changes","apache","include","storage","jit","mysql","shell","manual","backport","remi","support"])
    return f"""11月にPHPを更新したサイトでも、12月17日分の修正は反映されていますか？

PHP 8.4系なら、11月の公式版は8.4.28、12月の修正版は8.4.29。同じApacheでも、PHPを組み込む場合とPHP-FPMに渡す場合では、影響する問題が変わります。エラーページを表示する場面を例に、何が起こるのか、どこを確認するのかを図で追います。

■ チャプター
{stamps}

■ 2026年12月17日公開のPHP公式修正版
8.2.37 ／ 8.3.38 ／ 8.4.29 ／ 8.5.14 ／ 8.6.1

変更履歴から重複を除いたCVEは15件で、うち5件は開発元の評価でCriticalです。動画では主な条件を取り上げています。OSのパッケージを利用している場合は、配布元の告知と照合してください。PHP 8.2の開発元によるセキュリティサポートは2026年12月31日に終了予定です。

■ サーバー会社への問い合わせ例
このサイトで動いているPHPのバージョンと実行方式を教えてください。12月17日公表分のうち、該当する修正は反映済みでしょうか。適用日、未適用の場合は予定日とこちらで必要な作業をお知らせください。

■ 出典・参考資料（2026年12月18日確認）
{urls}

音楽　甘茶の音楽工房「ハッピータイム」
https://amachamusic.chagasi.com/music_happytime.html

#PHP #脆弱性 #Apache #PHPFPM #セキュリティ"""
def thumbnail():
    pic=Image.new("RGB",(1920,1080),"#01010c")
    portrait(pic,"male-question",62,1080,0,826,1080,(190,False))
    dr=ImageDraw.Draw(pic)
    dr.polygon([(0,0),(1277,0),(1049,1080),(0,1080)],"#101e48")
    dr.polygon([(0,0),(1254,0),(1035,1080),(0,1080)],NIGHT)
    dr.polygon([(0,0),(33,0),(33,1080),(0,1080)],MINT)
    box(pic,(97,87,596,206),BLUE,18)
    label(pic,"12月17日",347,146,81,WHITE,860)
    label(pic,"PHP",96,420,267,WHITE,900,"l")
    label(pic,"脆弱性",671,443,149,WHITE,880,"l",518)
    label(pic,"また更新？",77,736,200,GOLD,900,"l",1050)
    label(pic,"8.4.28",275,954,91,WHITE,850)
    arrow(pic,497,954,617,MINT,15)
    label(pic,"8.4.29",839,950,97,MINT,900)
    return pic
def main():
    ed=sys.argv[1];tl,_=plan(ed)
    out=OUT/("youtube" if ed=="v02" else "youtube-"+ed);out.mkdir(exist_ok=True)
    desc=copy(tl,ed)
    assert len(TITLE)<=100 and len(desc)<5000
    for key,txt in (("title",TITLE),("description",desc)):
        p=HERE/f"{key}-{ed}.txt"
        p.write_text(txt+"\n",encoding="utf8")
        (out/f"php-december-{ed}-{key}.txt").write_text(txt+"\n",encoding="utf8")
        assert read(p).strip()==txt
    path=out/f"php-december-{ed}-thumbnail.jpg"
    pic=thumbnail()
    pic.save(path,quality=96,subsampling=0)
    assert path.stat().st_size<2_000_000
    Image.open(path).resize((320,180),Image.Resampling.LANCZOS).save(OUT/"thumb-small.png")
    Image.open(path).resize((768,432),Image.Resampling.LANCZOS).save(OUT/"thumb-review.png")
    write(HERE/("posting-"+ed+".json"),dict(title=TITLE,assets=[record(p) for p in sorted(out.iterdir())],content_id_registration=False,published=False))
    print(desc[:370])
if __name__=="__main__":main()
