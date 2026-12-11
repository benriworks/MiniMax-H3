"""Build the dated brief with the repository CLI. No implied acceptance."""

from pathlib import Path
import json, subprocess, sys

D = Path(__file__).resolve().parent
R = D.parents[2]
O = R / "outputs/content-projects" / D.name
C = O / "_private"
date = "2026-12-12"
sources = [
    ("release", "GPT-6.3 Astra のご紹介", "https://openai.com/ja-JP/index/introducing-gpt-6-3-astra/"),
    ("rss", "OpenAI News", "https://openai.com/news/rss.xml"),
    ("notes", "Model Release Notes", "https://help.openai.com/en/articles/9624314-model-release-notes"),
    ("ref", "GPT-6.3 Astra Model", "https://developers.openai.com/api/docs/models/gpt-6.3-astra"),
    (
        "vr",
        "Video understanding",
        "https://developers.openai.com/api/docs/guides/tools-video-understanding",
    ),
    ("pr", "Persistent reasoning", "https://developers.openai.com/api/docs/guides/persistent-reasoning"),
]
eps = [
    (
        "short",
        "打球から返球までの1.40秒",
        "音と映像から球の軌道を推定する公式事例",
        "録画を見直すときは、時刻と根拠を一緒に聞く",
        52,
        "打球、バウンド、返球の音を時刻に合わせて再構成",
        "3つのマーカーを出典へリンク",
    ),
    (
        "full",
        "動画で音が鳴ったのはいつ？",
        "公式デモ、架空の書き出し画面、持続モード、利用枠と単価",
        "音を手掛かりに確認する方法と長い仕事の任せ方を分けて知る",
        210,
        "音と完了表示を別々に記録した短い映像で照合",
        "入力例、検算、料金の条件と参照先",
    ),
]
claims = [
    (
        "rally",
        "AI生成のテニス動画の音と動きから3D軌道を推定。公式の打球・バウンド・打球マーカーは1.337、2.017、2.737秒。",
        ["release"],
    ),
    ("work", "CodexとResponses APIに持続モード。APIはベータ版。", ["release", "pr"]),
    ("volume", "GPT-6.2 Astraと比べた3倍の利用枠はChatGPT Plus・Pro・Business向け。", ["release"]),
    (
        "price",
        "標準のテキスト100万トークン単価は入力8ドル、キャッシュ入力0.40ドル、出力40ドル。入力272,000超は別料金。",
        ["ref"],
    ),
    (
        "audio",
        "ChatGPTとCodexで音声・動画の理解を順次提供。APIでの動画読み取りは処理したフレームと音声に課金。",
        ["release", "vr"],
    ),
]


def cli(*args, body=None):
    cmd = [sys.executable, "-m", "tools.studio.content_workspace", *args]
    if body is not None:
        path = C / (body["operation_id"] + ".json")
        path.write_text(json.dumps(body, ensure_ascii=False, indent=2))
        cmd.extend(["--input", str(path)])
    return json.loads(subprocess.check_output(cmd, cwd=R))


def put(act, tag, **data):
    project = cli("get", "--project-id", D.name)["project"]
    return cli(
        "apply",
        "--project-id",
        D.name,
        "--action",
        act,
        body=dict(operation_id="op_" + tag, expected_revision=project["revision"], data=data),
    )


if __name__ == "__main__":
    C.mkdir(parents=True, exist_ok=True)
    cli(
        "create",
        body=dict(
            operation_id="op_astra_01",
            content_project_id=D.name,
            title="【ChatGPT】GPT-6.3 Astraと音の手掛かり",
            topic="GPT-6.3 Astraの発表を縦と横の動画で紹介",
        ),
    )
    put(
        "research",
        "sources",
        research_id="research_one",
        summary="日本時間12月12日。公式事例と自作練習を区別。比較と単価は条件を併記。",
        checked_at=date,
        sources=[
            dict(source_id=i, title=t, url=u, kind="official", checked_at=date) for i, t, u in sources
        ],
    )
    put(
        "capture",
        "windows",
        inspection_id="windows",
        target_feature="ChatGPTのモデルと動画ファイル入力",
        status="blocked",
        checked_at=date,
        route="デスクトップのプロジェクト一覧、接続実行環境、マウント、CLIの状態を確認",
        result="ローカル実画面の代わりにOpenAI日本語発表のデモを撮影",
        app="ChatGPT / Codex",
        login_state="クラウドのCodex CLIはログイン済み。Windows側の状態は不明",
        feature_entry="ローカルPCの画面を操作する接続なし",
        display_result="Windows実画面は未取得",
        save_result="クラウドで公式Web引用をPNG保存",
        legibility="実機は未確認。公式ページの図と各部を切り分ける",
    )
    put(
        "proposal",
        "plan",
        proposal_id="plan_v01",
        count_reason="指定の縦横2本。前者は一つのラリー、後者は仕事の例と提供条件。",
        episodes=[
            dict(
                episode_id=i,
                title=t,
                overview=ov,
                intended_message=m,
                duration_seconds=n,
                demo_idea=de,
                article_role=ar,
                capture_inspection_id="windows",
            )
            for i, t, ov, m, n, de, ar in eps
        ],
    )
    for i, t, s in claims:
        put("claim", "fact_" + i, claim_id=i, text=t, checked_at=date, basis="official", source_ids=s)
    print(cli("get", "--project-id", D.name)["project"]["revision"])
