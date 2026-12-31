"""Record the revision against v001, then add the revised proposal without acceptance."""
from narrate import HERE,HOME
import subprocess,sys,json
def apply(rev,action,data):
    op="year26-technical-"+action
    f=HOME/'Source/v002'/f'{op}.json'
    args=[sys.executable,'-m','tools.studio.content_workspace','apply','--action',action,'--project-id',HERE.parent.name]
    payload=dict(operation_id=op,expected_revision=rev,data=data)
    f.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf8')
    s=json.loads(subprocess.check_output(args+['--input',str(f)],cwd=HERE.parents[3]))
    print(action,s['project']['revision'])
if __name__=='__main__':
    duration=round(json.loads((HERE/'timeline.json').read_bytes())['seconds'])
    apply(5,'feedback',dict(proposal_id='year-v001',feedback_id='technical-brief',text='良いね。専門用語を平易な言葉に言い換えず、この分野で標準的に使われる正確な用語を用いて下さい。過度な噛み砕きや日常的な比喩は不要です。動画の修正をお願いします。',interpretation='既存男女とBGM、月ごとの構成を維持。日常的な例を取り除き、用語・図・読み・字幕に公式名称と実行条件を反映する。',kind='revision_request'))
    apply(6,'proposal',dict(proposal_id='year-v002',count_reason='同じエージェントの制御機能を月をまたいで比較できるよう、通年の1本を改訂する。',episodes=[dict(episode_id='year-full',title='2026年のChatGPTとClaude Code　エージェントの実行環境とタスク制御',overview='月ごとに2製品を比較し、24件の更新を通信経路、権限、実行条件と出力から解説する。',intended_message='クラウド上のタスク実行とマルチエージェントの協調動作を、製品ごとの仕様と対応付ける。',demo_idea='agent teamsとサブエージェントの通信経路、/loopと/goalの制御条件、/usageの集計値を図で比較。',article_role='公式更新履歴の掲載日、バージョン、利用条件、コマンドの補足。',duration_seconds=duration,capture_inspection_id='year-inspection')]))
