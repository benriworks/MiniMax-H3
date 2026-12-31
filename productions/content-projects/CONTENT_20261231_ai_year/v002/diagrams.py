"""Technical diagrams for the 2026 release retrospective.

Panel order follows sources.json. Numeric examples use synthetic inputs.
The Deep Research menu is the only desktop screenshot inside these panels.
"""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

from timeline import HERE, SRC


W, H = 1160, 442
INK = '#112335'
SOFT = '#455a68'
WHITE = '#ffffff'
MINT = '#69efd0'
CORAL = '#ffac81'
GREEN = '#007567'
RUST = '#a9421c'
AMBER = '#ffde70'
BLUE = '#3749bb'
LIGHT = '#b9ccda'
NIGHT = '#070c1c'
TITLES = [
    'メモリのチャット履歴参照を改善', 'スキルのホットリロード',
    'Deep Research のリサーチプラン', 'agent teams の試験公開',
    'File Library でファイルを再利用', '/loop でプロンプトを定期実行',
    'ChatGPT Images 2.0', '/recap でセッションを要約',
    'Excel・Google Sheets 連携', '/goal で完了条件を指定',
    'スケジュールタスクの条件付き通知', '/rewind で会話を再開',
    'ChatGPT Work の提供開始', 'サブエージェントの並行実行',
    'Work の認証後のブラウザー操作', '/usage にループ別の統計を追加',
    'dots のクラウド実行環境', '/diff で未コミットの差分を表示',
    'GPT-6 と Intelligent UI', 'Claude Mods の組み込み拡張',
    'ChatGPT Space を Plus に拡大', 'REVIEW.md でレビュー規約を共有',
    'Chat と Work のタブ統合開始', 'Remote Control のライブ出力',
]
NOTES = [
    'Plus・Pro  ／  チャット履歴の参照が有効な場合',
    '個人またはプロジェクトの .claude/skills が対象',
    'Plus・Pro から順次提供  ／  調査中も方針を変更可能',
    'リサーチプレビュー  ／  明示的な有効化が必要',
    'アップロード・生成したファイルを自動保存  ／  一時チャットは対象外',
    'セッション内で実行  ／  5m は指定した実行間隔',
    '推論付きの画像生成は当時の有料プランで Thinking または Pro を選択',
    '自動要約は /config で設定  ／  /recap で手動実行',
    '世界展開  ／  アドインの導入とサインインが必要',
    '複数ターンにわたり実行  ／  完了条件の達成は保証されない',
    'Scheduled tasks  ／  対象プランへ順次提供  ／  最大で毎時1回',
    '対象は会話の再開  ／  外部システムの変更は復元されない',
    '連携アプリやファイルのアクセス権限に従う',
    'バックグラウンド実行が既定に  ／  agent teams とは別機能',
    'Plus・Pro の Web・モバイル版  ／  対応サイトに限定',
    'ループごとに実行回数、消費トークン数、最終実行時刻を表示',
    '当初は対象地域の18歳以上の Pro・Business Premium に段階提供',
    '全画面モード  ／  /diff で差分パネルの表示を切り替え',
    'Chat で提供  ／  Pro 推論では Intelligent UI は対象外',
    '当初は Anthropic 直提供でテレメトリが有効なセッションが対象',
    '18歳以上の Plus へ順次提供  ／  共同編集にはアクセス権限が必要',
    'ローカルの /code-review がデフォルトブランチ直下の規約を参照',
    'Plus・Pro・Business から順次  ／  クラウド編集は推論レベル Medium 以上',
    'Remote Control セッションで実行中のコマンド出力を配信',
]


@lru_cache(100)
def font(s, b):
    f = ImageFont.truetype(str(HERE.parents[3] / 'studio/public/template-assets/NotoSansJP-Variable.ttf'), s)
    f.set_variation_by_axes([b])
    return f


@lru_cache(1600)
def tile(value, size, color, b):
    f = font(size, b)
    x, y, right, bottom = f.getbbox(value)
    t = Image.new('RGBA', (right - x + 4, bottom - y + 4))
    ImageDraw.Draw(t).text((2 - x, 2 - y), value, color, font=f)
    return t


def label(im, x, y, value, size, col=INK, b=750, anchor='c', width=None):
    t = tile(value, size, col, b)
    x = round(x - {'c': .5, 'l': 0, 'r': 1}[anchor] * t.width)
    y = round(y - t.height * .5)
    if ((width is not None and t.width > width) or min(x, y) < 0
            or x + t.width > im.width or y + t.height > im.height):
        raise ValueError((value, x, y, t.size, im.size, width))
    im.paste(t, (x, y), t)


def box(im, coords, c, r=20, edge=None, w=3):
    ImageDraw.Draw(im).rounded_rectangle(tuple(round(i) for i in coords), r, c, edge, w)


def ln(im, pts, c=INK, w=5):
    ImageDraw.Draw(im).line(pts, c, w, joint='curve')


def dot(im, x, y, r, col):
    ImageDraw.Draw(im).ellipse((x - r, y - r, x + r, y + r), col)


def ease(t):
    t = min(1, max(0, t))
    return 1 - (1 - t)**3


def arrow(im, x, X, y, c=INK, w=8):
    ln(im, [(x, y), (X, y)], c, w)
    ln(im, [(X - 20, y - 20), (X, y), (X - 20, y + 20)], c, w)


def check(im, x, y, sz, c):
    ln(im, [(x - sz, y), (x - sz * .25, y + sz * .67), (x + sz, y - sz * .8)], c, max(4, round(sz * .34)))


def poster(im, x, y, w, h):
    """A draft release graphic. No generated product output is simulated."""
    layer = Image.new('RGB', (w, h), BLUE)
    d = ImageDraw.Draw(layer)
    for i in range(8):
        d.ellipse((w * .6 + i * 12, -75 + i * 17, w * 1.14 + i * 12, h * .6 + i * 17), outline=MINT, width=6)
    label(layer, 26, 46, 'RELEASE', 23, MINT, 900, 'l')
    label(layer, 22, h * .43, 'API v2', round(w * .158), WHITE, 900, 'l')
    box(layer, (25, h - 84, w - 24, h - 22), AMBER, 5)
    label(layer, w // 2, h - 54, '構成例', 32, INK, 900)
    im.paste(layer, (x, y))


def rightmark(im, x, y, t, col=GREEN):
    r = round(41 * ease(t))
    if r > 2:
        dot(im, x, y, r, col)
    if r > 30:
        check(im, x, y, r * .52, WHITE)


def phrase(im, rect, a, b, col=WHITE, fg=INK, sz=48):
    x, y, r, z = rect
    box(im, rect, col, 17)
    label(im, (r + x) / 2, (z + y) / 2 - 44, a, 32, fg, 600, width=r - x - 28)
    label(im, (r + x) / 2, (z + y) / 2 + 36, b, sz, fg, 880, width=r - x - 26)


def pair(im, t, a, b, c, d, sz=48):
    phrase(im, (52, 71, 488, 370), a, b, WHITE, INK, sz)
    arrow(im, 520, 631, 219)
    dot(im, 520 + 96 * t, 219, 10, AMBER)
    phrase(im, (667, 71, 1108, 370), c, d, INK, WHITE, sz)


def terminal(im, name):
    box(im, (35, 34, 1125, 408), INK)
    for i, c in enumerate([CORAL, AMBER, MINT]):
        dot(im, 83 + i * 30, 81, 8, c)
    label(im, 1075, 81, name, 28, LIGHT, 650, 'r')
    ln(im, [(63, 121), (1096, 121)], SOFT, 2)


@lru_cache(20)
def fig(p):
    with Image.open(p) as im:
        return im.convert('RGB')


@lru_cache(1)
def research_menu():
    return fig(SRC / 'menu.png').crop((15, 249, 348, 300)).resize((663, 102), Image.Resampling.LANCZOS)


def draw(s, p):
    if s not in range(24):
        raise ValueError(f'Invalid panel index {s}')
    ac = GREEN if s % 2 == 0 else RUST
    pale = '#e2f7f1' if s % 2 == 0 else '#ffebdf'
    im = Image.new('RGB', (W, H), pale)
    p = min(1., max(0., p))
    t = ease((p - .18) * 1.9)
    if s == 0:
        box(im, (58, 50, 861, 170), WHITE)
        label(im, 95, 107, '回答例    リリース対象は API v2', 43, INK, 780, 'l')
        ln(im, [(110, 170), (110, 293), (189, 293)], GREEN, 7)
        arrow(im, 164, 213, 293, GREEN)
        box(im, (243, 207, 1099, 385), INK)
        label(im, 292, 251, '出典リンク   /   参照したチャット', 32, MINT, 650, 'l')
        label(im, 290, 323, 'API v2 のリリース計画', 51, WHITE, 900, 'l')
        ln(im, [(290, 366), (290 + 488 * t, 366)], MINT, 4)
    elif s == 1:
        terminal(im, 'パスの例')
        label(im, 78, 191, '.claude/skills/release/SKILL.md', 51, CORAL, 800, 'l')
        label(im, 81, 304, '作成・更新', 45, WHITE, 850, 'l')
        arrow(im, 350, 474, 304, WHITE)
        label(im, 539, 303, '再起動なしで反映', 45, MINT, 880, 'l')
        rightmark(im, 1028, 302, t)
    elif s == 2:
        box(im, (45, 52, 1114, 197), WHITE)
        im.paste(research_menu(), (57, 77))
        label(im, 1070, 108, 'ChatGPT Classic', 28, SOFT, 740, 'r')
        label(im, 1070, 151, '12月31日 撮影', 25, SOFT, 600, 'r')
        label(im, 67, 290, '対象サイトを指定', 48, INK, 850, 'l')
        arrow(im, 513, 639, 292, ac)
        label(im, 709, 290, 'プランを編集', 48, ac, 850, 'l')
        ln(im, [(69, 346), (69 + t * 988, 346)], ac, 7)
    elif s == 3:
        for j, (a, b) in enumerate([('Teammate A', 'API の実装'), ('Teammate B', '結合テスト')]):
            y = 118 + j * 206
            ln(im, [(331, 221), (415, 221), (415, y), (479, y)], ac, 7)
            arrow(im, 429, 487, y, ac)
            box(im, (516, y - 75, 932, y + 75), WHITE)
            label(im, 724, y - 35, a, 28, ac)
            label(im, 724, y + 25, b, 46)
        dot(im, 196, 221, 145, INK)
        label(im, 196, 191, 'Team Lead', 41, WHITE)
        label(im, 196, 249, 'タスクリスト共有', 26, CORAL)
        ln(im, [(933, 118), (1023, 118), (1023, 324), (933, 324)], RUST, 6)
        for y in [118, 324]:
            ln(im, [(970, y - 16), (947, y), (970, y + 16)], RUST, 6)
        dot(im, 1023, 118 + 206 * t, 10, AMBER)
        label(im, 778, 220, 'メッセージ交換', 27, RUST)
    elif s == 4:
        for i in range(2):
            x = 55 + 708 * i
            box(im, (x, 55, x + 342, 381), WHITE)
            label(im, x + 171, 125, ['チャット A', 'チャット B'][i], 43)
            for j in range(3):
                box(im, (x + 55, 195 + j * 51, x + 275 - j * 13, 212 + j * 51), '#c8deda', 8)
        x = round(245 + 630 * t)
        box(im, (x - 122, 172, x + 122, 355), INK, 13)
        label(im, x, 225, 'PDF', 44, MINT, 900)
        label(im, x, 292, '仕様書の例', 34, WHITE)
        label(im, 580, 76, 'File Library', 35, ac)
        arrow(im, 462, 691, 132, ac)
    elif s == 5:
        terminal(im, '定期実行の例')
        label(im, 84, 181, '/loop 5m デプロイのステータスを確認', 50, MINT, 810, 'l')
        ln(im, [(217, 283), (961, 283)], SOFT, 5)
        for i in range(3):
            x = 220 + 360 * i
            dot(im, x, 283, 22 if p < .3 * i else 29, MINT if p >= .3 * i else SOFT)
            if p >= i * .3:
                check(im, x, 283, 14, INK)
            label(im, x, 355, f'+{(i + 1) * 5} 分', 35, WHITE)
    elif s == 6:
        label(im, 268, 125, '推論付き画像生成', 40, ac)
        label(im, 268, 216, 'Thinking / Pro', 54, INK, 900)
        label(im, 268, 310, '生成前に構成を検討', 41, INK)
        arrow(im, 514, 602, 219, ac)
        box(im, (678, 53, 1078, 416), INK, 3)
        poster(im, 650, round(39 - 16 * t), 400, 375)
    elif s == 7:
        terminal(im, 'セッション要約の例')
        label(im, 77, 178, '/recap', 52, CORAL, 850, 'l')
        label(im, 82, 271, '完了    API エンドポイントを追加', 42, WHITE, 720, 'l')
        label(im, 82, 349, '未完    結合テストを実行', 42, MINT, 720, 'l')
        rightmark(im, 1017, 269, t)
    elif s == 8:
        label(im, 580, 61, '数式例    成功率 ＝ 成功件数 ÷ 実行件数', 43)
        box(im, (65, 116, 1095, 397), WHITE)
        rows = [('実行件数', '成功件数', '成功率'), ('200', '196', '98.0%'), ('200', '199', '99.5%')]
        for i, values in enumerate(rows):
            y = 164 + i * 92
            if i == 2:
                box(im, (65, y - 45, 1095, y + 47), MINT if p > .44 else '#b7e2d8', 12)
            for x, v in zip([220, 587, 932], values):
                label(im, x, y, v, 36 if i == 0 else 49, INK, 810)
            if i != 2:
                ln(im, [(91, y + 46), (1068, y + 46)], '#b3c8c3', 2)
    elif s == 9:
        terminal(im, '実行間隔と完了条件の比較例')
        for j, (cmd, term, arg) in enumerate([('/loop', '実行間隔', '5分ごと'), ('/goal', '完了条件', '全テストが成功')]):
            y = 195 + j * 136
            active = int(p > .43) == j
            label(im, 87, y, cmd, 49, MINT if active else LIGHT, 840, 'l')
            label(im, 425, y, term, 40, WHITE)
            label(im, 837, y, arg, 44, AMBER if active else WHITE)
            if active:
                ln(im, [(87, y + 51), (1060, y + 51)], CORAL, 4)
    elif s == 10:
        label(im, 580, 54, '監視例    リリースノートの更新', 38, GREEN)
        for j, v in enumerate(['変更なし', '変更なし', '更新あり']):
            x = 214 + 365 * j
            active = j == 2 and p > .4
            box(im, (x - 158, 102, x + 158, 399), INK if active else WHITE)
            label(im, x, 165, f'{j + 9}時', 37, MINT if active else SOFT)
            label(im, x, 246, v if active or j < 2 else '実行待ち', 46, WHITE if active else INK)
            label(im, x, 340, '通知' if active else ('…' if j == 2 else '通知なし'), 36, MINT if active else SOFT)
    elif s == 11:
        pair(im, t, '/clear 実行前', 'セッション履歴', '/rewind', '会話を再開', 44)
    elif s == 12:
        for j, name in enumerate(['連携アプリ', 'ドキュメント', 'データファイル']):
            y = 96 + j * 126
            box(im, (53, y - 46, 432, y + 46), WHITE)
            dot(im, 107, y, 13, ac)
            label(im, 150, y, name, 35, INK, 820, 'l')
            ln(im, [(432, y), (508, 221)], ac, 6)
        arrow(im, 508, 623, 221, ac)
        for k in reversed(range(3)):
            x = 667 + k * 22
            y = 52 + k * 24
            box(im, (x, y, x + 395, y + 290), [BLUE, AMBER, INK][k], 9)
        label(im, 865, 119, 'レポート・スライド', 35, WHITE)
        for k in range(5):
            box(im, (729 + k * 56, 284 - round((48 + 16 * k) * (.4 + .6 * t)), 763 + k * 56, 285), MINT, 4)
    elif s == 13:
        for j, (a, b) in enumerate([('メインエージェント', '処理を継続'), ('サブエージェント', '非同期タスク')]):
            y = 112 + 212 * j
            label(im, 234, y, a, 37, INK)
            x = 455
            limit = 1110 if j == 0 else 882
            box(im, (x, y - 65, limit, y + 65), WHITE)
            amount = min(1., max(.08, p * (1.15 if j == 0 else 1.85)))
            box(im, (x, y - 65, x + (limit - x) * amount, y + 65), [CORAL, AMBER][j], 15)
            label(im, (x + limit) // 2, y, b, 40, INK, 820)
        ln(im, [(885, 324), (1006, 324), (1006, 195)], RUST, 6)
        ln(im, [(985, 216), (1006, 195), (1027, 216)], RUST, 6)
        label(im, 1006, 373, '完了通知', 33, RUST)
        if p >= .54:
            dot(im, 1006, 324 - 129 * ease((p - .54) * 3.6), 11, RUST)
    elif s == 14:
        for i, (who, task) in enumerate([('ユーザー', 'サイト認証'), ('Work', '操作を再開'), ('ユーザー', '重要操作を承認')]):
            x = 207 + i * 374
            dot(im, x, 185, 139, INK if i != 1 else GREEN)
            label(im, x, 185, who, 48, WHITE)
            label(im, x, 368, task, 41, INK)
            if i < 2:
                arrow(im, x + 150, x + 221, 185, GREEN, 7)
        ln(im, [(814, 409), (814 + 282 * t, 409)], RUST, 6)
    elif s == 15:
        terminal(im, '/usage    ループ別の集計例')
        label(im, 82, 181, '/loop 5m デプロイのステータスを確認', 40, WHITE, 760, 'l')
        for i, (name, num) in enumerate([('実行回数', '3 回'), ('総トークン数', '3,600'), ('トークン数 / 回', '1,200')]):
            x = 220 + 360 * i
            label(im, x, 272, name, 33, LIGHT)
            label(im, x, 343, num, 43, MINT if p >= i * .25 else WHITE, 840)
            ln(im, [(x - 110, 387), (x - 110 + 220 * ease((p - .2 * i) * 3), 387)], CORAL, 5)
    elif s == 16:
        for j in range(3):
            x = 310 + j * 270
            dot(im, x, 173 if j != 1 else 147, 105 if j != 1 else 129, INK)
        box(im, (222, 149, 937, 293), INK, 71)
        label(im, 580, 107, 'dot', 47, MINT, 900)
        label(im, 580, 182, '専用クラウドコンピューター', 42, WHITE)
        label(im, 580, 247, 'ユーザーの許可範囲で実行', 30, MINT, 660)
        ln(im, [(144, 352), (1012, 352)], GREEN, 6)
        for j in range(5):
            dot(im, 144 + j * 217, 352, 14, ac)
        dot(im, 144 + t * 868, 352, 21, AMBER)
        label(im, 146, 402, 'チャット離脱', 28)
        label(im, 580, 402, 'タスク継続', 28)
        label(im, 1012, 402, 'チャット再開', 28)
    elif s == 17:
        terminal(im, '/diff    差分表示の例')
        ln(im, [(513, 123), (513, 387)], SOFT, 3)
        label(im, 270, 188, '会話', 34, LIGHT)
        label(im, 270, 285, '再試行を3回に', 46, WHITE)
        label(im, 813, 188, '未コミットの差分', 34, LIGHT)
        label(im, 810, 264, '-  retries = 1', 44, CORAL)
        if p > .22:
            label(im, 810, 344, '+  retries = 3', 44, MINT)
    elif s == 18:
        # Constant denominator of 10,000 requests, varied error count.
        errors = 10 + 20 * int(p > .42) + 20 * int(p > .72)
        label(im, 580, 48, 'UI の例    リクエスト総数 10,000 件', 34, GREEN)
        label(im, 291, 117, 'エラー件数', 36, SOFT)
        label(im, 287, 216, f'{errors} 件', 83, INK, 900)
        label(im, 860, 117, 'エラー率', 36, SOFT)
        label(im, 859, 216, f'{errors / 100:.1f}%', 83, GREEN, 900)
        x = 136 + errors * 17.8
        ln(im, [(136, 325), (1026, 325)], '#9bbcb5', 10)
        ln(im, [(136, 325), (x, 325)], ac, 12)
        for j in range(6):
            xx = 136 + j * 178
            dot(im, xx, 325, 12, INK)
            label(im, xx, 387, str(j * 10), 29, SOFT)
        dot(im, x, 325, 28, INK)
        dot(im, x, 325, 14, MINT)
    elif s == 19:
        label(im, 580, 82, 'You should know', 62, RUST, 880)
        box(im, (69, 162, 1095, 372), INK)
        dot(im, 188, 266, 57, AMBER)
        label(im, 188, 265, '!', 68, INK, 900)
        label(im, 300, 227, '別のエージェントによる指摘例', 30, CORAL, 700, 'l')
        label(im, 299, 305, 'タイムアウト時のテストが不足', 47, WHITE, 820, 'l')
        ln(im, [(300, 348), (300 + 645 * t, 348)], MINT, 4)
    elif s == 20:
        box(im, (103, 38, 1058, 401), WHITE, 13)
        label(im, 165, 114, '共同編集の例', 46, INK, 900, 'l')
        for j, (a, b) in enumerate([('Pages', '編集者 A'), ('スライド', '編集者 B')]):
            y = 222 + j * 98
            col = GREEN if j == 0 else BLUE
            label(im, 164, y, a, 40, INK, 710, 'l')
            x = round(592 + 86 * ease(p * 2 - j * .45))
            ImageDraw.Draw(im).polygon([(x, y - 17), (x + 11, y + 18), (x + 33, y + 5)], col)
            box(im, (x + 36, y - 30, x + 249, y + 32), col, 11)
            label(im, x + 142, y, b, 29, WHITE)
    elif s == 21:
        terminal(im, 'ローカルレビュー')
        label(im, 81, 182, '/code-review', 48, CORAL, 800, 'l')
        arrow(im, 467, 616, 182, WHITE, 6)
        label(im, 697, 182, 'REVIEW.md', 48, MINT, 800, 'l')
        label(im, 81, 270, 'レビュー規約の例', 32, LIGHT, 650, 'l')
        label(im, 81, 343, 'タイムアウト時のテストを必須にする', 43, WHITE, 740, 'l')
        rightmark(im, 1028, 338, t)
    elif s == 22:
        pair(im, t, 'Chat と Work', '同一チャット', '推論レベル Medium 以上', 'クラウド編集', 49)
    elif s == 23:
        terminal(im, 'Remote Control    コマンド出力例')
        for j, a in enumerate(['$ pytest -v', 'test_api.py::test_create', 'test_api.py::test_timeout']):
            y = 174 + j * 86
            if p >= j * .24:
                label(im, 79, y, f'0{j + 1}', 32, LIGHT, 700, 'l')
                label(im, 179, y, a, 40, WHITE, 740, 'l')
                if j > 0:
                    label(im, 1063, y, 'PASSED', 36, MINT, 790, 'r')
    return im
