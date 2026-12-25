# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""「増えすぎたStrandsを全部整理してみた」の図。

  slides figs examples/gallery/strands-ecosystem/slides.md

- 色は Petrol で一度だけ書く。slides figs がほかの3テーマの色を足す
- 地は塗らない。枠は細い線で描き、塗るのは読んでほしい値の1か所だけ
- 幅1152・高さ420。文字は見出し28〜32px、値と説明は25px前後、いちばん小さくても22px
- 名前の箱を並べない。渡す値・返る値・設定名をそのまま書く。Strands・Claude・GitHub は公式ロゴ
"""
import json
import re
from html import escape
from pathlib import Path

from jfig import SHAPES

FIGS = Path(__file__).resolve().parents[1]
LOGOS = json.loads((Path(__file__).parent / 'logos.json').read_text(encoding='utf-8'))   # 公式ロゴの形
FONT = 'Noto Sans JP, Hiragino Sans, sans-serif'
MONO = 'SF Mono, Menlo, Noto Sans JP, monospace'

# line=枠と矢印 ink=文字 sub=補足 key=読んでほしい値の面 keyline=その枠 mono=値の文字
P = dict(bg='#ffffff', line='#69727a', ink='#232f3e', sub='#545b64', key='#edf4f6', keyline='#4a8399', mono='#232f3e',
         say='#edf4f6', warn='#c2703d', bar='#a9b0b6', track='#d8dce0')
KEYINK, KEYMONO = P['ink'], P['mono']          # 塗った面の上の文字
AGENT = '#2e8b6f'

# 線画アイコン（78×78）。汎用の形は jfig の部品、下は Strands の製品と作業用に描き足した形（公式ロゴではない）
GLYPHS = dict(SHAPES)
GLYPHS.update({
    'cli': '<rect x="5" y="10" width="68" height="58" rx="6"/><path d="M19 28L31 39L19 50M38 52H57"/>',
    'shell': '<path d="M39 4L69 15V38Q69 60 39 75Q9 60 9 38V15Z"/><path d="M24 28L34 38L24 48M39 50H53"/>',
    'box': '<path d="M39 5L70 21V57L39 74L8 57V21Z M8 21L39 38L70 21M39 38V74"/><path d="M23 13L54 29"/>',
    'stash': '<path d="M6 66V14H30L38 24H72V66Z"/><path d="M20 38H58M20 51H46"/>',
    'decider': '<circle cx="14" cy="39" r="8"/><path d="M22 39H34M34 39C46 39 44 15 56 15M34 39C46 39 44 63 56 63"/><circle cx="64" cy="15" r="8" fill="#7cc9ac"/><circle cx="64" cy="63" r="8"/>',
    'evals': '<rect x="10" y="10" width="58" height="63" rx="5"/><path d="M28 4H50V16H28ZM21 32L27 38L37 27M46 33H58M21 54L27 60L37 49M46 55H58"/>',
    'flask': '<path d="M27 6H51M32 6V29L12 65Q9 73 18 73H60Q69 73 66 65L46 29V6M22 50H56"/>',
    'code': '<path d="M25 20L6 39L25 58M53 20L72 39L53 58M46 12L32 66"/>',
    'push': '<path d="M39 54V8M22 24L39 7L56 24M8 48V70H70V48"/>',
    'chip': '<rect x="17" y="17" width="44" height="44" rx="6"/><rect x="29" y="29" width="20" height="20" rx="3"/><path d="M28 17V5M39 17V5M50 17V5M28 73V61M39 73V61M50 73V61M17 28H5M17 39H5M17 50H5M73 28H61M73 39H61M73 50H61"/>',
    'pc': '<rect x="13" y="12" width="52" height="38" rx="4"/><path d="M3 62H75L68 50H10Z"/>',
    'factory': '<path d="M6 72V34L27 46V34L48 46V8H62L66 72Z"/><path d="M18 59H26M36 59H44"/>',
})


class Fig:
    def __init__(self, w=1152, h=420):
        self.w, self.h, self.p = w, h, []
        self.x0 = 0 if w < 1000 else -16   # 左端の名前が切れないよう、少し外から描く

    def text(self, x, y, s, size=25, fill=None, bold=False, anchor='start', mono=False):
        self.p.append(f'<text x="{x}" y="{y}" fill="{fill or P["ink"]}" font-family="{MONO if mono else FONT}" font-size="{size}" '
                      f'font-weight="{700 if bold else 400}" text-anchor="{anchor}" xml:space="preserve">{escape(s)}</text>')

    def box(self, x, y, w, h, key=False, dash=False):
        style = (f'fill="{P["key"]}" stroke="{P["keyline"]}" stroke-width="2"' if key else
                 f'fill="none" stroke="{P["line"]}" stroke-width="1.8"' + (' stroke-dasharray="7 7"' if dash else ''))
        self.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" {style}/>')

    def line(self, x1, y1, x2, y2, dash=False, color=None):
        self.p.append(f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{color or P["line"]}" stroke-width="2"'
                      + (' stroke-dasharray="6 7"' if dash else '') + '/>')

    def arrow(self, x1, y1, x2, y2, dash=False):
        dx, dy = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
        self.line(x1, y1, x2 - dx * 10, y2 - dy * 10, dash)
        self.p.append(f'<polygon points="{x2},{y2} {x2 - dx * 15 + dy * 7},{y2 - dy * 15 + dx * 7} '
                      f'{x2 - dx * 15 - dy * 7},{y2 - dy * 15 - dx * 7}" fill="{P["line"]}"/>')

    def say(self, x, y, w, h, lines, tail, size=25):
        """吹き出し。tail は尻尾の先の座標（主体に向ける）。"""
        tx, ty = tail
        cx = min(max(tx, x + 30), x + w - 30)
        cy = min(max(ty, y + 26), y + h - 26)
        tri = (f'{cx - 13},{y + h - 1} {cx + 13},{y + h - 1}' if ty > y + h else f'{cx - 13},{y + 1} {cx + 13},{y + 1}' if ty < y
               else f'{x + 1},{cy - 12} {x + 1},{cy + 12}' if tx < x else f'{x + w - 1},{cy - 12} {x + w - 1},{cy + 12}')
        self.p.append(f'<polygon points="{tri} {tx},{ty}" fill="{P["say"]}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{P["say"]}"/>')
        for i, s in enumerate(lines):
            self.text(x + w / 2, y + h / 2 + size * .36 + (i - (len(lines) - 1) / 2) * size * 1.42, s, size, anchor='middle')

    def logo(self, name, x, y, size=60):
        """公式ロゴ。Claude は元の色で固定し、GitHub の単色のロゴだけ文字と同じ色にする。"""
        fixed = '' if name == 'github' else ' data-fixed-color=""'
        self.p.append(f'<g{fixed} transform="translate({x} {y}) scale({size / 24})">{LOGOS[name].replace("currentColor", P["ink"])}</g>')

    def strands(self, x, y, h=60):
        self.p.append(f'<svg x="{x}" y="{y}" width="{h * 290 / 463:.0f}" height="{h}" viewBox="0 0 290 463">{LOGOS["strands"]}</svg>')

    def robot(self, x, y, size=70):
        self.p.append(f'<g transform="translate({x} {y}) scale({size / 80})" fill="none" stroke="{AGENT}" stroke-width="3.4">'
                      '<path d="M40 16 V5"/><circle cx="40" cy="4" r="3"/><rect x="12" y="16" width="56" height="42" rx="12"/>'
                      f'<circle cx="29" cy="36" r="4" fill="{AGENT}"/><circle cx="51" cy="36" r="4" fill="{AGENT}"/>'
                      '<path d="M31 48 H49"/>'
                      '<path d="M22 58 V76 H58 V58"/></g>')

    def g(self, kind, x, y, size=44, color=None):
        """線画アイコン。harness は Agent のロボット、sdk は Strands のロゴ。"""
        if kind == 'harness':
            return self.robot(x, y, size)
        if kind == 'sdk':
            return self.strands(x + size * .19, y, size)
        self.p.append(f'<g transform="translate({x} {y}) scale({size / 78})" fill="none" stroke="{color or P["ink"]}" '
                      f'stroke-width="{(4.6 * 78 / size) if size > 100 else max(3, 2.2 * 78 / size):.1f}" stroke-linecap="round" stroke-linejoin="round">{GLYPHS[kind].replace("#7cc9ac", AGENT)}</g>')

    def cross(self, x, y, r=14):
        self.p.append(f'<path d="M{x - r} {y - r} L{x + r} {y + r} M{x + r} {y - r} L{x - r} {y + r}" stroke="{P["warn"]}" stroke-width="5"/>')

    def check(self, x, y):
        self.p.append(f'<path d="M{x} {y} l8 9 l15 -19" fill="none" stroke="{AGENT}" stroke-width="4.5"/>')

    def code(self, x, y, rows, size=24, lh=36):
        for i, r in enumerate(rows):
            hot = isinstance(r, tuple)
            self.text(x, y + i * lh, r[0] if hot else r, size, P['ink'], hot, mono=True)

    def person(self, x, y, size=70, color=None):
        self.p.append(f'<g transform="translate({x} {y}) scale({size / 80})" fill="none" stroke="{color or P["ink"]}" stroke-width="3">'
                      '<circle cx="40" cy="19" r="16"/><path d="M9 78 Q8 43 40 41 Q72 43 71 78Z"/></g>')

    def save(self, name):
        (FIGS / f'{name}.svg').write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="{self.x0} 0 {self.w - self.x0} {self.h}" role="img">'
            + ''.join(self.p) + '</svg>\n')


def thennow():
    """昔（SDK 1つ）と今（名前がたくさん）を左右に置く。"""
    f = Fig()
    f.text(0, 34, '2025年5月', 28, bold=True)
    f.text(440, 34, '2026年12月', 28, bold=True)
    f.box(0, 52, 330, 364)
    f.strands(125, 88, 128)
    f.text(165, 274, 'Strands Agents SDK', 27, bold=True, anchor='middle')
    f.text(165, 324, '数行でAgentが動く', 25, anchor='middle')
    f.arrow(346, 234, 424, 234)
    f.box(440, 52, 712, 364, key=True)
    names = (('sdk', 'Harness SDK'), ('harness', 'Harness'), ('cli', 'CLI'), ('shell', 'Shell'), ('box', 'Box'), ('stash', 'Stash'),
             ('evals', 'Evals'), ('decider', 'Decider'), ('log', 'Agent SOP'), ('factory', 'Factory'), ('flask', 'Labs'), ('code', 'Rust版'))
    for i, (k, n) in enumerate(names):
        cx, y = 530 + i % 4 * 178, 74 + i // 4 * 114
        f.g(k, cx - 28, y, 56)
        f.text(cx, y + 88, n, 24, bold=True, anchor='middle')
    f.save('thennow')


def team():
    """分担の4つの形。つながり方を小さな図で描き、次を決めるのが誰かを下に書く。"""
    f = Fig()
    rows = (('Agentを道具に', '親のAgent', '調査を子Agentに頼む'), ('Swarm', '今動いているAgent', '調査から修正へ渡す'),
            ('Graph', '先に決めた順番', '修正の後は必ず確認'), ('Workflow', '自分のコード', '手順を全部決めておく'))
    for i, (n, who, ex) in enumerate(rows):
        x = i * 294
        f.box(x, 0, 270, 416, key=i == 0)
        f.text(x + 20, 42, n, 28, bold=True)
        if i == 0:
            f.robot(x + 107, 66, 58)
            f.robot(x + 36, 176, 58)
            f.robot(x + 178, 176, 58)
            f.p.append(f'<path d="M{x + 135} 128 V150 M{x + 65} 170 V150 H{x + 207} V170" fill="none" stroke="{P["line"]}" stroke-width="2"/>')
        elif i == 1:
            for j in range(3):
                f.robot(x + 14 + j * 92, 122, 56)
                if j < 2:
                    f.arrow(x + 74 + j * 92, 150, x + 104 + j * 92, 150)
        elif i == 2:
            for dx, dy in ((12, 122), (107, 72), (107, 172), (202, 122)):
                f.robot(x + dx, dy, 54)
            for a, b, c, d in ((68, 140, 104, 104), (68, 158, 104, 194), (164, 104, 200, 140), (164, 194, 200, 158)):
                f.line(x + a, b, x + c, d)
        else:
            f.g('code', x + 111, 70, 48)
            for j in range(3):
                f.box(x + 18 + j * 87, 150, 60, 54)
                f.text(x + 48 + j * 87, 187, str(j + 1), 27, bold=True, anchor='middle')
                if j < 2:
                    f.arrow(x + 78 + j * 87, 177, x + 103 + j * 87, 177)
        f.line(x + 20, 256, x + 250, 256)
        f.text(x + 20, 292, '次を決めるのは', 23, P['sub'])
        f.text(x + 20, 328, who, 26, bold=True)
        f.text(x + 20, 384, ex, 23)
    f.save('team')


def remain():
    """箱の中に残る心配と、箱の外で自分がやること。"""
    f = Fig()
    f.box(0, 0, 610, 416)
    f.g('box', 20, 12, 44)
    f.text(78, 44, 'Boxの中に残る心配', 28, bold=True)
    f.text(700, 44, 'やっておくこと', 28, bold=True)
    rows = (('code', '後で動くコード', '書かれたスクリプトを後で実行', '差分を見てから実行する'),
            ('document', 'ファイルのルール', '専用道具の読み書きは対象外', '渡すフォルダーを狭める'),
            ('user', '複数の利用者', '他社の仕事と同じ環境で動く', 'microVMを重ねて分ける'))
    for i, (k, n, ex, do) in enumerate(rows):
        y = 74 + i * 114
        f.g(k, 28, y + 22, 50)
        f.text(104, y + 42, n, 28, bold=True)
        f.text(104, y + 80, ex, 24)
        f.arrow(610, y + 50, 690, y + 50)
        f.box(700, y, 452, 98, key=True)
        f.text(726, y + 59, do, 27, bold=True)
    f.save('remain')


def fit():
    """Stashを足すと楽になる仕事と、なくても困らない仕事。"""
    f = Fig()
    cols = ((0, True, '足すと楽になる', (('search', '数百件の一覧から数件を探す'), ('clock', '何日も続く調査の続きをする'), ('database', 'AgentCore Memoryともつなぐ'))),
            (588, False, 'なくても困らない', (('chip', '1回聞いて終わる質問'), ('document', '全文を読むしかない長い文章'), ('tool', '小さな結果しか返らない道具'))))
    for x, hot, title, rows in cols:
        f.box(x, 0, 564, 416, key=hot)
        f.text(x + 28, 56, title, 32, bold=True)
        if hot:
            f.check(x + 284, 44)
        for i, (k, t) in enumerate(rows):
            y = 92 + i * 106
            f.line(x + 28, y, x + 536, y)
            f.g(k, x + 32, y + 27, 52)
            f.text(x + 108, y + 63, t, 27, bold=hot)
    f.save('fit')


def rest():
    """残りの名前を2種類に分ける。"""
    f = Fig()
    cols = ((0, 'log', '作る人を助ける', (('search', 'MCPサーバー', '公式ドキュメントをAIに検索させる'), ('log', 'Agent SOP', '作業の手順書をMarkdownで渡す'),
                                 ('code', '拡張テンプレート', '自作の道具を配れる形にする'), ('factory', 'Factory', 'Issueの調査から修正のPRまで任せる'))),
            (588, 'flask', 'Labsで実験している', (('harness', 'Robots', '言葉でロボットを動かす'), ('code', 'AI Functions', '関数の中身をAgentに任せる'),
                                       ('settings', 'Harness Optimizer', '設定の改善を学習のように繰り返す'), ('decider', 'Decider', '公式サイトでは製品の1つに昇格'))))
    for x, _, title, rows in cols:
        f.text(x, 32, title, 28, bold=True)
        f.box(x, 48, 564, 368, key=x == 0)
        for i, (k, n, d) in enumerate(rows):
            y = 58 + i * 89
            f.g(k, x + 24, y + 18, 50)
            f.text(x + 98, y + 38, n, 27, bold=True)
            f.text(x + 98, y + 72, d, 24)
            if i < 3:
                f.line(x + 98, y + 89, x + 540, y + 89)
    f.save('rest')


def growth():
    f = Fig()
    f.text(0, 34, '最初の1年4か月', 28, bold=True)
    f.text(616, 34, '直近の4か月', 28, bold=True)
    f.box(600, 48, 552, 368, key=True)
    left = (('2025.05', 'Strands Agents SDK', 'sdk'), ('2025.11', 'Agent SOP', 'log'), ('2026.02', 'Labs', 'flask'),
            ('2026.04', 'TypeScript版 1.0', 'code'), ('2026.06', 'Shell・Evals 1.0', 'shell'))
    right = (('09.21', 'Harness・CLI', 'harness'), ('10.01', 'Decider', 'decider'), ('10.07', 'Box', 'box'), ('11.30', 'Rust版・Factory', 'factory'), ('12.01', 'Stash', 'stash'))
    for ox, rows, dx in ((10, left, 130), (632, right, 100)):
        f.line(ox + 8, 92, ox + 8, 92 + 4 * 70)
        for i, (d, n, ic) in enumerate(rows):
            y = 92 + i * 70
            f.p.append(f'<circle cx="{ox + 8}" cy="{y}" r="8" fill="{P["ink"]}"/>')
            f.text(ox + 34, y + 9, d, 25, mono=True)
            f.g(ic, ox + 34 + dx, y - 24, 46)
            f.text(ox + 98 + dx, y + 10, n, 28, bold=True)
    f.save('growth')


def overview(name, hot=()):
    """全体図。章ごとに塗る場所だけを変える。"""
    f = Fig()
    f.person(4, 104, 76)
    f.arrow(92, 152, 122, 152)
    f.box(134, 64, 152, 176, key='cli' in hot)
    f.g('cli', 182, 78, 56)
    f.text(210, 176, 'CLI', 29, bold=True, anchor='middle')
    f.text(210, 214, '端末で頼む', 23, anchor='middle')
    f.box(312, 0, 552, 318, key='box' in hot)
    f.arrow(286, 152, 354, 152)
    f.g('box', 328, 8, 40)
    f.text(380, 38, 'Box', 29, bold=True)
    f.text(444, 37, '外に出る操作を判定する', 24)
    f.p.append(f'<rect x="356" y="56" width="308" height="244" rx="4" fill="{P["bg"]}"/>')
    f.box(356, 56, 308, 244, key='harness' in hot)
    f.g('harness', 598, 66, 54)
    f.text(374, 94, 'Harness', 29, bold=True)
    f.text(374, 128, 'すぐ使える完成品', 24)
    f.p.append(f'<rect x="374" y="150" width="272" height="132" rx="4" fill="{P["bg"]}"/>')
    f.box(374, 150, 272, 132, key='sdk' in hot)
    f.text(392, 192, 'Harness SDK', 28, bold=True)
    f.strands(598, 162, 50)
    f.text(392, 230, 'ループを組む部品', 24)
    f.text(392, 264, '道具・モデル・記憶', 23)
    f.arrow(664, 216, 696, 216)
    f.p.append(f'<rect x="706" y="150" width="140" height="132" rx="4" fill="{P["bg"]}"/>')
    f.box(706, 150, 140, 132, key='shell' in hot)
    f.g('shell', 752, 160, 48)
    f.text(776, 238, 'Shell', 28, bold=True, anchor='middle')
    f.text(776, 270, '安全に実行', 23, anchor='middle')
    for y, k, n, d in ((0, 'stash', 'Stash', '結果や記憶をファイルに'), (170, 'decider', 'Decider', '選択肢から1つ選ぶ')):
        f.box(908, y, 244, 148, key=k in hot)
        f.g(k, 1080, y + 14, 54)
        f.text(926, y + 52, n, 29, bold=True)
        if len(d) > 9:
            f.text(926, y + 92, '結果や記憶を', 24)
            f.text(926, y + 124, 'ファイルに置く', 24)
        else:
            f.text(926, y + 100, d, 24)
        f.line(864, y + 74, 908, y + 74)
    f.box(312, 344, 840, 72, key='evals' in hot)
    f.g('evals', 328, 357, 46)
    f.text(390, 390, 'Evals', 29, bold=True)
    f.text(488, 389, '出来を採点して、設定を良くしていく', 25)
    f.save(name)


def scenario():
    f = Fig()
    f.person(4, 6, 84)
    f.say(124, 10, 660, 74, ['支払いのバグのIssueを探して、直しておいて'], (96, 50), 28)
    cols = (('Issueを探す', '2,000件 → 5件', ['全部読ませると', '高くつかない？']), ('コードを直す', 'src/payment.ts', ['長い作業だと', '会話があふれない？']),
            ('テストする', 'npm test', ['ほかのファイルも', '消せちゃうのでは']), ('反映する', 'git push', ['テスト失敗のまま', 'pushや鍵は大丈夫？']))
    for i, (t, v, w) in enumerate(cols):
        x = i * 296
        f.box(x, 124, 264, 126, key=True)
        f.g(('search', 'code', 'flask', 'push')[i], x + 202, 136, 46)
        f.text(x + 18, 168, t, 28, bold=True)
        f.text(x + 18, 220, v, 25, mono=i > 0)
        if i < 3:
            f.arrow(x + 264, 187, x + 294, 187)
        f.say(x, 292, 264, 104, w, (x + 132, 260))
    f.save('scenario')


def loop():
    f = Fig()
    cols = ((120, 'モデル', 'chip', 42), (576, 'Harness SDK', 'sdk', 88), (1032, '道具', 'tool', 28))
    for x, n, ic, hw in cols:
        f.g(ic, x - hw - 54, 0, 42)
        f.text(x, 34, n, 28, bold=True, anchor='middle')
        f.line(x, 46, x, 336 if x < 200 else 412, True)
    f.arrow(566, 86, 130, 86)
    f.text(348, 74, '「支払いのバグを直して」', 25, anchor='middle')
    rows = ((146, 'shell("npm test")', 'npm test', '1件失敗'), (258, 'edit("src/payment.ts")', '書き換え', '保存できた'))
    for y, call, act, res in rows:
        f.arrow(130, y, 566, y)
        f.text(348, y - 12, call, 24, bold=True, anchor='middle', mono=True)
        f.arrow(586, y, 1022, y)
        f.text(804, y - 12, act, 25, anchor='middle', mono=act[0] == 'n')
        f.arrow(1022, y + 52, 586, y + 52)
        f.text(804, y + 40, res, 25, anchor='middle')
        f.arrow(566, y + 52, 130, y + 52)
        f.text(348, y + 40, '結果を返してもう一度聞く', 25, anchor='middle')
    f.box(12, 346, 430, 66, key=True)
    f.text(227, 388, '道具を呼ばなくなったら終わり', 27, bold=True, anchor='middle')
    f.save('loop')


def layers():
    f = Fig()
    f.box(0, 40, 320, 230)
    f.g('cli', 244, 54, 58)
    f.text(20, 84, 'CLI', 30, bold=True)
    f.text(20, 122, '端末で会話する', 25)
    f.code(20, 180, ['$ strands', '> Issueを探して'], 25)
    f.arrow(320, 155, 402, 155)
    f.text(361, 138, '呼ぶ', 24, anchor='middle')
    f.box(414, 40, 334, 230, key=True)
    f.g('harness', 672, 54, 60)
    f.text(434, 84, 'Harness', 30, bold=True)
    f.text(434, 122, '組み立てて返す関数', 25)
    f.text(434, 180, 'create_harness()', 26, bold=True, mono=True)
    f.text(434, 226, 'デフォルトを全部入れる', 25)
    f.arrow(748, 155, 830, 155)
    f.text(789, 138, '返す', 24, anchor='middle')
    f.box(842, 40, 310, 230)
    f.g('sdk', 1092, 48, 50)
    f.text(862, 84, 'Harness SDK', 30, bold=True)
    f.text(862, 122, '動いているのはこれ', 25)
    f.text(862, 180, 'Agent', 27, bold=True, mono=True)
    f.text(862, 226, '自作したときと同じ型', 25)
    f.arrow(160, 270, 160, 324)
    f.text(182, 306, '/export', 25, bold=True, mono=True)
    f.box(0, 334, 748, 76)
    f.g('code', 20, 350, 44)
    f.text(84, 382, '会話で決めた設定をPythonかTypeScriptのコードにする', 25)
    f.save('layers')


def cli():
    f = Fig()
    f.box(0, 0, 744, 416)
    f.code(24, 44, [('$ strands',), '> 支払いのバグを直しておいて'], 26, 42)
    f.g('document', 24, 130, 34)
    f.g('code', 24, 180, 34)
    f.g('harness', 672, 16, 54)
    f.text(76, 158, 'read   src/payment.ts', 26, mono=True)
    f.check(452, 150)
    f.text(76, 206, 'edit   src/payment.ts', 26, mono=True)
    f.box(24, 236, 696, 156, key=True)
    f.g('lock', 662, 250, 40)
    f.text(46, 280, 'この操作を許可しますか', 26, bold=True)
    f.code(46, 326, ['Allow once     Always allow', 'Deny once      Always deny'], 26, 42)
    f.say(792, 60, 360, 104, ['プロジェクトの中を読むのは', '聞かずに進める'], (752, 150))
    f.say(792, 262, 360, 104, ['書き換えとコマンドは', '実行の前に聞く'], (752, 314))
    f.save('cli')


def cost():
    f = Fig()
    rows = (('Claude系', (('Strands Harness', 0.74), ('Claude Code', 1.57))), ('GPT系', (('Strands Harness', 0.20), ('oh-my-pi', 0.49))),
            ('オープン系', (('Strands Harness', 1.23), ('OpenCode', 1.96))))
    for i, (g, bars) in enumerate(rows):
        y = 6 + i * 124
        f.text(0, y + 58, g, 28, bold=True)
        for j, (n, v) in enumerate(bars):
            yy = y + j * 50
            if j == 0:
                f.g('sdk', 168, yy + 3, 38)
            elif i == 0:
                f.logo('claude', 170, yy + 5, 34)
            else:
                f.g('cli', 169, yy + 5, 34)
            f.text(216, yy + 30, n, 24, bold=j == 0)
            f.p.append(f'<rect x="430" y="{yy + 4}" width="{v * 300:.0f}" height="36" rx="3" fill="{AGENT if j == 0 else P.get("bar", "#6a6a70")}"/>')
            f.text(430 + v * 300 + 14, yy + 32, f'${v:.2f}', 26, bold=j == 0)
    f.text(0, 406, '1回あたりの推定費用。比較対象は各グループで一番高かったもの', 24)
    f.save('cost')


def offload():
    f = Fig()
    f.text(0, 32, 'npm testの結果', 28, bold=True)
    f.box(0, 50, 280, 256)
    f.text(20, 94, '約12,500トークン', 26, bold=True)
    f.g('flask', 218, 252, 44)
    for i in range(5):
        f.line(20, 126 + i * 32, 250 - (i % 3) * 40, 126 + i * 32)
    f.arrow(280, 126, 372, 126)
    f.arrow(280, 256, 372, 256)
    f.text(384, 32, 'モデルに毎回送る', 28, bold=True)
    f.box(384, 50, 460, 122, key=True)
    f.g('chip', 780, 60, 48)
    f.text(404, 96, '先頭と末尾だけ', 28, bold=True)
    f.text(404, 140, 'FAILED  2 failed, 217 passed', 24, mono=True)
    f.box(384, 196, 460, 110)
    f.g('vault', 780, 210, 48)
    f.text(404, 240, '保管場所', 28, bold=True)
    f.text(404, 282, '全文をそのまま残す', 26)
    f.line(844, 256, 1010, 256)
    f.line(1010, 256, 1010, 186)
    f.arrow(1010, 206, 1010, 180)
    f.box(880, 50, 272, 122)
    f.text(900, 96, '必要なところだけ', 26, bold=True)
    f.text(900, 138, 'retrieve_context', 25, mono=True)
    f.text(864, 296, '後から取り出せる', 25)
    f.box(0, 336, 560, 76)
    f.text(20, 383, '1,500トークンを超えた結果は退避する', 26)
    f.box(592, 336, 560, 76)
    f.text(612, 383, 'コンテキストが85%埋まったら要約', 26)
    f.save('offload')


def approval():
    f = Fig()
    f.box(0, 40, 722, 320, dash=True)
    f.g('pc', 644, 54, 60)
    f.text(22, 82, 'いつものPC', 28, bold=True)
    f.text(22, 118, '自分の権限で全部動いている', 25)
    f.box(30, 156, 190, 170)
    f.robot(86, 170, 78)
    f.text(125, 298, 'Agent', 26, bold=True, anchor='middle')
    f.arrow(220, 240, 300, 240)
    f.box(312, 156, 168, 170, key=True)
    f.text(396, 214, 'npm test', 26, bold=True, anchor='middle', mono=True)
    f.text(396, 256, '一度だけ', 25, anchor='middle')
    f.text(396, 290, '許可した', 25, anchor='middle')
    for y, n in ((180, '~/.aws'), (240, '~/.ssh'), (300, '社内のAPI')):
        f.arrow(480, y, 536, y)
        f.g('key' if y < 300 else 'service', 546, y - 18, 36)
        f.text(594, y + 9, n, 25, mono=y < 300)
    f.say(752, 60, 400, 104, ['テストの中で', '何が動くかまでは見ていない'], (728, 140))
    f.say(752, 222, 400, 104, ['許可を聞くことと', '閉じ込めることは別の話'], (728, 290))
    f.save('approval')


def shell():
    f = Fig()
    f.g('shell', 0, 0, 42)
    f.text(54, 32, '渡すものを先に書く', 28, bold=True)
    f.box(0, 50, 452, 362)
    f.code(20, 94, [('Shell(',), '  binds=[Bind(', '    "./my-app",', '    "/workspace",', '    mode="copy")],', '  credentials=[Cred(', '    "https://api.example.com/",', '    env_var="API_TOKEN")])'], 22, 42)
    f.arrow(452, 230, 500, 230)
    f.g('harness', 510, 0, 44)
    f.text(566, 32, 'Agentが試すとこうなる', 28, bold=True)
    rows = (('cat /workspace/src/payment.ts', '読める。中身はコピー', 1), ('cat ~/.aws/config', 'そんなファイルはない', 0),
            ('curl https://api.example.com/', '鍵は送る瞬間に付く', 1), ('curl http://169.254.169.254/', '内部やメタデータ宛ては止まる', 0))
    for i, (c, r, ok) in enumerate(rows):
        y = 50 + i * 92
        f.box(512, y, 640, 84, key=bool(ok))
        f.text(530, y + 34, '$ ' + c, 24, bold=True, mono=True)
        f.check(536, y + 62) if ok else f.cross(546, y + 61, 9)
        f.text(576, y + 70, r, 25)
    f.save('shell')


def boxmap():
    f = Fig()
    f.box(0, 56, 270, 304)
    f.text(20, 34, 'OSのサンドボックス', 26, bold=True)
    f.logo('claude', 94, 92, 82)
    f.text(135, 222, 'Claude Code', 27, bold=True, anchor='middle')
    f.text(135, 274, '自分では外に', 25, anchor='middle')
    f.text(135, 308, '出られない', 25, anchor='middle')
    f.box(416, 0, 330, 416, key=True)
    f.g('box', 672, 14, 56)
    f.text(438, 44, 'Box', 30, bold=True)
    f.text(438, 82, 'policy.dwと照合する', 24)
    rows = (('コマンド', 'npm test', 1), ('コマンド', 'git push', 0), ('通信', 'github.com', 1), ('MCP', 'aws', 1))
    for i, (k, v, ok) in enumerate(rows):
        y = 116 + i * 74
        f.g(('flask', 'push', 'browser', 'service')[i], 434, y + 13, 34)
        f.text(478, y + 38, k, 22)
        f.text(576, y + 38, v, 24, bold=True, mono=True)
        f.line(270, 208, 340, 208) if i == 0 else None
        f.line(340, y + 30, 340, 208)
        f.arrow(340, y + 30, 412, y + 30)
        if ok:
            f.arrow(746, y + 30, 836, y + 30)
        else:
            f.line(746, y + 30, 790, y + 30)
            f.cross(806, y + 30, 13)
        f.text(850, y + 39, ('実行する', '理由を返して止める', '本物の鍵を付けて送る', '1時間60回まで')[i], 26, bold=not ok)
    f.save('boxmap')


def temporal():
    f = Fig()
    f.text(0, 32, 'Agentがやったこと', 28, bold=True)
    f.arrow(0, 214, 1152, 214)
    steps = ((90, '10:00', 'git add'), (316, '10:02', 'npm test'), (542, '10:03', 'git push'), (768, '10:08', 'npm test'), (994, '10:09', 'git push'))
    res = (None, ('失敗', 0), ('止める', 0), ('成功', 1), ('通す', 1))
    for (x, t, c), r in zip(steps, res):
        f.box(x - 96, 62, 208, 70, key=c == 'git push')
        f.g({'git add': 'document', 'npm test': 'flask', 'git push': 'push'}[c], x - 84, 79, 36)
        f.text(x + 30, 106, c, 25, bold=True, anchor='middle', mono=True)
        f.line(x + 8, 132, x + 8, 206)
        f.p.append(f'<circle cx="{x + 8}" cy="214" r="9" fill="{P["ink"]}"/>')
        f.text(x + 8, 256, t, 25, anchor='middle')
        if r:
            f.check(x - 36, 294) if r[1] else f.cross(x - 26, 291, 10)
            f.text(x + 4, 300, r[0], 28, bold=True)
    f.box(0, 334, 1152, 80)
    f.g('box', 22, 348, 52)
    f.text(96, 384, '最後のgit addより後にnpm testが成功していて、15分以内ならpushを通す', 28)
    f.save('temporal')


def creds():
    f = Fig()
    f.box(0, 40, 350, 280)
    f.logo('claude', 24, 62, 60)
    f.text(100, 102, '箱の中のAgent', 27, bold=True)
    f.text(24, 176, '見えているのは', 25)
    f.text(24, 210, 'ダミーの値', 25)
    f.box(24, 236, 302, 60)
    f.text(175, 275, 'placeholder', 26, anchor='middle', mono=True)
    f.arrow(350, 180, 440, 180)
    f.box(452, 40, 330, 280, key=True)
    f.g('box', 474, 56, 50)
    f.g('key', 708, 58, 48)
    f.text(540, 92, 'Box', 30, bold=True)
    f.text(476, 144, '宛先がgithub.comなら', 25)
    f.text(476, 180, '出ていく瞬間に差し替え', 25)
    f.box(476, 236, 282, 60)
    f.text(617, 275, 'ghp_...', 26, bold=True, anchor='middle', mono=True)
    f.arrow(782, 180, 890, 180)
    f.logo('github', 966, 112, 116)
    f.text(1024, 272, 'GitHub', 28, bold=True, anchor='middle')
    f.say(130, 350, 620, 64, ['中身を表示しろと言われても、持っていないんだよね'], (170, 326))
    f.save('dummy-value')


def flood():
    f = Fig()
    f.text(0, 32, '検索結果をそのまま渡した場合', 28, bold=True)
    for i, (t, extra) in enumerate((('1回目', '検索した直後'), ('2回目', 'コードを読む'), ('3回目', 'テストを直す'))):
        y = 56 + i * 104
        f.text(0, y + 38, t, 28, bold=True)
        f.text(0, y + 72, extra, 24)
        f.box(190, y, 620, 82, key=True)
        f.g('log', 212, y + 17, 48)
        f.text(520, y + 52, 'Issue 2,000件　144 KiB', 28, bold=True, anchor='middle')
        w = 60 + i * 110
        f.box(818, y, w, 82)
    f.text(818, 34, '新しい内容', 25)
    f.say(190, 366, 700, 50, ['欲しいのは支払いの5件なのに、毎回ぜんぶ送り直している'], (500, 350), 25)
    f.save('flood')


def tree():
    f = Fig()
    f.g('stash', 0, 0, 42)
    f.text(56, 32, 'Agentから見えるフォルダー', 28, bold=True)
    f.box(0, 50, 640, 362)
    rows = (('/tmp/ops-context/', ''), ('  _sources/', '何があるかの説明'), ('  mcp/issues/_tools/', '道具の定義'),
            ('  mcp/issues/_tools_results/', '検索結果'), ('  agentcore-memory/', '長期の記憶'), ('  local/memories/', '作業メモ'))
    for i, (p, d) in enumerate(rows):
        y = 96 + i * 57
        if i == 3:
            f.box(14, y - 36, 612, 54, key=True)
        f.text(24, y, p, 23, bold=i in (0, 3), mono=True)
        f.text(612, y, d, 23, anchor='end')
    f.arrow(640, 232, 704, 232)
    f.g('cli', 716, 0, 42)
    f.text(772, 32, 'いつものコマンドで読む', 28, bold=True)
    for i, (c, d) in enumerate((('cat _sources/*.md', '何が使えるかを知る'), ('grep -ril payment .', '関係する資料を探す'), ("jq '.items[] | ...'", '5件だけ取り出す'))):
        y = 50 + i * 124
        f.box(716, y, 436, 112)
        f.text(738, y + 46, '$ ' + c, 25, bold=True, mono=True)
        f.text(738, y + 88, d, 25)
    f.save('tree')


def stashflow():
    f = Fig()
    cols = ((100, 'Agent', 'harness', 40), (576, 'Stash', 'stash', 40), (1052, 'Issue管理', 'service', 66))
    for x, n, ic, hw in cols:
        f.g(ic, x - hw - 54, 0, 42)
        f.text(x, 34, n, 28, bold=True, anchor='middle')
        f.line(x, 46, x, 412, True)
    f.arrow(110, 98, 566, 98)
    f.text(338, 84, 'search_issues', 25, bold=True, anchor='middle', mono=True)
    f.arrow(586, 98, 1042, 98)
    f.text(814, 84, 'MCPで問い合わせる', 25, anchor='middle')
    f.arrow(1042, 166, 586, 166)
    f.text(814, 152, '2,000件　144 KiB', 26, bold=True, anchor='middle')
    f.box(596, 190, 440, 64)
    f.text(816, 231, '全部をファイルに保存', 26, anchor='middle')
    f.arrow(566, 232, 110, 232)
    f.box(140, 146, 396, 70, key=True)
    f.text(338, 190, '見出しの表とファイルの場所', 26, bold=True, anchor='middle')
    f.arrow(110, 318, 566, 318)
    f.text(338, 304, 'jqで「payments」を絞る', 25, anchor='middle')
    f.arrow(566, 392, 110, 392)
    f.box(238, 336, 200, 48, key=True)
    f.text(338, 370, '5件だけ', 27, bold=True, anchor='middle')
    f.say(646, 308, 380, 100, ['2回目からは', '問い合わせずに読めるよ'], (584, 358))
    f.save('stashflow')


def evals():
    f = Fig()
    f.text(0, 32, 'テストする課題', 28, bold=True)
    for i, (n, d) in enumerate((('返金が二重に走る', '正しく直せるはず'), ('税込の端数がずれる', '正しく直せるはず'), ('仕様どおりの動き', '直さず説明するはず'))):
        y = 50 + i * 122
        f.box(0, y, 344, 110)
        f.text(20, y + 46, n, 26, bold=True)
        f.text(20, y + 86, d, 24)
        f.arrow(344, y + 55, 412, y + 55)
        f.line(424, y + 55, 424, y + 55)
    f.box(424, 50, 216, 354)
    f.robot(486, 116, 92)
    f.text(532, 252, 'Agentを', 26, anchor='middle')
    f.text(532, 288, '動かす', 26, anchor='middle')
    f.arrow(640, 227, 708, 227)
    f.g('evals', 720, 0, 44)
    f.text(776, 32, '評価器が採点する', 28, bold=True)
    for i, (k, v, ok) in enumerate((('結果', 'テストが通ったか', 1), ('過程', '道具の使い方は妥当か', 1), ('失敗', 'どこで間違えたのか', 0))):
        y = 50 + i * 122
        f.box(720, y, 432, 110, key=True)
        f.g(('flask', 'tool', 'search')[i], 738, y + 31, 48)
        f.text(802, y + 66, k, 28, bold=True)
        f.text(872, y + 65, v, 26)
    f.save('evals')


def optimize():
    f = Fig()
    f.text(0, 32, '変えてよいところ', 28, bold=True)
    for i, (n, d) in enumerate((('指示文', '文章を書き直す'), ('道具の説明', '文章を書き直す'), ('考える深さ', '値を選ぶ'))):
        y = 50 + i * 84
        f.box(0, y, 372, 74)
        f.text(18, y + 47, n, 26, bold=True)
        f.text(180, y + 46, d, 24)
    f.arrow(372, 172, 436, 172)
    f.text(448, 32, '候補を試して選ぶ', 28, bold=True)
    for i, (n, d) in enumerate((('探す用', '候補を試す'), ('選ぶ用', '良い候補を決める'), ('確認用', '今の設定と比べる'))):
        y = 50 + i * 84
        f.box(448, y, 366, 74)
        f.text(466, y + 47, n, 25, bold=True)
        f.text(590, y + 46, d, 24)
    f.arrow(814, 172, 878, 172)
    f.text(890, 32, '差分で受け取る', 28, bold=True)
    f.box(890, 50, 262, 242, key=True)
    f.g('document', 1076, 222, 54)
    f.text(910, 108, 'best.diff', 28, bold=True, mono=True)
    f.text(910, 162, '読んで納得したら', 25)
    f.text(910, 200, '自分で反映する', 25)
    f.box(0, 322, 1152, 92)
    f.g('evals', 22, 342, 52)
    f.text(94, 378, '公式の結果', 26)
    f.text(260, 378, '仕事の成功率', 26)
    f.text(440, 382, '60% → 99%', 40, bold=True)
    f.text(710, 378, 'トークン費用', 26)
    f.text(882, 382, '16%減', 40, bold=True)
    f.save('optimize')


def decider():
    f = Fig()
    f.text(0, 32, '渡すもの', 28, bold=True)
    f.box(0, 50, 400, 130)
    f.text(20, 92, '状況', 24)
    f.text(20, 134, '返金が2回されました！', 28, bold=True)
    f.box(0, 200, 400, 212)
    f.text(20, 242, '質問と選択肢', 24)
    f.text(20, 284, 'どのチームが見る？', 28, bold=True)
    f.code(20, 332, ['billing', 'sales / retail'], 26, 42)
    f.arrow(400, 230, 456, 230)
    f.box(468, 96, 230, 268)
    f.g('decider', 544, 116, 78)
    f.text(583, 236, 'Decider', 30, bold=True, anchor='middle')
    f.text(583, 284, '文章は書かない', 25, anchor='middle')
    f.text(583, 322, '1回読むだけ', 25, anchor='middle')
    f.arrow(698, 230, 754, 230)
    f.text(766, 32, '返ってくるもの（例）', 28, bold=True)
    for i, (n, v) in enumerate((('billing', 94), ('retail', 4), ('sales', 2))):
        y = 50 + i * 122
        f.box(766, y, 386, 108, key=i == 0)
        f.text(786, y + 44, n, 27, bold=i == 0, mono=True)
        f.text(1132, y + 46, f'{v}%', 32, bold=True, anchor='end')
        f.p.append(f'<rect x="786" y="{y + 66}" width="346" height="20" rx="3" fill="{P.get("track", "#48484c")}"/><rect x="786" y="{y + 66}" width="{346 * v / 100:.0f}" height="20" rx="3" fill="{AGENT}"/>')
    f.save('decider')


def route():
    f = Fig()
    f.box(0, 128, 260, 150)
    f.text(20, 178, '判断したいこと', 27, bold=True)
    f.text(20, 218, 'この修正は', 25)
    f.text(20, 252, '誰に見てもらう？', 25)
    f.arrow(260, 203, 322, 203)
    f.box(334, 92, 230, 222, key=True)
    f.g('decider', 410, 110, 78)
    f.text(449, 230, 'Decider', 30, bold=True, anchor='middle')
    f.text(449, 276, '答えと自信を返す', 25, anchor='middle')
    f.line(564, 203, 624, 203)
    f.line(624, 62, 624, 344)
    for y, k, t, d in ((62, '自信がある', 'そのまま進める', 'billingチームに割り当てる'), (203, '自信がない', '大きなモデルに聞く', '本文を読んで考えてもらう'), (344, 'それでも迷う', '人に聞く', '判断の材料を添えて渡す')):
        f.text(640, y - 14, k, 24)
        f.arrow(624, y, 796, y)
        f.box(808, y - 56, 344, 112)
        f.g('approval' if y == 62 else 'chip' if y == 203 else 'user', 1096, y - 48, 40)
        f.text(828, y - 8, t, 28, bold=True)
        f.text(828, y + 32, d, 24)
    f.save('route')


def moved():
    f = Fig()
    f.text(0, 34, '前の名前', 28, bold=True)
    f.text(560, 34, '今はここ', 28, bold=True)
    rows = (('strands-agents-tools', '使うとエラーになる', 'SDKに同梱の道具・MCPサーバー', 'vended_tools'), ('sdk-typescript', '独立したリポジトリ', 'harness-sdkの中', 'strands-ts/'),
            ('mcp-server / docs', '独立したリポジトリ', 'harness-sdkの中', 'strands-mcp/  site/'))
    for i, (a, b, c, d) in enumerate(rows):
        y = 48 + i * 124
        f.box(0, y, 460, 112)
        f.text(22, y + 48, a, 27, bold=True, mono=True)
        f.text(22, y + 90, b, 25)
        f.arrow(460, y + 56, 548, y + 56)
        f.box(560, y, 592, 112, key=True)
        f.g(('tool', 'code', 'document')[i], 1070, y + 28, 56)
        f.text(582, y + 48, c, 27, bold=True)
        f.text(582, y + 90, d, 25, mono=True)
    f.save('moved')


def answer():
    f = Fig()
    f.person(4, 2, 70)
    f.say(110, 6, 660, 66, ['支払いのバグのIssueを探して、直しておいて'], (84, 42), 27)
    cols = (('Issueを探す', 'Stash', ['2,000件はファイルへ', '読むのは5件だけ']), ('コードを直す', 'Harness', ['道具も会話の整理も', '最初から入っている']),
            ('テストする', 'Box', ['許可した範囲外は', '触らせず止める']), ('反映する', 'Box', ['テスト通過まで止め', '鍵も隠して送る']))
    for i, (t, n, d) in enumerate(cols):
        x = i * 296
        f.box(x, 104, 264, 204, key=True)
        f.g(n.lower(), x + 192, 116, 56)
        f.text(x + 18, 144, t, 25)
        f.text(x + 18, 196, n, 36, bold=True)
        f.text(x + 18, 244, d[0], 24)
        f.text(x + 18, 280, d[1], 24)
        if i < 3:
            f.arrow(x + 264, 206, x + 294, 206)
    f.box(0, 336, 1152, 78)
    f.g('evals', 20, 351, 48)
    f.text(88, 385, 'Evals', 30, bold=True)
    f.text(192, 384, '同じような課題をいくつも解かせて、任せてよいかを数字で見る', 26)
    f.save('answer')


def choose():
    f = Fig()
    rows = (('まず触ってみたい', 'CLI', 'strands'), ('アプリに組み込みたい', 'Harness', 'create_harness()'), ('ループから作り込みたい', 'Harness SDK', 'Agent(tools=[...])'),
            ('今のClaude Codeを閉じ込めたい', 'Box', 'box run claude'), ('検索結果で会話枠があふれる', 'Stash', 'stash create'), ('良くなったか分からない', 'Evals', 'strands-evals run'))
    for i, (q, n, c) in enumerate(rows):
        y = i * 70
        f.text(0, y + 41, q, 27)
        f.arrow(438, y + 32, 500, y + 32)
        f.box(512, y + 2, 640, 60, key=i == 0 or i == 3)
        f.g({'Harness SDK': 'sdk'}.get(n, n.lower()), 530, y + 11, 42)
        f.text(592, y + 42, n, 28, bold=True)
        f.text(826, y + 41, c, 25, mono=True)
    f.save('choose')


def strip(name, items, w, size=92):
    """章扉と表紙に置く、製品アイコンの列。"""
    f = Fig(w, size + 52)
    f.x0 = 0
    step = w / len(items)
    for i, (k, n) in enumerate(items):
        cx = step * (i + .5)
        f.g(k, cx - size / 2, 4, size)
        f.text(cx, size + 42, n, 26, bold=True, anchor='middle')
    f.save(name)


def column(name, items):
    """章扉の右。扱うものを縦に並べる。1つだけなら大きく。"""
    f = Fig(380, 480)
    f.x0 = 0
    if len(items) == 1:
        f.g(items[0][0], 70, 90, 240)
        f.text(190, 396, items[0][1], 40, bold=True, anchor='middle')
    else:
        size = 112
        gap = (480 - size * len(items)) / (len(items) + 1)
        for i, (k, n) in enumerate(items):
            y = gap + i * (size + gap)
            f.g(k, 4, y, size)
            f.text(150, y + size / 2 + 13, n, 38, bold=True)
    f.save(name)


def cells():
    """表の中に置くアイコン。"""
    for k in ('cli', 'harness', 'sdk', 'shell', 'box', 'stash', 'evals', 'tool', 'log', 'clock', 'database', 'document',
              'code', 'factory', 'flask', 'user', 'pc', 'lock', 'approval'):
        f = Fig(48, 48)
        f.x0 = 0
        f.g(k, 3, 3, 42)
        f.save(f'i-{k}')


if __name__ == '__main__':
    cells()
    ALL = (('harness', 'Harness'), ('sdk', 'SDK'), ('cli', 'CLI'), ('shell', 'Shell'), ('box', 'Box'), ('stash', 'Stash'), ('evals', 'Evals'), ('decider', 'Decider'))
    strip('row-all', ALL, 1080, 68)
    column('row-make', (ALL[1], ALL[0], ALL[2]))
    column('row-guard', (ALL[3], ALL[4]))
    column('row-remember', (ALL[5],))
    column('row-judge', (ALL[6], ALL[7]))
    column('row-rest', (('log', 'SOP'), ('factory', 'Factory'), ('flask', 'Labs')))
    team(); remain(); fit(); rest(); thennow(); growth(); scenario(); loop(); layers(); cli(); cost(); offload(); approval(); shell(); boxmap(); temporal(); creds()
    flood(); tree(); stashflow(); evals(); optimize(); decider(); route(); moved(); answer(); choose()
    overview('map')
    overview('map-make', ('cli', 'harness', 'sdk'))
    overview('map-guard', ('shell', 'box'))
    overview('map-remember', ('stash',))
    overview('map-judge', ('evals', 'decider'))
