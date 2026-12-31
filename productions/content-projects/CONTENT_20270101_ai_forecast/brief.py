"""Register the original request and one proposal. Existing projects are read only."""
from pathlib import Path
import json
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROJECT = "CONTENT_20270101_ai_forecast"
DATE = "2027-01-01"
PROPOSAL = "ai-forecast-v001"
INSPECTION = "forecast-no-product-demo"
sys.path.insert(0, str(ROOT))

from tools.studio.content_workspace import ContentWorkspace, StudioDatabase, workspace_path


def inputs():
    resume = (HERE / "RESUME_AND_KNOWHOW_JA.md").read_text(encoding="utf-8")
    quote = re.search(r"^> (2027年を祝うショート動画[^\n]+)\n> (予想の合間には、[^\n]+)", resume, re.M)
    if not quote:
        raise ValueError("原文の2行を照合できません")
    request = "\n".join(quote.groups())
    article = (HERE / "SOURCES_JA.md").read_text(encoding="utf-8")
    pattern = r"^- (.+?) (\d{4})年(\d{1,2})月(\d{1,2})日(?:更新)?。\[(.+?)\]\((https://[^)]+)\)"
    sources = []
    for issuer, y, m, d, title, url in re.findall(pattern, article, re.M):
        day = f"{y}-{int(m):02}-{int(d):02}"
        source = dict(source_id=f"forecast-source-{len(sources)+1}", title=title, publisher=issuer,
                      url=url, checked_at=DATE, kind="official")
        source["updated_at" if issuer == "Adobe" else "published_at"] = day
        sources.append(source)
    if len({s["url"] for s in sources}) != 6:
        raise ValueError("一次資料6件を照合できません")
    return request, sources


def register(studio):
    request, sources = inputs()
    studio.create(dict(content_project_id=PROJECT, operation_id="forecast27-create",
                       title="2027年のAI進化予想ベスト5", topic=request,
                       audience="AIが日々の生活にどう関わるかに関心がある人"))
    changes = [
        ("research", dict(research_id="forecast-research", checked_at=DATE, sources=sources,
                          summary="音声間翻訳、動画編集、端末内の解析と動画検索、洗濯物の収納実験、代替便の再予約の公式資料を確認。5つの発展例と順位は出演する二人の予想。実用化日や提供の確約はない。")),
        ("capture", dict(inspection_id=INSPECTION, target_feature="将来の生活場面の予想",
                         checked_at=DATE, status="uninspected", applicable=False, shots=[],
                         result="製品操作の実演は対象外。特定アプリの実機検証や画面撮影は行っていない。")),
        ("proposal", dict(proposal_id=PROPOSAL,
                          count_reason="本人指定のショート1本を縦型で構成し、新年の挨拶から5件のカウントダウンまでを続けて見せる。",
                          episodes=[dict(episode_id="forecast-short", capture_inspection_id=INSPECTION,
                                         title="2027年のAI進化予想ベスト5", duration_seconds=60,
                                         overview="第5位から同時通訳、動画の部分編集、圏外での動画検索、家事ロボット、旅のAIエージェントを発表する。",
                                         intended_message="二人の主観で、AIが暮らしをどう変えるかを具体的に予想する。",
                                         demo_idea="和服の男女が正月の挨拶をし、打音と動く順位CGで5つの想像上の場面をつなぐ。",
                                         article_role="6件の一次資料で確認できる技術と各順位の予想を区別する。")])),
        ("feedback", dict(proposal_id=PROPOSAL, feedback_id="forecast-original-request",
                          kind="comment", text=request, interpretation="提案前の本人の制作依頼。新春ショート1本、和服、5件、ジングル、動く順位CGを指定。個別の順位案、完成品、投稿や公開の承認ではない。")),
    ]
    for revision, (action, data) in enumerate(changes, 1):
        studio.apply(PROJECT, action, dict(operation_id=f"forecast27-{action}",
                                           expected_revision=revision, data=data))


if __name__ == "__main__":
    if HERE.name != PROJECT:
        raise ValueError("対象の案件フォルダーを確認してください")
    # Use the CLI's built-in service for in-memory input. No staging JSON or custom database.
    db = StudioDatabase(workspace_path(ROOT, "outputs/studio/studio.sqlite3"), workspace=ROOT, recover=False)
    service = ContentWorkspace(ROOT, db)
    try:
        service.get(PROJECT)
    except KeyError as error:
        if error.args != (PROJECT,):
            raise
        register(service)
    response = subprocess.check_output([sys.executable, "-B", "-m", "tools.studio.content_workspace",
                                        "get", "--project-id", PROJECT], cwd=ROOT)
    result = json.loads(response)
    project = result["project"]
    print(PROJECT, project["revision"], project["phase"], project["accepted_proposal"])
    print([(h["revision"], h["action"]) for h in result["history"]])
