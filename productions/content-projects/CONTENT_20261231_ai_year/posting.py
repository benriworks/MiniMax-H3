from render import *
def thumbnail():
    im=back(0).copy()
    portrait(im,'male',52,0,(0,143,648,940),False,.10)
    portrait(im,'female',79,0,(1272,143,648,940),False,.14)
    box(im,(637,0,1283,139),AMBER,0)
    label(im,960,64,'2026  年末特集',67,INK,900)
    label(im,960,313,'ChatGPT',132,MINT,900)
    label(im,960,484,'Claude Code',101,CORAL,900)
    ln(im,[(717,605),(1203,605)],LIGHT,4)
    label(im,961,771,'この1年で',111,WHITE,900)
    box(im,(242,859,1678,1047),AMBER,16)
    label(im,960,948,'どこまで任せられる？',128,INK,900)
    im.resize((1280,720),Image.Resampling.LANCZOS).save(EXP/'AI-2026-thumbnail.jpg',quality=95,subsampling=0)
    im.resize((384,216),Image.Resampling.LANCZOS).save(FR/'thumb-small.jpg',quality=95)
def posting():
    plan=load(HERE/'timeline.json')['turns']
    rows=['勉強会の案内と受付を任せたい','過去の会話と作業手順','調査計画と開発チーム','ファイルの再利用と定期確認','画像生成と作業の振り返り','Excelの予算表とテストの完了条件','変更通知と会話の再開','Workと並行作業','予約の確認と使用量','dotsとコードの差分','操作できる回答と見落としの指摘','共同編集とレビューのルール','ChatとWorkの統合、遠隔での進捗確認','最後に人が確かめること']
    title='【AI】ChatGPTとClaude Code、2026年に何が変わった？ 1月から12月の進化を24の具体例で振り返る'
    desc='''勉強会の参加者を30人にしたい。案内に「定員30人」と書いたら、申込サイトも31人目で受付を止められるでしょうか。

ChatGPTで会場を調べ、予算を計算し、案内を作る。Claude Codeで受付フォームを作り、テストの結果を追う。二人の会話で、2026年の公式発表から毎月1件ずつ、合計24件の変化を振り返ります。

'''
    for i,heading in enumerate(rows):
        start=next(c['first'] for c in plan if c['month']==i)//FPS
        desc+=f'{start//60:02}:{start%60:02} '+(f'{i}月　' if 1<=i<=12 else '')+heading+'\n'
    desc+='''
日付は公式の英語版掲載日です。発表当時のプラン・地域・設定により利用条件が異なり、段階的に提供された機能もあります。金額・会場・テスト結果は説明用の例です。実画面や公式資料の引用は12月31日に確認したもので、各月の操作録画ではありません。

■ 公式の更新履歴
OpenAI　ChatGPT release notes
https://help.openai.com/en/articles/6825453-chatgpt-release-notes
Anthropic　Claude Code changelog
https://code.claude.com/docs/en/changelog

■ 画面・図の出典
'''
    for it in load(SRC/'quotes/manifest.json')['items']:
        if it['id'][:2] in ['02','05','09','11']:
            desc+=it['credit']+'　'+it['page']+'\n'+it['url']+'\n'
    desc+='''ChatGPT Classic のメニューは当方で撮影しました。

■ 音楽
甘茶の音楽工房「日々是好日」
https://amachamusic.chagasi.com/music_nichinichikorekoujitsu.html

ナレーションには合成音声を使用しています。
#ChatGPT #ClaudeCode #生成AI
'''
    for name,txt in [('title',title),('description',desc)]:
        f=EXP/('AI-2026-'+name+'.txt')
        f.write_text(txt,encoding='utf8')
        assert f.read_text(encoding='utf8')==txt
    assert len(title)<100 and len(desc)<5000
    (HERE/'YOUTUBE_JA.md').write_text('# 投稿準備　v001\n\n## タイトル\n\n'+title+'\n\n## 概要欄\n\n'+desc+'\n## 管理メモ（貼り付け対象外）\n\n画像は Exports/v001/AI-2026-thumbnail.jpg。Content ID登録なし。投稿とユーザー採用はいずれも未確認。\n',encoding='utf8')
if __name__=='__main__':
    thumbnail()
    if (HERE/'timeline.json').exists():posting()
