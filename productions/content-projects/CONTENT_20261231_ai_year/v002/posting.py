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
    label(im,961,728,'エージェントの進化',68,WHITE,900)
    box(im,(242,859,1678,1047),AMBER,16)
    label(im,960,948,'実行環境とタスク制御',122,INK,900)
    im.resize((1280,720),Image.Resampling.LANCZOS).save(EXP/(NAME+'-thumbnail.jpg'),quality=95,subsampling=0)
    im.resize((384,216),Image.Resampling.LANCZOS).save(FR/'thumb-small.jpg',quality=95)
def posting():
    chapters=load(HERE/'timeline.json')['chapters']
    rows=['エージェントの実行環境とタスク制御','メモリとスキルのホットリロード','Deep Research と agent teams','File Library と /loop','ChatGPT Images 2.0 と /recap','スプレッドシート連携と /goal','スケジュールタスクと /rewind','ChatGPT Work とサブエージェントの並行実行','ブラウザーの認証と /usage のループ別集計','dots の実行環境と /diff','Intelligent UI と Claude Mods','ChatGPT Space と REVIEW.md','Chat と Work の統合、Remote Control の出力表示','実行環境・並行処理・完了条件・実行監視']
    title='【AI】ChatGPTとClaude Codeの進化 2026年版｜エージェントの実行環境とタスク制御を24件の更新で振り返る'
    desc='''Claude Codeのサブエージェントとagent teamsでは、エージェント間の通信経路がどう違うのか。/loopと/goalはそれぞれ何を指定して処理を継続するのか。ChatGPTではWorkの登場からChatとの統合までに、どこで何を実行できるようになったのか。

2026年1月から12月まで、OpenAIとAnthropicの公式更新履歴から月ごとに各製品1件、計24件を選びました。コマンドの実行条件、アクセス権、出力、トークン使用量を図と会話で解説します。

'''
    for i,heading in enumerate(rows):
        start=int(chapters[str(i)])
        desc+=f'{start//60:02}:{start%60:02} '+(f'{i}月　' if 1<=i<=12 else '')+heading+'\n'
    desc+='''
日付は公式の英語版掲載日です。発表当時のプラン・地域・設定により利用条件が異なり、段階的に提供された機能もあります。コード差分、テスト結果、トークン数は説明用の例です。実画面や公式資料の引用は12月31日に確認したもので、各月の操作録画ではありません。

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
        f=EXP/(NAME+'-'+name+'.txt')
        f.write_text(txt,encoding='utf8')
        assert f.read_text(encoding='utf8')==txt
    assert len(title)<100 and len(desc)<5000
    (HERE/'YOUTUBE_JA.md').write_text('# 投稿準備　v002\n\n## タイトル\n\n'+title+'\n\n## 概要欄\n\n'+desc+'\n## 管理メモ（貼り付け対象外）\n\n画像は Exports/v002/AI-2026-tech-v002-thumbnail.jpg。Content ID登録なし。投稿とユーザー採用はいずれも未確認。\n',encoding='utf8')
if __name__=='__main__':
    thumbnail()
    if (HERE/'timeline.json').exists():posting()
