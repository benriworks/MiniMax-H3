# 2026年のChatGPTとClaude Codeの進化を振り返る。dotsとClaude Duetにどこまで仕事を任せられるか

出版社への請求漏れを見つけたエージェントは、請求書を作成し、本人の承認を得て送信しました。通話の準備をしていたもう一つのエージェントは、通話の直後にフライトがあることに気づき、日程変更を提案しました。

前者はOpenAIの**dots**、後者はAnthropicの**Claude Duet**です。両社が公表したテスターの事例で、共通するのは、利用者が次の指示を出す前にエージェントが対応の必要な事柄を見つけたことです。BenriWorksは、ここに2026年のAIアシスタントの転機があったと考えています。

では、どの段階で本人の承認が必要になるのでしょうか。請求書を準備する段階と取引先に送る段階では、エージェントに必要な権限が変わります。

## dotsが請求漏れを見つけてから送信するまで

9月29日、OpenAIは[DevDay 2026](https://learn.chatgpt.com/ja-JP/docs/whats-new/devday-2026)でdotsを発表し、[公式X](https://x.com/OpenAI/status/2104984504133918973)で「always-on agents」と紹介しました。個々のdotには[専用のクラウドコンピューター](https://learn.chatgpt.com/docs/dots)があります。チャットを閉じても、dotはユーザーが設定した目標と権限に沿ってタスクを継続できます。

[OpenAIの発表](https://openai.com/index/introducing-dots/)によると、初期テスターのdotは出版社への請求漏れを発見した後、請求書を作成しました。送信したのは、テスターが承認した後です。

この事例から、バックグラウンドでの調査にメールの送信権限も付随すると考えると、権限の範囲を取り違えます。OpenAIが**proactive research**と呼ぶ調査に使えるのは、接続済みアプリに対する読み取り専用ツールです。この調査中は、メッセージの送信、アプリ内のデータ変更、ブラウザやコンピューターの操作はできません。

外部への送信など、アカウントや情報共有に影響する操作には別の審査があります。ユーザーは**Custom Rules**で個々の操作を許可するか、承認を求めるか、禁止するかを指定できます。dotは指示、ルール、組み込みの安全要件を照合し、自動実行できる操作、承認が必要な操作、本人が実行する操作を判定します。パスワードの変更は本人が行います。

## Claude Duetが通話の日時変更を提案した理由

10月21日、Anthropicは[Claude Duetのリサーチプレビュー](https://claude.com/ja/resources/articles/claude-duet)を発表しました。[公式X](https://x.com/claudeai/status/2112984664256241837)での表現は「a proactive agent」です。Claude DuetはClaude Codeから独立したアプリで、iOS、Android、claude.aiで利用できます。

[Anthropicが紹介した事例](https://claude.com/resources/articles/claude-duet)では、Duetがカレンダーで見込み顧客との通話予定を見つけ、事前資料を準備しました。さらに、直後のフライト予定と照合して、通話の日時を変更するよう提案しました。公表された経緯から確認できるのは提案までです。参加者への変更通知やカレンダーの更新までは確認できません。

Duetは接続済みアカウントを数時間おきに確認します。チェックの頻度を上げると、Claudeのほかの機能と共有している利用上限に早く達するためです。どのような情報をどの程度の頻度で知らせてほしいかも指示できます。

メールの送信や購入などの重要な操作については、事前にユーザーに確認する設計です。ただし、ユーザーがスケジュールしたタスクを実行する場合など、毎回確認を求めるとは限りません。例えば、請求漏れを定期的に検出してほしい場合、下書きの作成までを依頼するのか、宛先と内容を確認した後の送信まで依頼するのかで、指示の範囲が変わります。

## 9月の発表から12月までの提供条件

年末時点の製品ページには、初回発表後の提供範囲の変更が追記されています。とくにEnterpriseでのdotsの既定値は、9月と12月で変わりました。

| 製品 | 初回発表 | 12月の変更 |
|---|---|---|
| dots | [9月29日](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)に対象地域の18歳以上のPro、Business Premiumユーザーへ順次展開。Enterpriseのベータ版は既定で無効 | [12月14日](https://openai.com/index/introducing-dots/)にPlus、Pro、全Businessプランで世界展開。欧州経済領域、英国、スイスを含む。Enterpriseでは既定で有効 |
| Claude Duet | [10月21日](https://claude.com/ja/resources/articles/claude-duet)に独立アプリのリサーチプレビューを開始 | [12月10日](https://claude.com/resources/articles/claude-duet)にリサーチプレビューを終了。対応国のPro、Max、Ultra、Teamで順番待ちなしで利用可能 |

実際に委任できる操作を判断するには、プランに加えて、ワークスペースの設定、接続したアプリ、アカウントのアクセス権、実行するタスクの指示を確認します。

## ChatGPTとClaude Codeの月別アップデート24件

2026年の[ChatGPTリリースノート](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)と[Claude Code変更履歴](https://code.claude.com/docs/en/changelog)から、実行環境、コンテキストの参照、タスクの検証に関わる更新を各月1件ずつ選びました。日付は各社の英語版への掲載日です。各アカウントへの反映日は異なる場合があります。

| 月 | ChatGPT | Claude Code |
|---|---|---|
| 1月 | 15日　Plus、Proでチャット履歴の参照精度を改善。履歴参照が有効な場合、回答に使った会話を出典から開ける | 7日　[2.1.0](https://code.claude.com/docs/en/changelog#2-1-0)で個人用とプロジェクト用のスキルのホットリロードに対応 |
| 2月 | 10日　Deep Researchで対象サイトを指定し、実行前に調査計画を編集できるように。Plus、Proから展開 | 5日　[2.1.32](https://code.claude.com/docs/en/changelog#2-1-32)でagent teamsを試験公開。タスクリストを共有し、チームメイトが直接通信 |
| 3月 | 23日　File Libraryで保存したファイルを別のチャットで再利用。一時チャットへのアップロードは対象外 | 7日　[2.1.71](https://code.claude.com/docs/en/changelog#2-1-71)で `/loop` を追加。セッション内でプロンプトを定期実行 |
| 4月 | 21日　ChatGPT Images 2.0を全プランに提供。有料プランでThinkingまたはProを選ぶと画像生成前に構図などを推論 | 14日　[2.1.108](https://code.claude.com/docs/en/changelog#2-1-108)で離席後のセッション要約を追加。`/recap` でも実行可能 |
| 5月 | 5日　ChatGPT for Excel and Google Sheetsを世界展開。アドインやアドオンから数式の解析やシートの更新を依頼 | 11日　[2.1.139](https://code.claude.com/docs/en/changelog#2-1-139)で `/goal` を追加。指定した完了条件に向けて複数ターンにわたり処理を継続 |
| 6月 | 17日　Scheduled tasksの管理機能を拡張。監視対象に報告すべき変更があったときだけ通知可能 | 24日　[2.1.191](https://code.claude.com/docs/en/changelog#2-1-191)で `/clear` 前の会話を `/rewind` から再開可能に |
| 7月 | 9日　ChatGPT Workが接続済みアプリとファイルを横断し、報告書やスライドを生成 | 1日　[2.1.198](https://code.claude.com/docs/en/changelog#2-1-198)でサブエージェントのバックグラウンド実行を既定に変更 |
| 8月 | 25日　Plus、ProのWorkで一部サイトの認証後にブラウザ操作を継続。決済などの確定時は本人の承認が必要 | 25日　[2.1.243](https://code.claude.com/docs/en/changelog#2-1-243)の `/usage` にループ別の実行回数とトークン使用量を追加 |
| 9月 | 29日　dotsを発表。個々のdotが専用のクラウドコンピューターで会話の合間にもタスクを継続 | 3日　[2.1.260](https://code.claude.com/docs/en/changelog#2-1-260)で全画面モードの `/diff` から会話の横に未コミットの差分を表示 |
| 10月 | 7日　ChatにGPT-6とIntelligent UIを導入。回答内のグラフなどを操作可能に。Pro推論は対象外 | 1日　[2.1.287](https://code.claude.com/docs/en/changelog#2-1-287)でClaude Modsを導入。組み込みのYou should knowを有効にすると別のエージェントが見落としを指摘 |
| 11月 | 20日　ChatGPT Spaceを18歳以上のPlusユーザーに順次拡大。権限を持つメンバーとページやスライドを共同編集 | 30日　[2.1.333](https://code.claude.com/docs/en/changelog#2-1-333)でローカルの `/code-review` がデフォルトブランチ直下の `REVIEW.md` を参照 |
| 12月 | 14日　ChatとWorkのタブ統合を開始。クラウド上のファイル操作と内蔵ブラウザの利用にはMedium以上の推論レベルが必要 | 7日　[2.1.339](https://code.claude.com/docs/en/changelog#2-1-339)でRemote ControlにView live outputを追加。実行中のコマンド出力を確認可能に |

## Claude Codeでの継続実行と検証

デプロイ状況を定期的に確認する場合、3月の更新時点では、Claude Codeのセッション内で次のように指定できました。

```text
/loop 5m デプロイのステータスを確認
```

ここで指定したのは5分という実行間隔です。8月に追加された `/usage` のLoops欄では、ループごとに実行回数、総トークン数、1回あたりのトークン数、最終実行時刻を確認できます。仮に3回で計3,600トークンを使った場合、平均は1回あたり1,200トークンです。この数値は計算例です。

同じプロジェクトで「単体テストと統合テストのすべてが成功するまで修正を続ける」と指示したい場合、5月の `/goal` で指定するのは完了条件です。条件を設定しても達成は保証されません。実行したテストの一覧、終了コード、最終集計を確認し、`/diff` で修正範囲を照合します。

複数のエージェントにテストを分担させる場合は、結果の受け渡し方も変わります。[Anthropicの構成図](https://code.claude.com/docs/ja/agent-teams)では、サブエージェントはメインエージェントに結果を返します。agent teamsでは各チームメイトが独立したコンテキストウィンドウを持ち、共有タスクリストを参照しながら互いに直接通信できます。例えば、APIの実装担当がレスポンスの仕様変更をテスト担当に伝え、その場でテストケースの前提を確認できます。

デプロイを監視する例では、開発者が確認する対象と実行間隔を先に決めています。Duetがフライト予定に気づいた事例では、通話の資料を準備する過程で、エージェント自身が日程を再検討する必要性に気づきました。

## 動画冒頭の9秒に使ったSoundの効果音

同じ赤いボタンを押す映像に、最初は無音、次にシャッター音、電子音、金属ロックの音を合わせました。最後の押下から機体に切り替わり、動力の上昇音と噴射音が続きます。5音とも、Codexの**Sound**に個別のテキストプロンプトを入力して生成した音源です。

OpenAIは12月23日に[Sound System Card](https://deploymentsafety.openai.com/sound)を公開し、翌日に[開発者向けの公式X](https://x.com/OpenAIDevs/status/2135893530501685493)で音声生成の改善を告知しました。[提供条件](https://help.openai.com/en/articles/20001764-generating-sound-in-chatgpt-and-codex)は有料プランのWeb版とデスクトップ版です。ChatGPTではWorkで高い推論設定を使います。12月末時点でInstantとAPIは非対応です。

### 指定した発音時刻と実際の波形

シャッターの発音は0.18秒と指定しました。ところが、生成した原音の波形を測ると、最初の発音は約0.627秒でした。このまま指定値を使うと、24fpsの映像では押下から約11フレーム遅れてシャッターが鳴ります。

そこで、48kHz、16bit、ステレオの各原音について、左右いずれかのチャンネルの絶対振幅がその音源のピーク振幅の5%に初めて達した位置を**オンセット**として測定しました。動画ではその位置を押下や点火のフレームに合わせています。小さな音から始まる素材では聴感上の発音位置と差が出るため、この閾値は今回の編集で使った基準です。

| 効果音 | 生成時の指定 | 原音のオンセット | 動画での同期位置 |
|---|---|---:|---:|
| シャッター | 0.18秒で作動 | 0.626708秒 | 1.417秒 |
| 電子音 | 0.15秒の無音後に1音 | 0.000042秒 | 2.417秒 |
| 金属ロック | 約0.15秒で作動 | 0.979917秒 | 3.417秒 |
| 動力の上昇音 | 冒頭から上昇し、2秒でピーク | 0.242333秒 | 4.000秒 |
| 点火と噴射 | 0.12秒で点火 | 0.053792秒 | 5.583秒 |

例えば噴射音は、原音の約0.054秒で点火し、最大振幅に達するのは約0.479秒です。最大振幅を機体の点火フレームに合わせると、音が約0.43秒先行します。映像との同期、トリミング、ゲイン調整、フェードは音源の生成後に編集で行いました。

## 5音の生成に使ったプロンプト原文

Soundには、効果音ごとに次の英文と素材の長さを指定しました。音源を分けると、金属ロックの余韻と動力音の立ち上がりを個別に調整できます。

### 機械式カメラのシャッター（1.8秒）

> Isolated mechanical camera shutter, a single photograph taken. At 0.18 s, one instantly recognizable close-up camera ka-CHAK: a crisp metal mirror flips up, the tightly sprung shutter curtain zips and closes with a second short dry click in rapid succession. Detailed, bright and tactile, contained within a quarter of a second, followed by clean quiet. Dry studio foley with silent lead-in, no flash whine, no voices, no music.

### ゲームの決定音（1.6秒）

> One completely original retro video game interface confirmation beep, an isolated playful electronic blip. After 0.15 s of silence, one single bright rounded square-wave chirp, almost instant attack with a very brief smooth upward pitch bend and a crisp quick cutoff. A satisfying little digital peep lasting about 0.18 seconds, then absolute silence. Just one sound effect, no tune or sequence, no music, no voices, no ambience.

### 金属ロック（2秒）

> One heavy mechanical latching switch on a spacecraft control panel. After a short silent lead-in at about 0.15 s a firm metallic clack locks into place with a low chunky clunk, then a very short spring shudder. One decisive solid tactile ka-CHUNK. The bright latch snap and rich low midrange thunk are simultaneous and easy to hear on a small phone speaker. Intimate, dry and very crisp. No motor or power-up, no electronics, no surrounding noise, no music or speech.

### 動力の上昇音（3秒）

> An original science-fiction spaceship energy capacitor charging, one continuous upward sweep. A small low electric turbine whir starts immediately, swirling air and a focused plasma whine steadily accelerate and rise higher and louder, reach their absolute peak at two seconds and suddenly cut to silence. Precise stereo detail, tactile and urgent, concentrated midrange, little flecks of electrical crackle. No impact, no engine ignition, no beat or music, no voices.

### 点火と噴射（5.5秒）

> Cinematic spaceship thrusters firing at close range. From stillness an immediate sharply defined heavy ignition at 0.12 s that opens into one massive sustained roaring rocket jet, hot turbulent air tearing past with crisp crackle riding a thunderous deep low-mid rumble. Enormous thrust is clear even on small speakers. The engine accelerates away into the distance, broad stereo air rush and a smooth fading tail vanishing by 5.5 s. No countdown or lead-up, no extra impacts, no music, no speech.

## 操作を承認するタイミング

動画の最後には、同じボタンを押す前に通知音が鳴り、承認を求める表示が出ます。これは動画用の演出です。

実際の請求業務なら、請求漏れの候補を抽出する段階で、参照する契約書と請求履歴を決めます。外部に送信する前には、取引先、金額、宛先、添付ファイルを照合し、誰が送信を承認するかを決めます。通話の予定変更なら、候補日時を提示した段階で一度止め、参加者に変更を通知するかを本人が判断できます。

人が次の指示を出す前にエージェントが提案できるようになると、依頼時に決めておきたいことが一つ増えます。提案を受けた後、どの操作で自分の確認を挟むかです。

公式資料の確認日と効果音の計測日は2026年12月31日です。請求書と通話の事例は両社の公表内容に基づきます。効果音の数値は今回使用した5音の実測値で、ほかの生成結果の精度を示すものではありません。
