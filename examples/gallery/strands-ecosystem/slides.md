---
marp: true
theme: black
layout: talk
paginate: true
title: "増えすぎたStrandsを全部整理してみた"
author: "神野 雄大"
chapters: [全体像, 作る, 守る, 覚える, 測る・判断する, 選び方]
photos: [私=figs/photo-46e9289e.png]
style: |
  section.talk.closing.back-cover:not(.cover) > .blocks > .image-block { order: -2; width: 220px; height: 220px; margin: 0 0 24px; }
  section.talk.closing.back-cover:not(.cover) > .blocks > .image-block img { border-radius: 50%; }
---
<!--
調査日：2026-12-24。strands-agents / strands-labs の各リポジトリと strandsagents.com のドキュメント・ブログを読んで書いた。自分では動かしていない。
題材は「支払いのバグのIssueを探して、直して、テストを通してpushする」。Issue 2,000件・144 KiB・5件はStash公式ブログの例、git pushの条件はBox公式ブログの例を借りた。ファイル名・時刻・チーム名の確率は説明用の例。
数字のうち費用・精度・成功率はすべてStrandsチームの公表値。
-->

<!-- _class: cover cover-talk -->
<!-- _paginate: false -->

# 増えすぎたStrandsを<br>全部整理してみた

<p class="kicker">2026年12月版</p>

<p class="sub">どれが何で、どれから使えばいいのか</p>

![Strandsの8つの名前](figs/row-all.svg)

<p class="who"><b>神野 雄大</b>Yudai Jinno</p>


---

<!-- _class: centered hero -->
<!-- _footer: "" -->

# Strandsといえば？

::: speech 私
Strandsといえば
**Agentが3行で書ける！**
っていうイメージ、ありませんか？
:::

---

<!-- _footer: "" -->

# 昔はこの3行がStrandsだった

2025年5月に出たときは数行でAgentが動く手軽さが売りでした。<br>作って話しかけるだけなので、覚えることもほとんどありません。

```python agent.py
from strands import Agent

agent = Agent()

agent("支払いのバグの直し方を教えて")
```

<!--
公開時の公式ブログ（2025-05-16 introducing-strands-agents）は「数行のコード」と紹介している。3行の例は説明用で、道具を渡すと行は増える。この書き方は今のHarness SDKでも同じ。
-->

---

<!-- _footer: "" -->

# それが今はこんなことになっている

1つだったStrandsは1年半で名前だらけになりました。<br>久しぶりに公式サイトを開くと別物に見えるかもしれません。

![](figs/thennow.svg)

---

<!-- _footer: "" -->

<!-- _class: centered hero -->

# 3行で書けるStrandsはどこに行った？

::: dialogue
- 私: えっ、私の知ってるStrandsと違う……。
  あの3行はもう使えないの？
- Agent君: 今も**Harness SDK**の名前で動くよ！
  その周りに仲間がどんどん増えたんだ。
:::

---

<!-- chapter: 全体像 -->

# 直近の4か月で5回も新しい名前が出た

最初の1年はSDKを中心に少しずつ広がっていました。<br>2026年9月からは毎月のように増えて、追いかけるのが大変です。

![](figs/growth.svg)

<!--
出典（strandsagents.com/blog/ の各記事の日付）：
2025-05-16 introducing-strands-agents／2025-11-20 introducing-strands-agent-sops／2026-02-23 introducing-strands-labs／2026-04-30 strands-agents-typescript-v1／2026-06-18 reduced-cost-better-isolation-more-resilience（Shell と Evals 1.0）
2026-09-21 introducing-strands-harness／10-01 introducing-strands-decider／10-07 strands-box-the-big-picture／11-30 strands-agents-rust-harness-sdk・introducing-strands-factory／12-01 introducing-strands-stash
SDK 1.0（2025-07）、双方向音声のGA（2026-10-05）、Decider v2（11-23）などは省いた。
-->

---

# 役割で並べるとこの1枚に収まる

真ん中がAgent本体で、外側のBoxが危ない操作を止めます。<br>右の2つは本体を助ける係で、下のEvalsが全体の出来を測ります。

![](figs/map.svg)

<!--
Harness は Harness SDK の上に載る薄い層（docs/user-guide/harness/composing-with-sdk/）。Box は Strands 専用ではなく、Claude Code・Codex・Kiro CLI・pi も動かせる。Shell は Box の中でも、単体のライブラリとしても使える。どれも単独で使え、全部そろえる必要はない。
-->

---

<!-- _footer: "" -->

<!-- _class: centered hero -->

# 全部入れないと動かないの？

::: dialogue
- 私: うわ、全体図だけでお腹いっぱい……。
  これ全部覚えないとダメ？
- Agent君: 大丈夫、**1つずつ単独で使える**よ！
  困ったところに足していけばいいんだ。
:::

---

# 1つの頼みごとで最後まで見ていく

支払いのバグを探して直すところまでAgentに任せてみます。<br>工程ごとに心配ごとが違うので、足したくなる道具も変わります。

![](figs/scenario.svg)

<!--
2,000件から5件という数は Stash 公式ブログの例（issue tracker returns 2,000 records, or 144 KiB / five records about the payments service）。ファイル名は説明用。
-->

---

<!-- _class: divider -->
<!-- chapter: 作る -->

# Agent本体は<br>どれで作る？

SDK・Harness・CLIの3つは
実は**中身が同じAgent**なんです！

![h:480](figs/row-make.svg)

---

# まずは真ん中の3つから

似た名前ですが、最初から用意されている量がそれぞれ違います。<br>一番内側のHarness SDKから順番に見ていきましょう。

![](figs/map-make.svg)

---

# SDKはモデルと道具の間を往復する

モデルに頼まれた道具を動かして、結果を返してもう一度聞きます。<br>この繰り返しを自分で書かずに済むのがHarness SDKの出発点です。

![](figs/loop.svg)

<!--
docs/user-guide/sdk/agents/agent-loop/。もともと「Strands Agents SDK」と呼ばれていたもの。パッケージ名は今も Python が strands-agents、TypeScript が @strands-agents/sdk、Rust が strands。
-->

---

# 書くのは道具と指示だけ

普通の関数に@toolを付けると、モデルから呼べる道具になります。<br>どの順番で使うかはモデルが決めるので、手順は書きません。

::: scale 0.76
```python agent.py
from strands import Agent, tool
@tool
def find_issue(keyword: str) -> list:
    """キーワードでIssueを探す"""
    return issues.search(keyword)

agent = Agent(tools=[find_issue])
agent("支払いのバグのIssueを探して")
```
:::

<!--
issues.search は説明用の仮の関数。直すところまで任せるなら同梱の shell や edit も tools に足す。vended_tools（SDKに同梱の道具）は docs/user-guide/sdk/tools/vended-tools/。モデルを指定しないと Amazon Bedrock を使う。
-->

---

<!-- _footer: "" -->

<!-- _class: centered hero -->

# 簡単だけど本番には足りない

::: dialogue
- 私: 3行に道具を足しただけ！最高！
  もうこれで本番いけるんじゃない？
- Agent君: 長い仕事だとコンテキストがあふれるし、
  次の日には全部忘れちゃうよ……。
:::

---

# 足りないものを全部入れたのがHarness

自分でつなぐはずだった部品が最初から設定済みで入っています。<br>Claude Codeのように、入れてすぐ仕事を頼める状態から始められます。

| | Harness SDKで作る | Harnessのデフォルト |
| --- | --- | --- |
| ![w:44](figs/i-tool.svg) 道具 | 自分で渡す | 端末・ファイル・Webなど8つ |
| ![w:44](figs/i-log.svg) 長い会話 | 自分で設定する | 自動で要約と退避 |
| ![w:44](figs/i-clock.svg) 会話の再開 | 保存先をつなぐ | .agent/sessionsに保存 |
| ![w:44](figs/i-database.svg) 記憶 | 保存先をつなぐ | .agent/memoryに保存 |

<!--
docs/user-guide/harness/reference/configuration/。既定の道具は shell / read / write / edit / web_fetch / web_search / programmatic_tool_caller / subagent の8つ。既定のモデルは bedrock/global.anthropic.claude-opus-5-5。
コンテナやLambdaではローカルのフォルダーが消えるので、保存先を差し替える（docs/user-guide/harness/production/）。
-->

---

# 3行どころか1行で作れるようになった

create_harness()だけで動き、変えたい設定だけ引数で渡します。<br>記憶を切ったり、危ない操作だけ人に確認させたりできます。

::: scale 0.86
```python agent.py
from strands_harness import create_harness

agent = create_harness(
    instructions="支払いチームの規約に従う",
    interventions="smart",  # 危ない操作だけ確認
    memory=False,           # 記憶は使わない
)
```
:::

<!--
interventions は "ask"（すべて確認）と "smart"（危険と判定した呼び出しだけ確認）が用意されている。Cedar のポリシーファイルや自作のハンドラーも渡せる（docs/user-guide/harness/configure/interventions/）。
-->

---

# 3つは順番に呼び出す関係にある

CLIがHarnessを呼び、HarnessはSDKのAgentを組み立てて返します。<br>返ってくるのは普通のAgentなので、SDKの機能もそのまま足せます。

![](figs/layers.svg)

<!--
"Strands harness is a thin composition layer, not a framework of its own." / 戻り値は plain Agent（composing-with-sdk）。CLIはTypeScript版の createHarness を使っている（strands-cli/README.md）。
-->

---

# CLIなら書く前に試せる

端末に入れて話しかけるだけで、Harnessの動きを確認できます。<br>うまくいった設定は/exportでコードにして持ち帰れます。

![](figs/cli.svg)

<!--
既定の許可の動き：作業フォルダー内の read は自動で許可、それ以外の道具は Allow once / Always allow / Deny once / Always deny を聞く（strands-cli/README.md「Tool approval and host execution」）。画面は説明用に簡略化したもの。最新は harness-cli v0.7.2（2026-12-23）。
-->

---

<!-- _footer: "" -->

<!-- _class: centered hero -->

# Harnessを変えると差が出るの？

::: dialogue
- 私: でも結局、賢さはモデル次第だよね？
  Harnessはどれでも同じじゃない？
- Agent君: 賢さはほぼモデルで決まるよ。
  でも**費用はHarnessで倍くらい変わる**んだ！
:::

---

# 同じモデルでも費用に差がついた

公式が約94,000回の試行で比べた、1回あたりの推定費用です。<br>オープンモデルではもっと安いHarnessもあり、最安とは限りません。

![](figs/cost.svg)

<!--
出典：https://strandsagents.com/blog/we-ran-94000-trials-to-measure-the-cost-of-harness-choice/（2026-10-13）。Strandsチーム自身による計測で、第三者の検証ではない。費用は請求額ではなくトークン量からの推定。
Claude系：$0.74 対 Claude Code $1.57。GPT系：$0.20（精度71.02%）対 OMP $0.49（69.73%）。公開モデル：Strands $1.23（41.82%）対 OpenCode $1.96（42.93%）。公開モデルの最安は DeepSeek Harness の $0.62、精度の最高は OpenCode。
9月の発表記事では平均32%減、10月の追跡記事では中央値で34%減と書かれている。集計の方法が違うので数字は混ぜない。
-->

---

# 安さの理由は送り直す量を減らすこと

会話は毎回まるごと送り直すので、長い結果が残ると高くつきます。<br>大きな結果は外に置いて、モデルには先頭と末尾だけ見せます。

![](figs/offload.svg)

<!--
出典：https://strandsagents.com/blog/jit-context-retrieval/（2026-12-10）。1,500トークンを超えた道具の結果は750トークンの見本に置き換え、文脈が85%埋まると古い会話を要約（直近4件は残す）。テスト結果の数字は同記事の例。
SDKでも context_manager="auto" で同じ仕組みを使える。
-->

---

# 1人で大変になったら分担させる

まず1人に道具を足し、役割や文脈を分けたいときだけ増やします。<br>次に動く相手をモデルが決めるか、コードで決めるかで選びます。

![](figs/team.svg)

<!--
docs/user-guide/sdk/multi-agent/multi-agent-patterns/。公式も "Most tasks do not"（多くの仕事に複数Agentは要らない）と書いている。離れたAgent同士は A2A でつなぐ。Harness には subagent が最初から入っている。
-->

---

# 迷ったらHarnessから始める

中身は同じAgentなので、後からSDKの部品に差し替えられます。<br>決まった手順の小さな処理だけなら、SDKで組む方が軽く済みます。

| | 向いている場面 | 書くもの |
| --- | --- | --- |
| ![w:44](figs/i-cli.svg) CLI | 自分の端末で使う・試作する | なし |
| ![w:44](figs/i-harness.svg) Harness | アプリに汎用のAgentを入れる | 変えたい設定だけ |
| ![w:44](figs/i-sdk.svg) Harness SDK | 道具や流れを絞って作り込む | 道具・指示・設定 |

<!--
SDKのドキュメントの冒頭にも、初めてなら Harness から、と案内がある。モデル1つ・道具数個・短い処理なら自作ループのままでよいという案内もある（docs/user-guide/migrate/choosing-an-agent-foundation/）。
-->

---

<!-- _class: divider -->
<!-- chapter: 守る -->

# 任せたいけど<br>何でもされると困る

コマンドを打てるAgentを
どうやって閉じ込めるか見ていきます！

![h:480](figs/row-guard.svg)

---

<!-- _footer: "" -->

<!-- _class: centered hero -->

# 許可を聞いてくれるなら安全？

::: dialogue
- 私: CLIは実行前に聞いてくれるし、
  変なコマンドは断ればいいよね？
- Agent君: 許可した後は自由なんだ。
  100回聞かれたら読まずに押すよね？
:::

---

# 許可しても触れる範囲は狭まらない

許可したコマンドは自分と同じ権限でPC上で動きます。<br>CLIのREADMEにもOSのサンドボックスではないと書かれています。

![](figs/approval.svg)

<!--
strands-cli/README.md："This approval layer is not an operating-system sandbox. ... work runs in the host process with the user's permissions." -p や ACP サーバーのモードには許可の画面がない。
-->

---

# 閉じ込める仕組みはShellとBoxの2つ

Shellは自分のアプリに組み込む、仮想のコマンド環境です。<br>BoxはAgentを丸ごと箱に入れて、外に出る操作を全部調べます。

![](figs/map-guard.svg)

<!--
Harness の既定の shell ツールは Strands Shell ではない。既定ではホストのシェルで動く。名前が似ているので注意。
-->

---

# Shellは渡したもの以外が存在しない

本物のシェルは起動せず、プロセスの中でコマンドを再現します。<br>見せるフォルダーと鍵だけ先に渡し、それ以外は見えなくします。

![](figs/shell.svg)

<!--
docs/user-guide/shell/。Bourne互換、50以上のコマンド、fork・exec・syscallを使わない。Python・Node.js・MCPサーバー（uvx strands-shell --mcp）から使える。v0.8.0（2026-12-18）。
mode の既定はコードからだと direct（本物のファイルを書き換える）なので、copy を必ず明示する。既定のネットワークは社内向けのアドレスやメタデータの宛先を止め、公開URLは通す。
鍵は宛先のURLが一致したときに差し込まれ、環境変数や出力には出ない。画面の応答は説明用の要約。
-->

---

# Boxは出口を1つにして全部調べる

中のAgentはOSの仕組みで囲まれ、外へは必ずBoxを経由します。<br>モデルの外で判定するので、Agentが何を言ってもルールは変わりません。

![](figs/boxmap.svg)

<!--
https://strandsagents.com/blog/strands-box-the-big-picture/ と box/docs/cli/how-box-works.md。Claude Code・Codex・Kiro CLI・pi に対応。git push を止める・awsのMCPを1時間60回までにする例は公式ブログのポリシー例。
ポリシーは Dogwood という言語で policy.dw に書く。
-->

---

# テストが通るまでpushさせない

Boxはそれまでに何をしたかまで見て、操作を判定します。<br>pushを丸ごと禁止せず、条件を満たしたときだけ通せます。

![](figs/temporal.svg)

<!--
公式ブログのポリシー例をもとに時刻を付けたもの。直近の git add より後、15分以内に npm test が成功（status 0）していることが条件。公式も「これだけでは完全なポリシーではない（git switch などで抜けられる）」と断っている。
-->

---

# 鍵はAgentに見せないまま使わせる

箱の中にはダミーの値だけを置き、本物はBoxが持っています。<br>怪しい文章にだまされても、渡せる鍵がそもそもありません。

![](figs/dummy-value.svg)

<!--
box/docs/cli/how-box-works.md「Credentials」。鍵の置き場所は環境変数の名前やパスワード管理ツールを指定する。鍵の値は設定に書かない。
鍵そのものは渡らないが、許可した宛先への操作は鍵の権限でできてしまう。権限の絞り込みは別に必要。
-->

---

# Boxに入れても残る心配がある

箱の中で許可した操作は、確認なしでそのまま実行されます。<br>公式が挙げている限界を読んで、足りない分は自分で補いましょう。

![](figs/remain.svg)

<!--
box/docs/cli/limitations.md。ポリシーのファイル規則が判定するのは箱のシェルとPythonだけで、Agent自身のファイル操作の道具はプロファイルで許可した範囲を読み書きできる。
複数テナントのクラウド環境では AgentCore Runtime などのセッションごとの microVM と組み合わせることを公式が勧めている。Box は preview（v0.4.1、2026-12-10）。Apple silicon の macOS 15以降と Linux（ARM64・x86-64）。
-->

---

# 似た3つは囲むものが違う

SDKにもSandboxという機能があり、実行先をDockerなどに移せます。<br>何を囲みたいかで選び、必要なら重ねて使います。

| | ![w:44](figs/i-shell.svg) Shell | ![w:44](figs/i-sdk.svg) SDKのSandbox | ![w:44](figs/i-box.svg) Box |
| --- | --- | --- | --- |
| ![w:44](figs/i-lock.svg) 囲むもの | コマンド | コマンドとファイル操作 | Agent全体 |
| ![w:44](figs/i-pc.svg) 動く場所 | アプリの中 | Dockerや別サーバー | 自分のPCなど |
| ![w:44](figs/i-approval.svg) 強み | 起動が1ms未満 | 本物のコマンドが動く | 履歴を見て判定 |
| ![w:44](figs/i-user.svg) 対象 | 自作のAgent | 自作のAgent | Claude Codeなど |

<!--
Shell：公式の比較表で Docker 約200ms・クラウドのサンドボックス約1秒・Shell 1ms未満。プロセス内の仲介であり、悪意あるコードを動かす用途の隔離ではない（docs/user-guide/shell/security/）。
SDKのSandbox：DockerSandbox と SshSandbox が付属。Agent本体は外に残り、実行だけを中で行う（docs/user-guide/sdk/sandbox/）。
Box Core を使うと自作のAgentもBoxで動かせる。
-->

---

<!-- _class: centered hero -->
<!-- _footer: "" -->

# 守り方のまとめ

::: band 0.94
1回ずつ許可ボタンを押すより、
**先に範囲を決めて任せきる！**
Claude Codeを普段使っている方は
Boxから試すのが早いです！
:::

---

<!-- _class: divider -->
<!-- chapter: 覚える -->

# 2,000件のIssueを<br>どう読ませる？

検索結果も記憶も
**ただのファイル**にしてしまうのがStashです！

![h:480](figs/row-remember.svg)

---

# 1回の検索結果を何度も送り直す

一度受け取った検索結果はその後のやり取りでも送られ続けます。<br>件数が多いほど費用が増え、大事な5件も埋もれてしまいます。

![](figs/flood.svg)

<!--
2,000件・144 KiB は Stash 公式ブログの例。途中で要約や退避をしない場合の図。
-->

---

# Stashは資料と記憶の置き場所を作る

Agentとモデルの外に、読みたい分だけ取り出せる場所を用意します。<br>Claude CodeやCodexとも組めるので、本体を選びません。

![](figs/map-remember.svg)

<!--
対応：Claude Code・Codex・Kiro・Strands Agents。v0.1.0（2026-12-01、preview）。
-->

---

# 外の情報が1つのフォルダーに並ぶ

Issueも長期の記憶もAgentからはただのファイルに見えます。<br>catやgrepは元から得意なので、使い方を教えずに済みます。

![](figs/tree.svg)

<!--
stash/docs/user/overview.md と公式ブログのフォルダー例を組み合わせたもの。つなげる先：AgentCore Memory、Bedrock Knowledge Bases、Web Search、AWS Context、MCPサーバー、プラグイン。
-->

---

# モデルに渡すのは見出しと5件だけ

検索結果は全部ファイルに置き、モデルには場所と一部だけ返します。<br>そこから必要な行だけ絞り込めるので、同じ検索を繰り返さずに済みます。

![](figs/stashflow.svg)

<!--
公式ブログの progressive disclosure の例。見本にも一部の行は入るため、文脈に入るのが厳密に5件だけになるわけではない。矢印は流れを簡略化したもの（jqはフォルダーを直接読む）。
-->

---

<!-- _footer: "" -->

<!-- _class: centered hero -->

# Harnessの退避機能と何が違うの？

::: dialogue
- 私: 長い結果を外に置くのって、
  さっきのHarnessもやってたよね？
- Agent君: いいところに気付いたね！
  Stashは**本体が変わっても使える**よ！
:::

---

# 覚える仕組みは3つを使い分ける

Harnessだけで足りるなら、まだStashを足す必要はありません。<br>情報源が増えたときや、別のAgentとも共有したいときに足します。

| | ![w:44](figs/i-harness.svg) 会話の整理 | ![w:44](figs/i-harness.svg) 記憶 | ![w:44](figs/i-stash.svg) Stash |
| --- | --- | --- | --- |
| ![w:44](figs/i-document.svg) 残すもの | 会話と長い結果 | 次回も使う知識 | 検索結果・資料・メモ |
| ![w:44](figs/i-clock.svg) 期間 | 今の会話 | 会話をまたぐ | 会話をまたぐ |
| ![w:44](figs/i-user.svg) 使えるAgent | Strands | Strands | Claude Codeなども |

<!--
Stash のファイルは上限や期限で消えることがある。会話をまたいだ引き継ぎはローカルのメモか、書き戻しできる情報源（AgentCore Memory など）による。書き戻しは設定したときだけ。
-->

---

# 短い質問にはStashを使わない

フォルダーの説明から読み始めるので、1問だけだと割に合いません。<br>公式もStashあり・なしで比べてから決めるよう勧めています。

![](figs/fit.svg)

<!--
https://strandsagents.com/blog/introducing-strands-stash/「Where Stash fits, and where it doesn't」。0.1では、リモートMCPのOAuthの管理・SSE・Windowsに未対応。
-->

---

<!-- _class: divider -->
<!-- chapter: 測る・判断する -->

# 直ったって<br>どうやって分かる？

1回うまくいっただけで
任せてしまうのはちょっと怖いですよね。

![h:480](figs/row-judge.svg)

---

# 測るEvalsと判断するDecider

Evalsは作ったAgentに試験を受けさせて点数を付けます。<br>Deciderは途中の「どっち？」に、選択肢ごとの確率で答えます。

![](figs/map-judge.svg)

---

# 課題をいくつも解かせて採点する

答えだけでなく、どんな道具をどう使ったかも採点できます。<br>指示文を直した後に同じ試験を解かせれば、悪化にも気付けます。

![](figs/evals.svg)

<!--
docs/user-guide/evals-sdk/。Case・Experiment・Evaluator の3つで組む。評価器は30種類以上のページがある。ほかに、利用者役のシミュレーター・わざと道具を失敗させる chaos testing・攻撃を試す red teaming。v1.14.0（2026-12-16）。Python版のみ。Strands以外のAgentも評価できる。
仕事の名前は説明用の例。
-->

---

# 点数がつくと改善も任せられる

Evalsは指示文や設定の候補を試し、点数の良いものを選びます。<br>勝手には書き換えず差分で渡すので、採用は自分で決められます。

![](figs/optimize.svg)

<!--
https://strandsagents.com/blog/introducing-harness-optimization-strands-evals/（2026-11-30）。τ²-bench telecom、モデルは Claude Haiku 5.5。最初の Harness 59.9% → 選ばれた Harness 99.1%、トークン費用は0.84倍。公式の結果で、自分の仕事で同じだけ伸びるとは限らない。設定値の差分は best.values.json に出る。
-->

---

<!-- _footer: "" -->

<!-- _class: centered hero -->

# 「どっち？」だけ聞きたいときもある

::: dialogue
- 私: このバグ、どのチームの担当かだけ
  知りたいのに、長い説明が返ってくる……。
- Agent君: それなら文章を書かないモデルの出番！
  **Decider**に選択肢を渡してみて。
:::

---

# Deciderは選択肢から1つ選ぶだけ

文章を作らず、選択肢ごとの確率を1回の計算で返します。<br>返事の形が決まっているので、コードでそのまま分岐できます。

![](figs/decider.svg)

<!--
https://strandsagents.com/blog/introducing-strands-decider-v2/（2026-11-23）。確率の値は説明用の例。v2 は Gemma 4 をもとにした E2B・E4B・12B・26B-A4B・31B の5種類、Apache-2.0。strands-decider ask コマンドで試せる。
SDK側にも decision models という決まった答えをもらう仕組みがあり、普通のLLMでも Decider でも使える（docs/user-guide/sdk/decision-models/）。
-->

---

# 自信がないときだけ大きなモデルに聞く

確率が高ければ進み、低ければ大きなモデルや人に任せます。<br>Amazon社内のチケット分類で費用を98%減らした事例もあります。

![](figs/route.svg)

<!--
https://strandsagents.com/blog/amazon-saves-millions-replacing-sonnet-with-strands-decider/（2026-11-09）。Amazon社内のチケット分類で Claude Sonnet 4.6 を Decider（E4B）に置き換え、費用98%減と公表。1件あたり約640ms（SageMaker の ml.g5.xlarge）。両方を並べて動かす期間を設けてから切り替えている。
どこから「自信がある」とするかは、自分のデータで決める。
-->

---

<!-- _class: divider -->
<!-- chapter: 選び方 -->

# 残りの名前も<br>片付けてしまおう

検索すると出てくるけど
役割が分かりにくいものたちです！

![h:480](figs/row-rest.svg)

---

# 残りは作る人向けと実験の2種類

どちらもAgentの本体ではないので、最初は知らなくても困りません。<br>Claude Codeで書くなら、左のMCPサーバーだけ先に入れると楽です。

![](figs/rest.svg)

<!--
Labsは変わりやすい前提なので、本番に入れる前に更新状況を見る。
MCPサーバー：strands-agents-mcp-server。Claude Code・Codex・Cursor 用のプラグインもある（docs/user-guide/build-with-ai/）。
Agent SOP：MUST・SHOULD・MAY で守る度合いを書く。https://github.com/strands-agents/agent-sop
拡張テンプレート：https://github.com/strands-agents/extension-template
Factory：https://strandsagents.com/blog/introducing-strands-factory/。AgentCore Runtime 上に構える参考構成で、experimental。Rust版の Harness はこれを使って作られた。

https://github.com/strands-labs。ほかに Strands for Cosmos・Benchmark Harnesses・PyWebRTC Audio。robots-sim はアーカイブ済み。
Decider のリポジトリは今も strands-labs にあるが、公式サイトの製品一覧には Harness などと並んで載っている。
-->

---

# 古い記事の名前には気を付ける

以前の道具パッケージは非推奨で、importするとエラーになります。<br>分かれていたリポジトリも多くがharness-sdkにまとまりました。

![](figs/moved.svg)

<!--
docs/user-guide/migrate/strands-agents-tools/："Its tools raise errors at import time." 置き換え先の一覧もこのページにある。browser など、同じものがない道具もある。
アーカイブ済み：tools・sdk-typescript・docs・mcp-server・agent-builder。
-->

---

# 最初の頼みごとに戻るとこうなる

最初に並べた4つの心配に、それぞれ担当がつきました。<br>いっぺんに全部入れなくても、困った工程から足せば十分です。

![](figs/answer.svg)

<!--
Box は Strands CLI 用のプロファイルを標準では持たない。Harness で作ったAgentを Box に入れるときは Box Core を使う（box/examples/ に Strands CLI と Python SDK の例）。Claude Code などを使うなら box run で済む。
-->

---

# 困っていることから1つ選ぶ

名前を覚えるより、今の困りごとから探すと迷いません。<br>Claude Codeを使い続けたい方も、BoxとStashは試せます。

![](figs/choose.svg)

---

# 安定度にはまだ差がある

BoxとStashはまだ出たばかりなので、バージョンも見ておくと安心です。<br>新しいものは影響の小さいところから試すのがよさそうです。

| 段階 | 該当するもの |
| --- | --- |
| 1.0以降 | ![w:44](figs/i-sdk.svg) Harness SDK（Python・TypeScript） ![w:44](figs/i-evals.svg) Evals |
| 1.0未満 | ![w:44](figs/i-harness.svg) Harness　![w:44](figs/i-cli.svg) CLI　![w:44](figs/i-shell.svg) Shell |
| プレビュー | ![w:44](figs/i-box.svg) Box　![w:44](figs/i-stash.svg) Stash　![w:44](figs/i-code.svg) Rust版 |
| 実験 | ![w:44](figs/i-factory.svg) Factory　![w:44](figs/i-flask.svg) Labs |

<!--
2026-12-24時点のGitHubのリリース：SDK python v1.71.0・typescript v1.30.0（12/23）、Evals v1.14.0（12/16）、Harness python・typescript v0.8.0（12/15、PythonのパッケージはBeta表記）、CLI v0.7.2（12/23）、Shell v0.8.0（12/18）、Box v0.4.1（12/10）、Stash v0.1.0（12/1）、Rust v0.1.0（12/1）。
-->

---

<!-- _footer: "" -->

<!-- _class: centered hero -->

# 結局何から覚えればいい？

::: dialogue
- 私: 名前は分かったけど、
  3行だけのころが懐かしいな……。
- Agent君: 今も**3行から始めていい**んだよ！
  困ったら、そのとき仲間を1つ足そう。
:::

---

# 最初の一歩は今も3行で済む

まずCLIで会話してみて、気に入ったらコードに書き出します。<br>デフォルトはBedrockなので、AWSの認証情報だけ用意してください。

```bash 端末
npm install -g @strands-agents/cli

cd ~/src/my-app
strands "このリポジトリが何をするものか教えて"
```

<!--
既定は Amazon Bedrock の Claude Opus 5.5。初回の設定画面で Anthropic・OpenAI・Google・Ollama なども選べる。モデルの利用料がかかる。
-->

---

<!-- _class: centered hero -->
<!-- _footer: "" -->

# 増えた理由

::: band 0.94
3行で**作る**だけだったStrandsが、
**守る・覚える・測る**まで広がった！
全部覚えなくて大丈夫です。
困りごとに合わせて1つ足してみてください！
:::

---

<!-- _class: closing back-cover -->
<!-- _footer: "" -->

# ありがとうございました！

まずはstrandsと打つところから始めてみてください！

<p class="who"><b>神野 雄大</b>X @yjinn448208</p>

![](figs/photo-46e9289e.png)
