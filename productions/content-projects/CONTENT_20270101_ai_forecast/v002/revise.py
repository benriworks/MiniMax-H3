"""Append the v002 request, references and unaccepted proposal via the Studio CLI."""
import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PROJECT = "CONTENT_20270101_ai_forecast"
PREVIOUS = "ai-forecast-v001"
PROPOSAL = "ai-forecast-v002"
FEEDBACK = "forecast-impact-request"
RESEARCH = "forecast-research-v002"
DATE = "2027-01-01"
REQUEST = "内容は良いです。AI進化の5つにインパクトを持たせて。1位はシンギュラリティで。"


def cli(command, *args):
    return json.loads(subprocess.check_output(
        [sys.executable, "-B", "-m", "tools.studio.content_workspace", command,
         "--project-id", PROJECT, *args], cwd=ROOT))


def references():
    memo = (HERE / "SOURCES_JA.md").read_text(encoding="utf-8")
    article = (HERE / "ARTICLE_JA.md").read_text(encoding="utf-8")
    entries = []
    for publisher, title, url in re.findall(r"^- (.+?)。\[(.+?)\]\((https://[^)]+)\)", memo, re.M):
        if url == "https://ntrs.nasa.gov/citations/19940022856":
            # NTRS publication date of the Vision 21 proceedings.
            publisher, date = "Vernor Vinge、Vision 21 会議録", "1993-12-01"
        else:
            publisher, y, m, d = re.fullmatch(r"(.+) (\d{4})年(\d+)月(\d+)日", publisher).groups()
            date = f"{y}-{int(m):02d}-{int(d):02d}"
        if publisher == "同著者、Nature":
            publisher = "Szymanskiほか、Nature"
            title = "Author Correction: " + entries[-1]["title"]
        kind = "first_hand" if "Nature" in publisher or "Vinge" in publisher else "official"
        entries.append(dict(source_id=f"forecast-v002-source-{len(entries)+1}", kind=kind,
                            publisher=publisher, title=title, url=url, checked_at=DATE, published_at=date))
    urls = set(re.findall(r"\]\((https://[^)]+)\)", article))
    if len(entries) != 7 or len(urls) != 7 or urls != {s["url"] for s in entries}:
        raise ValueError("記事と出典メモの一次資料7件が一致しません")
    return entries


def main():
    if HERE.parent.name != PROJECT or HERE.name != "v002":
        raise ValueError("対象案件と版が一致しません")
    original = cli("get", "--revision", "5")["project"]
    if original["proposals"][-1]["proposal_id"] != PREVIOUS or original["accepted_proposal"]:
        raise ValueError("初版の企画状態が一致しません")
    sources = references()
    changes = [
        ("feedback", dict(proposal_id=PREVIOUS, feedback_id=FEEDBACK, kind="revision_request",
                          text=REQUEST, interpretation="新春の和装と順位発表の構成を維持し、5件の題材を大胆に改訂する。1位は本人指定のシンギュラリティ。2〜5位の具体案、完成品の採用や公開は未確認。")),
        ("research", dict(research_id=RESEARCH, checked_at=DATE, sources=sources,
                          summary="音声翻訳、ワールドモデル、自律型実験室と著者訂正、異機種間の技能転移、コードの自己改良、技術的特異点の論考を照合。実験で確認された範囲と、2027年の予想を区別する。")),
        ("proposal", dict(proposal_id=PROPOSAL, count_reason="新春ショート1本で、実現したときのインパクトが大きい順に選んだ5件をカウントダウンする。",
                          episodes=[dict(episode_id="forecast-short", capture_inspection_id="forecast-no-product-demo",
                                         title="2027年のAI進化予想ベスト5", duration_seconds=60,
                                         overview="第5位は本人の声で多言語同時配信、第4位は映画の世界を自由に探索、第3位は自律型AI研究所、第2位はロボットが世界規模で技能を共有、第1位はシンギュラリティ。",
                                         intended_message="AIが次世代のAIを設計し、その改良が加速すると、人間の予測を超える変化が起きるかもしれない。2027年の到来は仮説として描く。",
                                         demo_idea="和装の二人と和太鼓、動く順位CGを継承。富士山への飛行やおせちの盛り付けなどを描き、最後にAIが次のAIを設計する連鎖を見せる。",
                                         article_role="一次資料7件と予想を照合し、再帰的自己改善の過程とシンギュラリティの仮説を区別する。")]))
    ]
    # Fixed operation IDs and expected revisions let the CLI resume partial runs
    # while rejecting a changed request or a competing edit.
    with TemporaryDirectory(prefix="forecast27-") as folder:
        path = Path(folder) / "operation.json"
        for revision, (action, data) in enumerate(changes, 5):
            body = dict(operation_id=f"forecast27-v002-{action}", expected_revision=revision, data=data)
            path.write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
            cli("apply", "--action", action, "--input", str(path))
    result = cli("get", "--revision", "8")
    p = result["project"]
    proposal = p["proposals"][-1]
    if not (all(p[k][:-1] == original[k] for k in ("feedback", "research", "proposals"))
            and p["feedback"][-1]["text"] == REQUEST and p["feedback"][-1]["kind"] == "revision_request"
            and p["feedback"][-1]["proposal_id"] == PREVIOUS and p["research"][-1]["sources"] == sources
            and proposal["proposal_id"] == PROPOSAL and RESEARCH in proposal["based_on_research"]
            and FEEDBACK in proposal["based_on_feedback"] and p["phase"] == "awaiting_feedback"
            and p["accepted_proposal"] is None):
        raise RuntimeError("再読したStudio案件の履歴・提案・参照が一致しません")
    print(PROJECT, p["revision"], PROPOSAL, p["phase"], p["accepted_proposal"], len(sources))
    print([(item["revision"], item["action"]) for item in result["history"]])


if __name__ == "__main__":
    main()
