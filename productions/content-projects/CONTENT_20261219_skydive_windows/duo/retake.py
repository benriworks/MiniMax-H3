"""New takes only. Audition and select the first sentence before using it."""

from pathlib import Path
import sys, time
from talk import OUT, clip
from tools.studio.dialogue_narration import synthesize

TAKES = {
    "switch": (
        "female",
        "描いてる途中でね、やっぱり、よるの景色にして、って、文字で送ったの。　ほら、ここ。",
    ),
    "keep": ("male", "ほんとだ。みどりのおかは、そのまま残ってる！　ふしぎだね。"),
    "house": ("male", "赤い屋根がついた！　家は、ここから描き始めたんだね。　次はどうなるかな。"),
    "reply": ("female", "描いてる途中で、やっぱり夜にして、って文字で送ったの。　ほら、ここを見て。"),
    "generated": ("male", "それって、画像を一枚、生成しただけじゃないの？　ちょっと見せて。"),
    "paint": ("female", "よく見て。ペイントの図形と塗りつぶしを使って、描いてるよ。　ほら、ここ。"),
    "key": ("female", "文字で送るよ。作業中に、もう一度、入力欄を選ぶの。　ここを見て。"),
    "blue": ("male", "あっ、空だけ変わった！　丘はそのままだ！　すごいなあ。"),
    "round": ("male", "あれ？　これじゃ満月だよ。　どうするんだろう？"),
    "short": (
        "female",
        "ウィンドウズ版チャットジーピーティーの、スカイダイブ。ペイントで描いてる途中に、文字で指示を変えたの。　ここを見て。",
    ),
    "wonder": ("male", "絵を描いてる途中で、昼を夜に変えられるの？　やってみようよ。"),
}
if __name__ == "__main__":
    clip()
    assert sys.argv[1] == "--generate"
    last = 0
    for key in sys.argv[2:]:
        sex, words = TAKES[key]
        target = OUT / "voice/duo-v04" / key
        if target.exists():
            raise RuntimeError("Review existing take first")
        time.sleep(max(0, 22.2 + last - time.monotonic()))
        last = time.monotonic()
        proof = synthesize(target, words, sex, profile="standard")
        print(key, round(proof["seconds"], 3), flush=True)
