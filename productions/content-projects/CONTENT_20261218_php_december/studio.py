"""Register the production as a proposal plus evidence without inferring user acceptance."""
from base import HERE,ROOT,MEDIA,OUT,sys,data,write,read,digest
import subprocess,json
from edit import plan
DATE="2026-12-18"
PID=HERE.name
BRIEF="phpの新しい脆弱性が公表されました。リポジトリのルールに従って、解説動画の作成をお願いします。作成後は必ず動画をチェックし、構成をブラッシュアップして下さい"
def cli(op,body=None,**opts):
    cmd=[sys.executable,"-B","-X","utf8","-m","tools.studio.content_workspace",op,"--workspace",str(MEDIA)]
    for key,v in opts.items():cmd.extend(["--"+key.replace("_","-"),str(v)])
    if body:
        path=OUT/"studio-operations"/(body["operation_id"]+".json")
        write(path,body)
        cmd+=["--input",str(path)]
    res=subprocess.run(cmd,cwd=ROOT,encoding="utf-8",capture_output=True)
    if res.returncode:raise RuntimeError(res.stdout[-700:]+res.stderr[-700:])
    return json.loads(res.stdout)
def main():
    known=any(p["content_project_id"]==PID for p in cli("list")["items"])
    state=cli("get",project_id=PID) if known else cli("create",dict(operation_id="dec-php-create",content_project_id=PID,
        title="PHP 12月更新とApache・PHP-FPMの確認点",topic=BRIEF,audience="サイトの運営担当者と保守担当者",format="full"))
    def apply(action,key,**payload):
        nonlocal state
        op="dec-php-"+key
        receipt=OUT/"studio-operations"/(op+"-applied.json")
        if receipt.exists():return
        state=cli("apply",dict(operation_id=op,expected_revision=state["project"]["revision"],data=payload),project_id=PID,action=action)
        write(receipt,dict(revision=state["project"]["revision"]))
    sources=data(HERE/"sources.json")
    apply("research","research",research_id="december",checked_at=DATE,summary="5系列の変更履歴から15件を抽出し、個別告知と照合。Criticalは5件。",
          sources=[dict(source_id=k,checked_at=DATE,kind="official",**v) for k,v in sources.items()])
    apply("capture","chrome",inspection_id="chrome",status="available",checked_at=DATE,target_feature="公開日と修正版の照合",
          app="Google Chrome",login_state="ログイン不要",feature_entry="php.netなど発信元の公開ページ",
          display_result="告知、変更履歴、マニュアル、配布方針を確認",route="PCのChromeをPlaywrightで開く",
          result="公式画面5箇所を抜粋",save_result="原本3000×1920と引用用の矩形を保存",legibility="番号と実行方式は大きな文字で併記",shots=[])
    for row in data(HERE/"captures.json"):
        k=row["id"]
        apply("asset","asset-"+k,asset_id=k,kind="official_capture",visibility="public",privacy_review="passed",
              blog_usage_review="passed",user_approved_for_blog=False,path=(OUT/row["quote"]["path"]).relative_to(MEDIA).as_posix(),
              width=row["size"][0],height=row["size"][1],sha256=row["quote"]["sha256"],source_url=row["url"],
              source_checked_at=DATE,alt=sources[k]["title"],caption=sources[k]["title"])
    for a in data(HERE/"article-qc.json")["assets"]:
        if a["id"] not in ("paths","order"):continue
        k=a["id"];desc={"paths":"Apacheの内部と別プロセスでPHPを動かす違い","order":"元の処理とエラー処理の終了順"}[k]
        apply("asset","asset-"+k,asset_id=k,kind="original",visibility="public",privacy_review="passed",
              blog_usage_review="passed",user_approved_for_blog=False,path=(OUT/"blog-handoff/review-v01"/a["path"]).relative_to(MEDIA).as_posix(),
              width=a["size"][0],height=a["size"][1],sha256=a["sha256"],alt=desc,caption=desc)
    for ed,why in [("v01","11月対応済みのサイトで更新の必要性と確認先をひと続きで説明する。"),
                   ("v02","初稿の試写後、修正版一覧を冒頭に移し、深刻度の区別とRemiの実例を追加。"),
                   ("v03","2台詞の聞き取りを改善。5件の分類と7章の順を保つ。")]:
        tl,_=plan(ed)
        ep=dict(episode_id="december",title=read(HERE/"title-v03.txt").strip(),overview=why,
                intended_message="実行方式と配布元を特定し、12月分が稼働サイトに反映されたか確認する。",
                demo_idea="公式告知の読み取りと、フォーム処理とエラー表示の時間軸の比較。",article_role="個別の条件、配布元と問い合わせ文。",
                duration_seconds=round(tl["seconds"]),capture_inspection_id="chrome")
        apply("proposal","plan-"+ed,proposal_id="dec-php-"+ed,episodes=[ep],count_reason=why,production_candidate=ed)
        if ed=="v01":apply("feedback","brief",proposal_id="dec-php-v01",feedback_id="request",kind="comment",text=BRIEF,
                           interpretation="既存PHP解説の新作と書き出し後の構成改善の依頼。完成版の採用・公開は未確認。")
    sections=[("versions","12月の変更",["release","november","changes","support"],["release"],"5系列を更新し8.4系は8.4.29。"),
        ("execution","設定と実行方式",["apache","include","storage","jit","mysql","shell","manual"],["paths","order"],"Apacheモジュールの2件と異常終了で一時ファイルが残る問題を分ける。"),
        ("provider","配布元と更新後の確認",["remi","backport"],["remi"],"配布元の対応と稼働環境への適用状況は別に確認する。")]
    for key,t,s,a,note in sections:
        apply("claim","claim-"+key,claim_id=key,basis="official",checked_at=DATE,text=note,source_ids=s,asset_ids=a)
    md=OUT/"blog-handoff/review-v01/article-draft-v01.md"
    assert digest(md)==digest(HERE/md.name)
    apply("article","draft",version="v01",slug="php-security-december-2026",destination="benriworks/blog",published=False,
        draft_path=md.relative_to(MEDIA).as_posix(),sections=[dict(section_id=k,title=t,source_ids=s,asset_ids=a,claim_ids=[k]) for k,t,s,a,_ in sections])
    state=cli("get",project_id=PID)
    p=state["project"]
    write(OUT/"studio-state.json",state)
    assert p["accepted_proposal"] is None and len(p["proposals"])==3 and p["feedback"][0]["text"]==BRIEF
    if not (OUT/"blog-handoff/v01").exists():cli("export-blog",project_id=PID,handoff_version="v01")
    print(PID,p["revision"],len(p["assets"]),p["proposals"][-1]["proposal_id"],p["accepted_proposal"])
if __name__=="__main__":main()
