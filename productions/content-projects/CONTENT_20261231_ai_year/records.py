"""Rebuild checksums for the exact inputs. Keep original media, requests and account details local."""
from verify import *
import PIL, platform
def inputs():
    quote=load(SRC/'quotes/manifest.json')
    for key in ['scripts']:quote.pop(key,None)
    items=[]
    def item(path,rel):
        items.append(dict(path=str(rel).replace(chr(92),'/'),**digest(path)))
    names=[]
    for e in quote['items']:
        e['in_movie']=e['id'][:2] in ('02','05','09','11')
        for v in ('original','public'):
            f=SRC/'quotes'/e[v]
            assert digest(f)['sha256']==e[v+'_sha256'].lower()
            item(f,f.relative_to(HOME))
        names.append('| '+e['timeline_date'][5:]+' | ['+e['page'].replace('|','｜')+']('+e['url']+') | '+e['scope']+' | '+('映像・記事候補' if e['in_movie'] else '記事候補のみ')+' |')
    quote['menu']=dict(app='ChatGPT Classic',date='2026-12-31',entry='ファイルなどを追加',saved='Source/v001/menu.png',original_size=[901,591],crop_ltrb=[151,273,805,579],detail_in_crop=[15,249,348,300],purpose='Deep Research の実際の入口',limit='年末の実機表示。原本幅901pxで記事用の全画面目標には届かず、メニュー部分のみ使用。元の会話や個人名は除外。')
    item(SRC/'menu.png','Source/v001/menu.png')
    save(HERE/'captures.json',quote)
    for k in actors.LIB:
        f=actors.MOTIONS/k['path']
        assert digest(f)['sha256']==k['sha256']
        item(f,'WINTER_LIBRARY/'+k['path'])
    item(actors.prepare()/'positions.json','duo-motion-r1/positions.json')
    for name in ['tools/studio/music_mix.py','tools/studio/editorial_captions.py','tools/studio/explainer_canvas.py','tools/studio/dialogue_narration.py','tools/studio/longform_audio.py','productions/SHORT_20261021_dots_cloud_benefits/gemini_voice_trial.py','studio/public/template-assets/NotoSansJP-Variable.ttf']:
        item(HERE.parents[2]/name,'repo/'+name)
    for p in sorted(HERE.glob('*.py')):item(p,'project/'+p.name)
    usage=[]
    for i,r in enumerate(rows):
        folder=OUT/f'{i:02}'
        proof=load(folder/'verified.json')
        for f in ('request.json','voice.wav'):
            path=folder/f
            item(path,path.relative_to(HOME))
        usage.append(dict(id=i,model=proof['model'],voice=proof['voice'],seconds=proof['seconds'],usage=proof['usage']))
    for p in (VOICE/'master').glob('*.wav'):item(p,p.relative_to(HOME))
    for p in sorted(EXP.glob('AI-2026*')):item(p,p.relative_to(HOME))
    save(HERE/'inputs.json',dict(python=platform.python_version(),Pillow=PIL.__version__,OpenCV=cv2.__version__,numpy=np.__version__,ffmpeg=subprocess.check_output(['ffmpeg','-version']).decode().splitlines()[0],base='a511022f61ccccba08fd02d1d90e371e78041935',records=items,requests=usage))
    (HERE/'ASSETS_JA.md').write_text('''# 画面の出典と記事の挿図候補

12月31日撮影。図と写真は機能の説明箇所で出所を付けて使用する。撮影日は機能の初出日とは異なる。画像の原寸、矩形、取得先、ハッシュは [画面台帳](captures.json) に保存。媒体の基点は AIYear2026 の Source/v001/quotes/public。図や音源自体は配布用パッケージに含めない。

| 対象月日 | 出典 | 読むところ | 使用範囲 |
|---|---|---|---|
'''+'\n'.join(names)+'''

2月の Deep Research は ChatGPT Classic の追加メニューをこのPCで開き、履歴を閉じた状態で撮影。下部の該当行を拡大した。元画像は幅901px、記事の全幅用には不足。本人の呼び名がある原本は非公開。Claude Code は CLI 2.1.356 のヘルプで Remote Control の入口を確認。遠隔接続や実際の予約はしていない。

10月の Intelligent UI は発表ページの直接撮影が403となり、計算例を図で示した。別製品の画面は当てていない。掲載の根拠は [月別資料](SOURCES_JA.md) に記録。記事では5月の予算表、9月の操作引き継ぎ、11月の共同編集が候補。予算の試算と満席の検査は本文の表も使う。画像を配置したブログの実装・モバイルでの公開画面検査は未実施。
''',encoding='utf8')
if __name__=='__main__':inputs()
