"""Short-specific copy. The title and description files contain only pasteable content."""
from art import *
title='【ChatGPT × Claude Code】チャットを閉じても処理が続く？ 2026年の進化12選 #Shorts'
body="""チャットを閉じた後、AIに依頼したタスクはどこで実行されるのか。2026年のChatGPTとClaude Codeのアップデートから、各月1件ずつを選びました。

1月　ChatGPTのチャット履歴参照と出典リンク
2月　Claude Codeのagent teamsとチームメイト間の直接通信
3月　/loop でプロンプトを定期実行
4月　ChatGPT Images 2.0 の推論付き画像生成
5月　/goal でタスクの完了条件を指定
6月　Scheduled tasks で変更を検知したときだけ通知
7月　サブエージェントのバックグラウンド実行が標準に
8月　/usage でループ別のトークン使用量を確認
9月　dots が専用のクラウドコンピューターでタスクを継続
10月　GPT-6 と Intelligent UI
11月　/code-review でデフォルトブランチ直下の REVIEW.md を参照
12月　ChatとWorkのタブ統合を開始

会話を閉じた後の継続実行は、9月に取り上げたdotの専用環境での例です。通常のチャットやローカルの全セッションに共通する動作ではありません。提供プラン、設定、対象地域は発表当時の条件です。テスト結果・消費トークン数・グラフの値は説明用の例です。

公式更新履歴と引用元
OpenAI　ChatGPT release notes
https://help.openai.com/en/articles/6825453-chatgpt-release-notes
Anthropic　Claude Code changelog
https://code.claude.com/docs/en/changelog
Anthropic　Claude Codeのエージェントチームの構成図
https://code.claude.com/docs/ja/agent-teams
OpenAI　dotのコンピューターの画面
https://learn.chatgpt.com/docs/dots
OpenAI　Introducing dots
https://openai.com/index/introducing-dots/

日付は英語版の掲載日。公式資料の確認は2026年12月31日です。
ナレーションには合成音声を使用しています。
BGM　甘茶の音楽工房「日々是好日」
https://amachamusic.chagasi.com/music_nichinichikorekoujitsu.html

#ChatGPT #ClaudeCode #AIエージェント #Shorts"""
if __name__=='__main__':
    assert len(title)<100 and len(body)<5000
    thumb()
    for key,value in [('title',title),('description',body)]:
        dest=EXP/(NAME+'-'+key+'.txt')
        dest.write_text(value,encoding='utf8')
        assert dest.read_text(encoding='utf8')==value
    text='# 縦型ショート v001 の投稿案\n\n## タイトル\n\n'+title+'\n\n## 概要欄\n\n'+body+'\n\n## 管理メモ（貼り付け対象外）\n\n画像は Exports/short-v001/AI-2026-Short-v001-thumbnail.jpg。Content ID登録なし。非公開の試写用。採用・投稿は別途判断する。\n'
    (HERE/'YOUTUBE_JA.md').write_text(text,encoding='utf8')
