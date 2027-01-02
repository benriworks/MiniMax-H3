"""Retake selected lines only. A separate throwaway sentence protects the final syllables."""
from narrate import BASE, HERE, tts, json, time
import sys
from datetime import datetime, timezone


def record_group(name):
    rows = json.loads((HERE / 'lines.json').read_bytes())
    group = json.loads((HERE / 'retakes.json').read_bytes())[name]
    speakers = {rows[int(i)]['speaker'] for i in group}
    if len(speakers) != 1:
        raise ValueError("Use one voice for each pickup")
    text = '\n\n'.join(group.values()) + '\n\nそれじゃあ、また明日ね。'
    folder = BASE / 'outputs' / name
    if not folder.exists():
        latest = max(datetime.fromisoformat(json.loads(file.read_bytes())['submitted_at'])
                     for file in (BASE / 'outputs').glob('*/submission.json'))
        time.sleep(max(0, 22.4 - (datetime.now(timezone.utc) - latest).total_seconds()))
    result = tts.synthesize(folder, text, next(iter(speakers)), profile='quoted_dialogue_v2')
    print(name, result['voice'], round(result['seconds'], 3), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        record_group(name)
