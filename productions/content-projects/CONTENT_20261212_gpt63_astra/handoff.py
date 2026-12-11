"""Save the review storyboard and a dated official screenshot in the Studio workspace."""

from register import R, D, O, cli, put, date, sources, json
from audio_mix import release

slug = "gpt-63-astra-video-sound"
asset_id = "app-rally-view"
shot = O / "refs" / f"{asset_id}.webp"
handoff = O / "blog-handoff/v01"
topic = "サーブ側から見た元の動画と、同じラリーの斜めおよび上からの推定図"
caption = "出典　OpenAI「GPT-6.3 Astra のご紹介」のテニスのデモから該当部分を引用。左はAI生成の動画、右は推定した軌道を別の視点で示したもの。"


def storyboard(kind):
    groups = [
        ("serve", "カメラの台数を問う", "3Dの球から対話する2人へ", "problem", ["rally"], ["release"]),
        ("front", "映像の由来を示す", "発表の見出しと公式の図", "evidence", ["rally"], ["release"]),
        (
            "mark",
            "音の間隔を聞く",
            "3次元のコートと打球・バウンド・返球の時刻",
            "try",
            ["rally"],
            ["release"],
        ),
        (
            "tilt",
            "高さと落下点を見分ける",
            "同じ軌道を別の視点から見る",
            "insight",
            ["rally"],
            ["release"],
        ),
    ]
    if kind == "short":
        groups += [
            (
                "guy",
                "短い録画で時刻と表示を尋ねる",
                "人物の問い、架空の画面と次回の案内",
                "action",
                ["audio"],
                ["release", "vr"],
            )
        ]
    else:
        groups += [
            ("guy", "通知音と完了を区別", "問いかけに続けて教材を6秒間再生", "problem", [], []),
            ("guess", "完了までの差を検算", "2秒と4秒を固定位置で比較", "insight", [], []),
            (
                "drop",
                "動画を添え時刻と根拠を尋ねる",
                "質問例を段階表示。同じ6秒を細かく確認",
                "action",
                ["audio"],
                ["release", "vr"],
            ),
            (
                "think",
                "長い作業の依頼を組み立てる",
                "架空の下書き編集、修正とテスト、公開前の停止",
                "try",
                ["work"],
                ["release", "pr"],
            ),
            (
                "bench",
                "評価の条件を読む",
                "数学の研究問題での推論強度maxと持続モードの比較",
                "evidence",
                ["work"],
                ["release"],
            ),
            (
                "plans",
                "利用枠をプランと対応させる",
                "提供5プランのうち3プランを強調",
                "evidence",
                ["volume"],
                ["release"],
            ),
            (
                "price",
                "テキスト料金と動画処理の違い",
                "1万入力と千出力を計算し動画の課金要素を示す",
                "evidence",
                ["price", "audio"],
                ["ref", "vr"],
            ),
            ("back", "録画の見直し方を確認", "2人のまとめとボール", "action", ["audio"], ["release"]),
        ]
    rows = json.loads((release(kind) / "timeline.json").read_text())
    ids = [r["id"] for r in rows]
    cuts = [ids.index(g[0]) for g in groups] + [len(ids)]
    scenes = []
    for i, (key, goal, visual, beat, claims, refs) in enumerate(groups):
        subset = rows[cuts[i] : cuts[i + 1]]
        desc = " ".join((r["text"] or "［試聴］").replace("\n", "") for r in subset)
        scenes.append(
            dict(
                scene_id=kind + "_" + key,
                purpose=goal,
                narration=desc,
                visual=visual,
                beat=beat,
                claim_ids=claims,
                source_ids=refs,
                asset_ids=[asset_id] if key == "front" else [],
                duration_seconds=sum(r["n"] for r in subset) / 24,
            )
        )
    return scenes


def project():
    return cli("get", "--project-id", D.name)


def map_assets():
    # Keep planned durations intact. Link representative local frames to the final timing.
    fresh = project()["project"]
    present = {a["asset_id"] for a in fresh["assets"]}
    for ep in fresh["episodes"]:
        k = ep["episode_id"]
        rows = storyboard(k)
        for scene in rows:
            key = scene["scene_id"].split("_", 1)[1]
            if key == "front":
                continue
            preview = O / f"qa/{k}/{key}.jpg"
            aid = k + "-" + key
            if aid not in present:
                put(
                    "asset",
                    "proof_" + aid,
                    asset_id=aid,
                    kind="original",
                    visibility="private",
                    path=preview.relative_to(R).as_posix(),
                    caption=scene["visual"],
                )
            scene["asset_ids"] = [aid]
        if any(not row.get("asset_ids") for row in ep["storyboard"]):
            put("storyboard", k + "_visuals", episode_id=k, scenes=rows)


def export():
    p = project()["project"]
    assert p["accepted_proposal"]["proposal_id"] == "plan_v01"
    if not any(a["asset_id"] == asset_id for a in p["assets"]):
        put(
            "asset",
            "figure",
            asset_id=asset_id,
            kind="official_capture",
            visibility="public",
            privacy_review="passed",
            path=shot.relative_to(R).as_posix(),
            alt=topic,
            caption=caption,
            source_url=sources[0][2],
            source_checked_at=date,
            blog_usage_review="passed",
            user_approved_for_blog=False,
        )
    for ep in p["episodes"]:
        k = ep["episode_id"]
        if not ep["storyboard"]:
            put("storyboard", k + "_board", episode_id=k, scenes=storyboard(k))
    if not p["article"].get("sections"):
        rows = [
            ("flight", "三つの音と軌道", ["rally"], ["release"]),
            ("demo", "6秒の録画と質問例", ["audio"], ["vr", "release"]),
            ("long", "持続モードの頼み方", ["work"], ["pr", "release"]),
            ("limits", "対象とテキスト料金", ["volume", "price", "audio"], ["ref", "release", "vr"]),
        ]
        parts = [
            dict(
                section_id=k,
                title=t,
                claim_ids=c,
                source_ids=s,
                asset_ids=[asset_id] if k == "flight" else [],
                episode_ids=["short", "full"] if k in ("flight", "demo") else ["full"],
            )
            for k, t, c, s in rows
        ]
        put("article", "blog", slug=slug, published=False, sections=parts)
    if not handoff.exists():
        print(cli("export-blog", "--project-id", D.name, "--handoff-version", "v01"))
    map_assets()
    state = project()
    print(state["project"]["revision"], state["checks"])


if __name__ == "__main__":
    export()
