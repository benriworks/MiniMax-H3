"""Record the two requests against v002, then add the revised proposal without acceptance."""
from narrate import HERE,HOME
import subprocess,sys,json
def apply(rev,action,data):
    op="year26-parallel-"+str(rev)+"-"+action
    f=HOME/'Source/short-v001'/f'{op}.json'
    args=[sys.executable,'-m','tools.studio.content_workspace','apply','--action',action,'--project-id',HERE.parent.name]
    payload=dict(operation_id=op,expected_revision=rev,data=data)
    f.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf8')
    s=json.loads(subprocess.check_output(args+['--input',str(f)],cwd=HERE.parents[3]))
    print(action,s['project']['revision'])
requests=[
  "もう1パターン作りましょう。\n文字は大きめ、声の速度を早口、1.2倍くらいにしたい。動画の月と月の間にはアイキャッチになるショートアニメーションを挿入。\n動画の最初の方に、AIの進化や各社のエンジニアに対する感謝を述べ、今私たちがここにいるのも、AIのおかげかもしれないね、で本編に入りましょう。\n各月の構成は今のままでいいですが、有名だったり効果の高いリリースは強調、それ以外はさらっと流します。\n各社のロゴ、ホームページやXの広報の引用も入れましょう。\ndotsやDuetがアシスタントの潮流を変えたことを強調しましょう。\n動画のド頭で、12月あたりにリリースされた効果音作成機能を紹介するデモを入れましょう。\n視聴には驚きを与えたい。まずは構成を考えて。",
  "さっき作った動画のショートバージョンも並行で作ってほしい。"
]
if __name__=='__main__':
    for i,(name,summary) in enumerate([
        ('third-plan','長尺v003は構成案のみ。従来24件の順序を残し、音の実演、感謝、9月dots・10月の別アプリClaude Duetを中心に組み立てる。'),
        ('first-short','既存の技術解説v002から縦型短縮版を1本制作。長尺v003の制作・採用は別。')]):
        apply(7+i,'feedback',dict(proposal_id='year-v002',feedback_id=name,text=requests[i],interpretation=summary,kind='revision_request'))
    apply(9,'proposal',dict(proposal_id='year-v003-short-v001',count_reason='月ごとの24件を維持した長尺の構成案と、技術解説v002の各月1件に絞った縦型動画で役割を分ける。',episodes=[
        dict(episode_id='year-full',title='この音も、AIが作った。ChatGPTとClaude Codeの2026年',overview='長尺v003構成案。12月のSound実演から始め、感謝の会話と11のアイキャッチを配した構成。',intended_message='アシスタントが次の指示の前に動く転機を、dotsとClaude Duetで描く。',demo_idea='同じ赤いボタンで効果音を比較。9月、10月の公式例で継続実行、提案と承認を追う。',article_role='公式原投稿と利用例、独立アプリの位置付けを補う。',duration_seconds=270,capture_inspection_id='year-inspection'),
        dict(episode_id='year-short',title='チャットを閉じても処理が続く？ 2026年の進化12選',overview='技術解説v002を月1件で再構成し、二人の対話と月間アニメーションを縦型で見せる。',intended_message='会話の外でも続くタスクと、セッション内の定期実行を区別する。',demo_idea='2月の公式構成図、3月と8月のループ例、9月のdotの画面と進捗。',article_role='実行場所と完了条件、確認方法の違いを比較する。',duration_seconds=round(json.loads((HERE/'edit.json').read_bytes())['seconds'],3),capture_inspection_id='year-inspection')]))
