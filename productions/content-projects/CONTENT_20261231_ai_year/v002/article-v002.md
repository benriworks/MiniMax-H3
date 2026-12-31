# 2026年のChatGPTとClaude Code　エージェントの実行環境・並行処理・レビューはどう変わったか

2026年、ChatGPTは、過去のチャットやファイルを参照する機能を拡張し、年末には同じ会話からクラウド上のファイル編集やブラウザ操作を実行できるようになりました。Claude Codeでは、複数セッションを協調させる **agent teams** が登場し、サブエージェントのバックグラウンド実行が標準になりました。さらに、実行中の差分やトークン使用量を確認し、リポジトリ単位でレビュー規則を適用できるようになりました。

両製品の違いは、**どのコンテキストを参照するか、どこでタスクを実行するか、何を根拠に結果を検証するか**に表れます。公式の更新履歴から各月につき両製品で1件ずつ、計24件を取り上げます。日付は英語版の掲載日で、対象プランや設定は発表時点のものです。

## 1〜3月　コンテキストの再利用とタスクの分割

### 1月　チャット履歴の参照とスキルのホットリロード

[ChatGPT（1月15日）](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)は、メモリ設定で「チャット履歴を参照」を有効にしたPlusとProで、過去の会話から特定の情報を検索する精度を改善しました。回答の生成に使用したチャットを出典として表示し、参照元の発言と前後のコンテキストを確認できます。

[Claude Code 2.1.0（1月7日）](https://code.claude.com/docs/en/changelog#2-1-0)は、スキルのホットリロードに対応しました。個人用の `~/.claude/skills/` とプロジェクト用の `.claude/skills/` に作成・変更したスキルを、セッションを再起動せずに利用できます。チームで共有する手順と個人設定を、スキルの配置先で分けられます。

### 2月　Deep Researchの調査計画とagent teams

[ChatGPT（2月10日）](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)では、Deep Researchの参照先に特定のWebサイトや接続済みアプリを指定し、実行前に調査計画を編集できるようになりました。実行中も進捗を確認しながら調査方針を変更できます。PlusとProから順次展開されました。

[Claude Code 2.1.32（2月5日）](https://code.claude.com/docs/en/changelog#2-1-32)は、agent teamsをリサーチプレビューとして導入しました。チームリードがタスクを割り当て、各チームメイトは独立したコンテキストウィンドウを持つセッションで実行します。共有タスクリストとチームメイト間の直接通信を使って依存関係を調整できます。当初は環境変数 `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` の設定が必要でした。

### 3月　File Libraryとセッション内の定期実行

[ChatGPT（3月23日）](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)にFile Libraryが加わりました。アップロードしたファイルとChatGPTが生成したファイルを自動保存し、別のチャットから検索・再利用できます。リリース時の一覧表示はWeb版が対象で、一時チャットへのアップロードは保存対象外です。1月の更新が扱った会話履歴に加え、ファイル自体を参照先に指定できます。

[Claude Code 2.1.71（3月7日）](https://code.claude.com/docs/en/changelog#2-1-71)は、プロンプトやスラッシュコマンドを一定間隔で実行する `/loop` を追加しました。例えば `/loop 5m デプロイのステータスを確認` は、そのセッション内で5分ごとにステータスを確認する指定です。ループ単位での使用量の計測は8月に追加されました。

## 4〜6月　推論、完了条件、セッションの再開

### 4月　ChatGPT Images 2.0とセッション要約

[ChatGPT（4月21日）](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)は画像生成モデルChatGPT Images 2.0を全プランに提供しました。有料プランでThinkingまたはProを選択した場合は、画像を生成する前に構成や表現を検討する推論機能も利用できました。

[Claude Code 2.1.108（4月14日）](https://code.claude.com/docs/en/changelog#2-1-108)は、セッションに戻った際に作業の経緯を要約する機能を追加しました。`/config` で設定でき、`/recap` で手動でも呼び出せます。テレメトリを無効にした環境では、当時の変更履歴に環境変数 `CLAUDE_CODE_ENABLE_AWAY_SUMMARY` による有効化の案内があります。

### 5月　スプレッドシート内の編集とゴール駆動の実行

[ChatGPT for Excel and Google Sheets（5月5日）](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)がグローバルに展開されました。各アプリのアドインまたはアドオンをインストールしてサインインすると、サイドバーから数式の生成・解析や複数シートの更新を依頼できます。生成した数式の参照範囲や、更新前後の計算結果はユーザーが検証します。

[Claude Code 2.1.139（5月11日）](https://code.claude.com/docs/en/changelog#2-1-139)は `/goal` を導入しました。例えば「単体テストと統合テストがすべて成功すること」を完了条件として指定すると、Claude Codeは複数ターンにわたって実装と検証を継続します。対話モード、非対話モードの `-p`、Remote Controlに対応しました。テスト対象の妥当性や最終的な成否は、実行したコマンドとテスト結果で判断します。

### 6月　Scheduled tasksの管理と会話履歴の復元

[ChatGPT（6月17日）](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)は既存のScheduled tasksを拡張しました。サイドバーのScheduledページから、次回実行日時の確認、一時停止、再開、編集、削除が可能になりました。監視タスクはWebや接続済みアプリの変更を検出し、報告対象の変更がある場合にだけ通知できます。当時の実行頻度は最大1時間に1回です。

[Claude Code 2.1.191（6月24日）](https://code.claude.com/docs/en/changelog#2-1-191)は、`/clear` の実行前の会話を `/rewind` で再開できるようにしました。復元対象を判断するときは、会話履歴と外部システムの状態を区別します。デプロイ済みのバージョンを戻す場合は、デプロイ先で別途ロールバックが必要です。

## 7〜9月　バックグラウンド実行とクラウド環境

### 7月　ChatGPT Workとサブエージェントの非同期実行

[ChatGPT Work（7月9日）](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)は、接続済みアプリとファイルを横断して情報を収集・分析し、文書やスプレッドシート、プレゼンテーションを生成するエージェントです。ユーザーは進捗を確認し、指示の変更や重要な操作の承認を行えます。EnterpriseとEduでのプレビューは初期設定で無効でした。

[Claude Code 2.1.198（7月1日）](https://code.claude.com/docs/en/changelog#2-1-198)では、段階的に導入していたサブエージェントのバックグラウンド実行が既定になりました。メインエージェントは処理を継続し、サブエージェントの完了通知を受け取ります。

[Anthropicのアーキテクチャ比較](https://code.claude.com/docs/en/agent-teams)では、両方式の違いがエージェント間の通信経路に表れています。独立した調査結果をメインエージェントに集約する用途にはサブエージェントが適しています。複数のセッションが仮説を相互に検証し、調査結果を直接交換する場合はagent teamsが候補になります。後者ではセッションごとにコンテキストが必要で、トークン消費量と調整コストが増えます。

### 8月　認証済みブラウザセッションとループ単位の使用量

[ChatGPT Work（8月25日）](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)は、サインインが必要な一部のWebサイトで、ユーザーの認証後にブラウザ操作を継続できるようになりました。対象はPlusとProのWeb・モバイル版です。認証済みのセッションを利用していても、決済の確定など重要な操作にはユーザーの承認が必要です。

[Claude Code 2.1.243（8月25日）](https://code.claude.com/docs/en/changelog#2-1-243)では、`/usage` にLoopsの内訳が加わりました。`/loop` ごとに実行回数、総トークン数、1回あたりのトークン数、最終実行時刻を確認できます。定期実行のトークン消費が増えた場合、呼び出し頻度と1回あたりの処理量を分けて調べられます。

### 9月　常時稼働型エージェントと未コミット差分

[ChatGPT（9月29日）](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)は、GPT-6 Astraを搭載した常時稼働型エージェント **dots** を発表しました。個々のdotには専用のクラウドコンピューターがあり、ユーザーが指定した目標、接続先、権限の範囲で会話の合間にもタスクを継続します。初期展開は対象地域の18歳以上のProおよびBusiness Premiumユーザー向けで、Enterpriseは初期設定で無効のベータでした。

[Claude Code 2.1.260（9月3日）](https://code.claude.com/docs/en/changelog#2-1-260)では、全画面モードで会話の横に差分パネルを表示できるようになりました。`/diff` で表示を切り替えると、Claude Codeの編集に伴って変化する未コミットの差分を追跡できます。

## 10〜12月　インタラクティブUIとコードレビュー

### 10月　Intelligent UIとClaude Mods

[ChatGPT（10月7日）](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)のChatにGPT-6とIntelligent UIが導入されました。質問に応じてテキスト、図、比較表示、操作可能な計算ツールを組み合わせて応答します。Intelligent UIの対象はInstantからExtra Highまでで、GPT-6 Astraを使うPro推論は対象外でした。ここでのProは推論オプションを指し、契約プランのProとは区別されます。

[Claude Code 2.1.287（10月1日）](https://code.claude.com/docs/en/changelog#2-1-287)は、プラグインによる動作のカスタマイズを拡張するClaude Modsを導入しました。組み込みの「You should know」を有効にすると、別のエージェントが利用者やClaudeの見落としを指摘します。初期版はAnthropicが直接提供するセッションで、テレメトリが有効な場合に利用できました。

### 11月　ChatGPT Spaceの共同編集とリポジトリのレビュー規則

[ChatGPT Space（11月20日）](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)の提供対象が18歳以上のPlusユーザーに拡大しました。Spaceへのアクセス権を持つユーザーを招待してページやスライドを共同編集し、接続済みアプリやツールのデータに基づく自動更新も設定できます。

[Claude Code 2.1.333（11月30日）](https://code.claude.com/docs/en/changelog#2-1-333)では、ローカルの `/code-review` がリポジトリの `REVIEW.md` に従ってレビューを実行するようになりました。このバージョンで参照するのは**デフォルトブランチのルートディレクトリ**にあるファイルです。作業ブランチに追加したレビュー規則を検証するときは、実際に参照されるブランチとファイルのバージョンを確認します。

### 12月　ChatとWorkの統合、Remote Controlのライブ出力

[ChatGPT（12月14日）](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)ではChatとWorkのタブ統合が始まりました。単一の会話で、質問からファイルの作成・編集やブラウザ操作へ移行できます。クラウド上のファイル操作と内蔵ブラウザの利用にはMedium以上の推論レベルが必要です。Plus、Pro、Businessから順次展開され、Enterpriseでは管理者がアクセス対象を選ぶベータとして始まりました。

[Claude Code 2.1.339（12月7日）](https://code.claude.com/docs/en/changelog#2-1-339)では、Remote Controlのセッションに、実行中のコマンドの出力をリアルタイムで確認する「View live output」が加わりました。テストスイートの実行中に失敗箇所を特定し、終了後に終了コードと最終集計を照合できます。

## 実装や運用で確認する3つの条件

1. **実行の契機と継続範囲**　3月の `/loop` はセッション内の定期実行、5月の `/goal` は完了条件に基づく複数ターンの実行です。時刻や変更の監視にはScheduled tasks、会話をまたぐ継続的な処理にはdotの実行環境と権限を確認します。
2. **コンテキストとアクセス権**　チャット履歴、保存ファイル、接続済みアプリ、認証済みブラウザで参照できる情報は異なります。チームで開発する場合は、結果をメインエージェントに集めるか、セッション間で直接共有するかも設計に含めます。
3. **結果の検証**　トークン消費量は `/usage`、未コミットの変更内容は `/diff`、プロジェクト固有の規則は `REVIEW.md` と `/code-review` で確認します。実行中のログ、テストの終了コード、成果物の差分はそれぞれ別の検証項目です。

2026年12月31日（日本時間）に[OpenAIのChatGPTリリースノート](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)と[AnthropicのClaude Code変更履歴](https://code.claude.com/docs/en/changelog)を確認しました。各項目の掲載日と、個別のアカウントで実際に有効になった日は異なる場合があります。
