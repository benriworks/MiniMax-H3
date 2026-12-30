"""Save the requested scope and research in Studio. No acceptance inferred."""
import json,sys,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
PID=HERE.name
base=Path('E:/CodexMedia/Projects/AIYear2026/Source/v001')
request="今年の1月から12月までのChatGPT、Claude Codeの進化を解説する動画を作成して。\nいつもの男女キャラ登場させ、動画作成のノウハウを確認し、BGMと声つきでお願い。"
title="2026年、ChatGPTとClaude Codeにどこまで任せられる？"
records=json.loads((HERE/'sources.json').read_bytes())['sources']
def run(rev,action,data):
    args=[sys.executable,'-m','tools.studio.content_workspace']
    op="year26-"+action
    if rev:
        data=dict(operation_id=op,expected_revision=rev,data=data)
        args+=['apply','--action',action,'--project-id',PID]
    else:
        data.update(operation_id=op,content_project_id=PID)
        args+=['create']
    f=base/f'{op}.json'
    f.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    s=json.loads(subprocess.check_output(args+['--input',str(f)],cwd=HERE.parents[2]))
    print(action,s['project']['revision'])
if __name__=='__main__':
    run(0,'create',dict(title=title,topic=request,format='longform'))
    run(1,'research',dict(research_id='official-year',summary='各社の公式履歴を各月1件ずつ。提供条件と初出・改善を区別。',checked_at='2026-12-31',sources=records))
    run(2,'capture',dict(inspection_id='year-inspection',target_feature='資料の参照とコマンド',status='available',checked_at='2026-12-31',route='追加メニュー / claude --help',app='ChatGPT Classic / Claude Code',login_state='ChatGPTはログイン済み。CLIは認証不要のヘルプで確認',feature_entry='Space のファイルを追加、Deep Research / --remote-control',display_result='現在の入口のみ',save_result='外部媒体フォルダ menu.png、CLIのテキスト',legibility='メニューを拡大確認。過去各月の再現はできない',result='実画面は撮影日を併記し、他は月別に説明図を用いる'))
    run(3,'proposal',dict(proposal_id='year-v001',count_reason='前月までの機能が後半の監視や検証にどうつながるかを一本で追う。',episodes=[dict(episode_id='year-full',title=title,overview='冬服の二人が勉強会の準備を例に毎月の変化を振り返る',intended_message='資料づくりと開発を分けて頼み、定員を照合する',demo_idea='実メニューと出典、収支の試算、申込上限テストの例',article_role='掲載日と対象条件、指示例を補う',duration_seconds=240,capture_inspection_id='year-inspection')]))
    run(4,'feedback',dict(proposal_id='year-v001',feedback_id='brief-v001',text=request,interpretation='2026年通年、既存男女の声とBGM付き。詳細構成と完成品の採用は別。',kind='comment'))
