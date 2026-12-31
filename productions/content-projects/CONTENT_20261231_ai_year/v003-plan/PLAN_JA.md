# 2026年のChatGPTとClaude Code　横長 v003 の構成案

2026年12月31日。目標は4分30秒。現行の [v002](../v002/EDITING_REVIEW_JA.md) の24項目と既存の冬服の二人を引き継ぎ、音から始め、二人の存在を振り返り、AIが次の依頼を待たずに仕事を進めるようになった経緯を描く。これは構成案で、承認済みの本編・実行記録・公開原稿ではない。[出典台帳](sources.json) ／ [再現手順](ARCHITECTURE.md) ／ [処理図](ARCHITECTURE_DIAGRAM.md) ／ [案件の記録](../RESUME_AND_KNOWHOW_JA.md)

## 00:00–00:27　同じボタンで何が変わるか

- 00:00　まだ声もBGMも流さず、同じ赤いボタンの動きを無音、シャッター、電子音の順に再生。横位置と押下フレームを合わせる。
- 00:03　押し込んだ瞬間に金属ロック。動力の上昇に合わせて機体へカットし、点火の瞬間に噴射。残響を利用して画面に実波形を出す。比較部分は等速。5音は[赤いボタンの制作](https://github.com/benriworks/MiniMax-H3/blob/9b0957c373ef62ecdbcf965f878860d61427f011/productions/content-projects/CONTENT_20261231_codex_sound_next/sound/README.md)でCodexのSoundから生成したもの。先頭の無音長は原音ごとに異なるため、最初の発音を動作に合わせる。
- 00:09　男性「今の５つの効果音、Codexに文章で指示して作ったんだ。」画面に[実際の指示](https://github.com/benriworks/MiniMax-H3/blob/9b0957c373ef62ecdbcf965f878860d61427f011/productions/content-projects/CONTENT_20261231_codex_sound_next/sound/sound-prompts.json)の要約「鋭い点火音から低い噴射音へ」。音の生成は[12月23日の発表](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)を表示。[翌日のX原投稿](https://x.com/OpenAIDevs/status/2135893530501685493)から「We’ve improved sound generation in ChatGPT and Codex.」を引用。波形と大きな文字を見せ、原文は画面端に詰め込まない。
- 00:13　女性「今年のAIの進化には、感謝したいね。」ここから既存のBGMを低く入れる。
- 00:16　男性「開発を支えた各社のエンジニアの皆さん、本当にありがとうございます。」
- 00:21　女性「今私たちがここにいるのも、AIのおかげかもしれないね」
- 00:27　二人の表情を一拍残し、1月の参照元の図へ。月別の製品名と機能名は v002 の表記を継承する。

## 00:27–04:12　月ごとに両製品を比較

開始時刻は秒単位の目標。1〜11月末の各0.5秒を次の月への移行に含める。視聴者の行動や開発作業が変わったことを画面で示せる機能に時間を配分する。利用率・人気・性能の順位は示さない。提供日・対象・条件は[月別台帳](../sources.json)に従う。

| 開始 | 扱い | ChatGPT | Claude Code | 画面と強調 |
|---|---|---|---|---|
| 00:27 | 1月・要点 | [メモリの参照精度](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)　出典から過去の会話を開く | [スキルのホットリロード](https://code.claude.com/docs/en/changelog#2-1-0)　再起動せず変更を反映 | 回答から参照元へ戻る矢印を出し、更新したSKILL.mdのパスに切り替える。 |
| 00:39 | 2月・重点 | [Deep Research](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)　対象サイトと調査計画を指定 | [agent teams の試験公開](https://code.claude.com/docs/en/changelog#2-1-32)　チームメイトが直接通信 | サブエージェントとの違いを、共有タスクリストと通信経路で示す。 |
| 00:58 | 3月・要点 | [File Library](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)　別のチャットでファイルを再利用 | [/loop](https://code.claude.com/docs/en/changelog#2-1-71)　プロンプトをセッション内で反復 | デプロイ状況を５分ごとに確認する例を、５月と８月にも使用。 |
| 01:11 | 4月・要点 | [ChatGPT Images 2.0](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)　推論付きの画像生成で構図を検討 | [/recap](https://code.claude.com/docs/en/changelog#2-1-108)　直前の作業内容を要約 | Thinking または Pro の条件を画面に残し、要約は完了・未完で分ける。 |
| 01:23 | 5月・重点 | [スプレッドシート連携](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)　Excel・Google Sheetsで世界展開 | [/goal](https://code.claude.com/docs/en/changelog#2-1-139)　完了条件を指定して処理を継続 | /loop は５分間隔。/goal は全テスト成功が条件。達成は保証されない。 |
| 01:43 | 6月・要点 | [Scheduled tasks](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)　指定した変更を検知したら通知 | [/rewind](https://code.claude.com/docs/en/changelog#2-1-191)　/clear 前の会話を再開 | 会話の再開と外部システムの復元を区別。次の月へ通知の波形をつなぐ。 |
| 01:55 | 7月・重点 | [ChatGPT Work](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)　連携先を横断し、資料を生成 | [サブエージェント](https://code.claude.com/docs/en/changelog#2-1-198)　バックグラウンド実行が既定に | 処理を継続するメインエージェントへ、完了通知が戻る瞬間を拡大。 |
| 02:15 | 8月・要点 | [Work のブラウザー](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)　一部サイトで認証後の操作に対応 | [/usage](https://code.claude.com/docs/en/changelog#2-1-243)　ループ別のトークン消費量を表示 | 本人の認証と重要操作の承認を分ける。３月の実行例から１回の消費量を算出。 |
| 02:28 | 9月・転機 | [dots](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)　専用クラウドでタスクを継続 | [/diff](https://code.claude.com/docs/en/changelog#2-1-260)　全画面モードで差分を並べて表示 | チャットを閉じても処理は続く。請求漏れの発見から承認・送信までを追う。 |
| 03:01 | 10月・転機 | [GPT-6 と Intelligent UI](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)　対話中にUIコンポーネントを表示 | [Claude Mods](https://code.claude.com/docs/en/changelog#2-1-287)　You should know が見落としを指摘 | 別アプリのClaude Duetを追加。予定の時間が近すぎると気づく場面を描く。 |
| 03:38 | 11月・要点 | [ChatGPT Space](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)　18歳以上のPlusに順次拡大 | [REVIEW.md](https://code.claude.com/docs/en/changelog#2-1-333)　/code-review が規約を参照 | 共同編集と、デフォルトブランチのルートに置くレビュー規約を見せる。 |
| 03:50 | 12月・重点 | [Chat と Work のタブ統合](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)　Medium以上でクラウド編集 | [Remote Control](https://code.claude.com/docs/en/changelog#2-1-339)　実行中のコマンド出力を確認 | 10日、Duetが研究プレビューを終了。14日、dotsの提供範囲が世界に拡大。 |

## 02:28–03:38　アシスタントの転機を描く70秒

- 02:28–02:33　女性「じゃあ、ここでチャットを閉じたら？」。画面を閉じる。カーソルは消えるが進捗の点だけが動く。これは演出で、端末の操作記録として見せない。
- 02:33–02:54　[OpenAIの9月29日発表](https://openai.com/index/introducing-dots/)のヘッダーと[Xの原文](https://x.com/OpenAI/status/2104984504133918973)「always-on agents」を引用。dot専用のクラウドコンピューター、出版社への請求漏れの発見、請求書作成、本人承認後の送信を順に示す。公表されたテスターの事例。バックグラウンドでの先回り調査は読み取り専用で、実行権限・個別ルール・安全上の制約を別に示す。
- 02:54–03:01　Claude Codeの /diff で未コミットの差分を拡大し、最後の0.5秒で10月へ。
- 03:01–03:13　GPT-6 と Intelligent UI の操作例を提示。Claude Mods と組み込みの You should know による見落としの指摘から、別アプリへ話題を移す。
- 03:13–03:30　[Anthropicの10月21日発表](https://claude.com/resources/articles/claude-duet)と[Xの原文](https://x.com/claudeai/status/2112984664256241837)「a proactive agent」を引用。Claude Duetは独立したアプリ。通話資料を準備中、直後のフライト予定に気づき、日程変更を本人に提案した公表事例を描く。接続先は数時間おきに確認。重要操作は事前確認する設計だが、予定された処理などは都度承認にならない場合もある。
- 03:30–03:38　男性「どちらも、人が次の指示を出す前に、必要なことを見つけている。」女性「どのアプリを接続するか。どの操作で承認を求めるか。そこも重要だね。」前述の2例を並べる。「アシスタントの転機」は制作者の評価。公式の事実と解説者の解釈を分ける。
- 03:50以降、12月の本編で再度取り上げる。10日のClaude Duet研究プレビュー終了は対応地域のPro・Max・Ultra・Teamが対象。14日にdotsはPlus・Pro・全Businessプランへ世界展開、Enterpriseで既定有効。各製品の発表ページの追記と初出の年月日を分ける。

## 04:12–04:30　最初のボタンに戻る

男性「最初は、押すたびに音が変わった。」女性「今は私たちが押す前に、AIのほうから知らせてくれるようになったね。」押す直前に電子音。今度は「確認をお願いします」と表示。二人が顔を見合わせて承認し、クリックで暗転。通知は演出用の作例。

## 文字と音、月の切り替え

- フルHD・24fps、見出し88px・字幕68pxを目標とし、2行まで。固有名詞・コマンドの分断を避け、実フォント幅を点検。1.2倍はピッチを保つ声の目標であり、感謝の間、BGM、実演音、画面の保持まで加速しない。
- 各月の最後の12フレームをアイキャッチに使う。合計132フレーム、5.5秒。1〜4フレームで直前の図が動き、5〜8で月の数字を形成、9〜12で定位置に移動し、新しい月の冒頭にも残す。2月は交差する通信経路、3月は移動するファイル、4月はポスターの枠、5月は下線、6月は通知の波形、7月は2本の進捗バー、8月はトークン集計の数字、9月は画面外へ進む点、10月は分岐する線、11月は共同編集のカーソル、12月は合流するタブ。電子音は短く、次の台詞に被せない。
- ロゴは各社の公式ページのヘッダーと見出しの中に残し、発行元・公開日・出典を表示する案。単独の番組ロゴにはしない。原投稿は公式oEmbedで発行元と短い原文を照合済み。添付の映像・音声を借用せず、[効果音の使い方](https://help.openai.com/en/articles/20001764-generating-sound-in-chatgpt-and-codex)・[公式技術記事](https://developers.openai.com/blog/how-to-make-your-3d-worlds-sound-better)も参照。撮影と引用範囲の最終確認は本編制作時に行う。
- 記事は[既存の技術解説](../v002/article-v002.md)を基に、Soundの依頼と実音、2社の事例、承認の範囲と提供条件を補う案。新しい動画・音声・記事の公開はこの工程に含まない。
