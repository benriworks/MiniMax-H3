"""Matched artwork and YouTube drafts. A chapter starts on the second containing its first frame."""

import json
from scenes import Board, stage, orbit, LIME, WHITE, MUTED, ICE, INK, O, D, cv2
from register import sources

kit = O / "youtube/v01"
titles = {
    "short": "【ChatGPT】GPT-6.3 Astraが打球音から軌道を読む｜1.4秒のラリー",
    "full": "【ChatGPT】GPT-6.3 Astraで動画の音を読む｜6秒の練習問題と持続モード・利用枠・API料金",
}
chapters = [
    ("serve", "打球音から3Dの軌道を推定"),
    ("mark", "1.40秒のラリーを音で追う"),
    ("guy", "6秒の練習問題　通知音は完了の合図？"),
    ("replay", "音が鳴った瞬間の画面を確認"),
    ("drop", "動画を添えて時刻と根拠を聞く"),
    ("think", "持続モードで不具合を調べるには"),
    ("bench", "数学の研究問題での評価と条件"),
    ("plans", "提供プランと3倍の利用枠"),
    ("price", "API料金を計算してみる"),
    ("back", "短い録画で試す最初の一問"),
]


def cover(k):
    v = k == "short"
    f = Board(v)
    f.bg(1.1)
    if v:
        f.intro(0.61, 1.33, True)
        f.wave(82, 108, 155, 74, 1.12, LIME, 26)
        f.text(274, 108, "ChatGPT", 46, ICE, 690)
    else:
        stage(f, 1420, 574, 1150, 756, 0.52, 0.64, 1.4, showall=True, bright=0.8, radius=18)
        f.grad(0, 0, 1330, 1080, INK, INK, 0.98, 0)
        orbit(f, 1430, 436, 330, 1.3)
        f.wave(101, 117, 166, 79, 0.66, LIME, 26)
        f.text(307, 117, "ChatGPT", 51, ICE, 730)
        f.num(91, 321, "GPT-6.3", 212, WHITE, 855)
        f.num(75, 600, "Astra", 365, LIME, 830)
        f.text(95, 899, "音が鳴ったのは何秒？", 105, WHITE, 900)
    f.write(kit / f"{k}-cover.jpg")
    cv2.imwrite(
        str(O / f"qa/thumb-{k}.jpg"),
        cv2.resize(f.data[:, :, :3], (180, 320) if v else (320, 180), interpolation=cv2.INTER_AREA),
    )


def write():
    kit.mkdir(exist_ok=True, parents=True)
    urls = {s: u for s, t, u in sources}
    starts = {
        r["id"]: r["start"] // 24 for r in json.loads((O / "release/v01/full/timeline.json").read_text())
    }
    ts = "\n".join(f"{starts[i]//60}:{starts[i]%60:02} {title}" for i, title in chapters)
    descriptions = {
        "short": f"""最初の打球から返球まで、わずか1.4秒。途中で一度だけ、低い音が聞こえます。ボールが地面に当たったのはどこでしょう？

GPT-6.3 AstraがAI生成のテニス映像を分析したOpenAIの事例を紹介します。3つの音は公式デモの時刻に合わせて作り、軌道は説明用に描きました。

フル版では、6秒の録画で通知音と画面の関係を確かめます。

出典　OpenAI「GPT-6.3 Astra のご紹介」
{urls['release']}

音声　VOICEVOX Nemo
#ChatGPT #GPT63Astra #Shorts""",
        "full": f"""通知音が鳴ったとき、動画の書き出しは終わっていた？　6秒の録画を一緒に見て、耳で聞いたことと画面で確認できることを比べてみましょう。

OpenAIのテニスの例から、GPT-6.3 Astraに動画を渡すときの質問の作り方、CodexとResponses APIの持続モード、プラン別の利用枠、テキストの料金計算までを紹介します。

{ts}

録画に添える質問例
「通知音が鳴った時刻と、その瞬間の画面表示を教えてください。完了表示に切り替わった時刻も示してください。見聞きできた事実と推測を分け、判断できないことは不明としてください。」

テニスはOpenAIのAI生成動画を使った事例です。打球音は公式デモの間隔に合わせて合成し、軌道は説明用に描きました。書き出し画面と通知音は自作の練習用素材です。答え合わせには素材のタイムラインを使いました。

2026年12月12日（日本時間）の発表・資料に基づきます。3倍の利用枠はPlus、Pro、BusinessでGPT-6.2 Astraと比べた値です。0.12ドルは標準料金でキャッシュを使わず、テキストを1万トークン入力して千トークン出力する例です。動画の処理費は含みません。

OpenAI公式資料
GPT-6.3 Astra のご紹介
{urls['release']}
動画の分析
{urls['vr']}
持続モード
{urls['pr']}
モデルの仕様と料金
{urls['ref']}

音声　VOICEVOX Nemo
#ChatGPT #GPT63Astra #Codex""",
    }
    doc = "# YouTube投稿案 v01\n\n2026-12-12 ／ 2本ともレビュー用。投稿・公開は未実施。Content ID登録なし。見出しの次の枠内を概要欄に使う。\n"
    for k in titles:
        cover(k)
        (kit / f"{k}-title.txt").write_text(titles[k] + "\n")
        (kit / f"{k}-description.txt").write_text(descriptions[k] + "\n")
        doc += f"\n## {titles[k]}\n\n画像は `youtube/v01/{k}-cover.jpg`。\n\n```text\n{descriptions[k]}\n```\n"
    (D / "YOUTUBE_DRAFTS_JA.md").write_text(doc)


if __name__ == "__main__":
    write()
