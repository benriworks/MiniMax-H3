# 2026年のChatGPTとClaude Code　月別の出典と提供条件

対象は横長動画の初版。2026年1〜12月の公式更新から両製品ごとに毎月1件ずつ計24件を選んだ。日付は各社の英語版履歴にある見出しの日付。各ユーザーへの反映日や全更新の網羅を示すものではない。

## 調査の範囲

- 2026年12月31日 06時34分（日本時間）に照合した。協定世界時では12月30日21時34分、米国太平洋標準時では同日13時34分。日付見出しに時刻がないため、掲載日を日本の日付に換算していない。
- [OpenAIの更新履歴](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)は12月23日分まで掲載されていた。各項目のリンク先は同じページで、掲載日と英語見出しを[出典台帳](sources.json)に記録した。
- [Anthropicの更新履歴](https://code.claude.com/docs/en/changelog)は12月24日分の2.1.358まで掲載されていた。採用した12版の本文は、[GitHubにある当時の版](https://github.com/anthropics/claude-code/blob/ff48a07d3757af172f872b73df0d97143f0330d9/CHANGELOG.md)とPC内の変更履歴（2.1.356まで）で、改行と前後の空白を揃えて照合し、12件とも一致した。
- 提供条件は発表時点のもの。個々の契約や端末で使えるか、各機能がどの程度成功するかはこの資料では検証していない。例に挙げた指示は用途の説明に使った。
- [出典台帳](sources.json)のハッシュは照合時の受信データまたは手元のファイルを対象とする。更新されるWebページでは、後日の取得結果が変わることがある。

## 1月から12月までの主な変更

### 1月

**ChatGPT　[過去の会話を出典から開く](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)**（15日）

履歴から細部を探す精度を改善し、回答に使った会話を出典から開けるようになった。Plus・Proで「チャット履歴を参照」が有効な場合。

**Claude Code　[スキルの自動再読み込み](https://code.claude.com/docs/en/changelog#2-1-0)**（7日・v2.1.0）

手順をスキルとして新しく保存したり書き直したりすると、起動し直さずに使えるようになった。個人用またはプロジェクト用の .claude/skills 内が対象。

### 2月

**ChatGPT　[deep research の調査計画](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)**（10日）

調べるサイトを絞り、着手前に調査計画を編集し、途中で方針を変えられるようになった。Plus・Proから順次提供。Free・Goは後日展開の案内。

**Claude Code　[agent teams](https://code.claude.com/docs/en/changelog#2-1-32)**（5日・v2.1.32）

複数のエージェントで仕事を分担し、協力できる仕組みが試験公開された。当時は明示的に有効化する研究プレビュー。多くのトークンを使う。

### 3月

**ChatGPT　[File Library](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)**（23日）

アップロードした資料や作成したファイルを自動保存し、別の会話でも探して使えるようになった。当初の一覧はWeb版。Plus・Pro・Businessから順次提供し、欧州経済領域・スイス・英国は後日。一時チャットのアップロードは対象外。

**Claude Code　[/loop で繰り返し実行](https://code.claude.com/docs/en/changelog#2-1-71)**（7日・v2.1.71）

例えば「5分おきにデプロイ状況を確認」と指定し、同じ指示を一定間隔で実行できるようになった。当時はセッション内での繰り返し。5分は利用例。

### 4月

**ChatGPT　[ChatGPT Images 2.0](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)**（21日）

新しい画像生成モデルを導入。推論を使う場合は、画像を生成する前に構成を検討できる。通常の画像生成は全プラン。推論付きは当時の有料プランでThinkingまたはPro選択時。

**Claude Code　[/recap で経緯を確認](https://code.claude.com/docs/en/changelog#2-1-108)**（14日・v2.1.108）

離席後に戻ったとき、何をしていたか短い要約で振り返れるようになった。/config で設定し、手動でも呼び出せる。テレメトリ無効時の利用には追加設定の案内あり。

### 5月

**ChatGPT　[Excel・Google スプレッドシート](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)**（5日）

表計算アプリのサイドバーから、数式の説明や表の作成・更新を依頼できるようになった。世界向け提供。アドインの導入と対象アカウントでのサインインが必要。Free・Goは利用量に制限。数式や分析結果は要確認。

**Claude Code　[/goal で完了条件を指定](https://code.claude.com/docs/en/changelog#2-1-139)**（11日・v2.1.139）

「すべてのテストが通るまで」などの条件を伝えると、複数回のやり取りにわたって作業を続ける。対話、非対話の -p、Remote Control に対応。条件を設定しても達成は保証されない。

### 6月

**ChatGPT　[Scheduled tasks の管理画面](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)**（17日）

次の実行日時を一覧で確認し、監視対象のサイトや連携先に報告すべき変化があったときだけ通知を受け取れるようになった。Plus・Pro・Business・Enterpriseに順次提供。実行は最大毎時1回。既存タスク機能の更新。

**Claude Code　[/rewind で会話を再開](https://code.claude.com/docs/en/changelog#2-1-191)**（24日・v2.1.191）

/clear を実行する前の会話に戻って続きを始められるようになった。この変更で対象が広がったのは会話の再開。外部で行った操作の復元までは扱わない。

### 7月

**ChatGPT　[ChatGPT Work](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)**（9日）

連携先やファイルを調べ、報告書やスライドの作成まで依頼できる。途中で方針の変更や重要な操作の承認もできる。Web・モバイルではPro・Pro Lite・Enterprise・Eduが先行し、Plus・Businessへ順次拡大。Enterprise・Eduのプレビューは初期設定で無効。

**Claude Code　[サブエージェントの並行作業](https://code.claude.com/docs/en/changelog#2-1-198)**（1日・v2.1.198）

調査などを別のエージェントに任せたまま本体が作業を続け、完了時に知らせを受ける。段階的に導入していたバックグラウンド実行が標準になった。2月のagent teamsとは別の機能。

### 8月

**ChatGPT　[ログインが必要なサイトでの作業](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)**（25日）

対応サイトで利用者がログインした後、Workのブラウザーが作業を続けられるようになった。Plus・ProのWeb・モバイル。対象は一部サイトで、予約確定や支払いなどの前には利用者の確認が必要。

**Claude Code　[/usage に繰り返し処理の内訳](https://code.claude.com/docs/en/changelog#2-1-243)**（25日・v2.1.243）

3月に登場した /loop の実行回数や消費トークン数を、処理ごとに確認できるようになった。回数、総トークン数、1回あたりのトークン数、最終実行の内訳。請求金額を示す機能とは区別。

### 9月

**ChatGPT　[会話の合間にも働く dots](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)**（29日）

目的、連携先、自分で進めてよい範囲を指定すると、dotがクラウド上で作業を続け、結果を利用者に返す。対象地域の18歳以上のPro・Business Premiumへ段階展開。Proの欧州経済領域・スイス・英国は当初対象外。Enterpriseは初期設定で無効のベータ。

**Claude Code　[/diff で変更を横に表示](https://code.claude.com/docs/en/changelog#2-1-260)**（3日・v2.1.260）

会話の隣で、Claudeが編集中のコードの変更箇所を追えるようになった。全画面モードで未コミットの差分を表示。/diff で表示を切り替える。

### 10月

**ChatGPT　[GPT-6 と Intelligent UI](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)**（7日）

チャットの回答に比較図や、数字を入れて試せる計算ツールなどが質問に応じて現れるようになった。Chat向け。Plus・Pro・Business・Enterpriseから順次展開し、Free・Goは翌日からの予定。Pro推論は対象外。Work・Codexのモデルはこの更新では変わらない。

**Claude Code　[Claude Mods と You should know](https://code.claude.com/docs/en/changelog#2-1-287)**（1日・v2.1.287）

組み込みの拡張機能を有効にすると、別のエージェントが利用者やClaudeの見落としを指摘する。当初はAnthropicの直接提供で、テレメトリが有効なセッションに対応。個別に有効化が必要。

### 11月

**ChatGPT　[ChatGPT Space をPlusへ拡大](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)**（20日）

Spaceのページやスライドを共同編集する機能が、Plusでも使えるようになった。18歳以上のPlusへ世界で順次提供。共有先にもSpaceの利用資格と閲覧権限が必要。当時は一般公開リンクなし。

**Claude Code　[REVIEW.md を使ったレビュー](https://code.claude.com/docs/en/changelog#2-1-333)**（30日・v2.1.333）

プロジェクトのレビュー方針を書いたファイルを、ローカルの /code-review が参照するようになった。この版で対象となるのは既定ブランチの最上位にある REVIEW.md。

### 12月

**ChatGPT　[Chat と Work の統合](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)**（14日）

別々のタブを切り替えず、短い質問からファイルの作成まで一つの会話で進められるようになった。Plus・Pro・Businessから順次提供。Enterpriseは管理者が対象を選ぶベータ。クラウド上のファイル操作には中以上の推論が必要。デスクトップのCodexは引き続き別。

**Claude Code　[Remote Control で進捗を確認](https://code.claude.com/docs/en/changelog#2-1-339)**（7日・v2.1.339）

離れた場所からでも、実行中のコマンドの出力をその場で追えるようになった。Remote Control セッションのライブ出力表示が対象。遠隔操作機能自体の初登場日とは異なる。
