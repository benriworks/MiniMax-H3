# 初日の出編の工程図

[設計](ARCHITECTURE.md) ／ [再開履歴](RESUME_AND_KNOWHOW_JA.md)

```mermaid
flowchart TD
  R[国立天文台と気象庁の解説] --> S[脚本と絵コンテ 29秒]
  S --> V[Windowsの日本語音声]
  S --> SE[波・風・散乱の短い音]
  V --> A[PCM 48 kHz]
  SE --> A
  S --> Water[GLSL 海面と太陽 270枚]
  S --> G[地球の断面と大気]
  G --> L[昼と朝の光路・波長別の散乱]
  L --> C[カメラ・字幕と注記を合成]
  Water --> C
  C --> I[可逆FFV1映像 870枚]
  I --> E[H.264 と AAC のMP4]
  A --> E
  E --> Q[全編復号・実画試写・試聴]
  Q --> |初稿の指摘| C
  Q --> |語りと波音| A
  Q --> F[改訂版と確認記録]
  Water --> P[縦のカバー候補]
  R --> M[投稿文面・記事草稿]
  E --> M
  M --> D[ローカル納品]
  P --> D
  F --> D
```
