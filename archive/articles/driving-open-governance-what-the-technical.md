---
title: "[翻訳] オープンなガバナンスに向けて: Technical Steering Committee のこの 1 年の成果"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "oss", "community"]
publication_name: "opensearch"
published: true
published_at: 2026-09-18
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/driving-open-governance-what-the-technical-steering-committee-accomplished-this-year/

**TL;DR:** OpenSearch の Technical Steering Committee は、投票権をすべてのアクティブなメンテナーに広げ、Security TAG と Search TAG を立ち上げました。また、AI が生成したコードとメンテナーの活動状況に関するポリシーを定め、FIPS 準拠を前進させ (リリース 3.6 が目標)、全リポジトリで SPDX によるライセンススキャンを完了しました。2028 年まで任期を務める新任・再任のメンバー 7 名を迎えました。

追記: 2026 年 10 月の TSC ミーティングで、Andrew Ross が委員長に再選されました。

この 1 年間、OpenSearch の [Technical Steering Committee](https://github.com/opensearch-project/technical-steering) (TSC) は表に出ないところで地道に取り組みを進めてきました。重点を置いたのは、ガバナンスの簡素化、セキュリティ体制の強化、メンテナーへの支援の拡充、そしてコミュニティ全体にとってわかりやすい技術的な道筋づくりです。

## 主な成果

### 選挙の刷新

プロジェクトのガバナンスをより開かれた透明なものにするため、選挙のプロセスを全面的に見直しました。

- **投票者の拡大:** 投票できるのは TSC メンバーだけではなくなりました。プロジェクトのアクティブな **MAINTAINERS** (メンテナー) 全員が投票できます。
- **LFX ツールとの連携:** Linux Foundation の LFX ツールの採用をさらに進め、選挙を円滑かつ確実に運営できるようにしました。

### ガバナンスとコミュニティの健全性の明確化

オープンソースプロジェクトを健全に保つには、明確なガイドラインと、無理なく続けられるメンテナー体制が欠かせません。プロジェクトを円滑に運営するため、TSC は基盤となるポリシーをいくつか定めました。

- **[Contribution Ladder](https://github.com/opensearch-project/technical-steering/blob/main/policies/CONTRIBUTION_LADDER.md):** メンテナーになるまでの手順をより具体的に定めた Contribution Ladder を導入しました。
- **Roll Call プロセス:** メンテナーが活動していないリポジトリに対応するため、正式な Roll Call プロセスを [RESPONSIBILITIES.md](https://github.com/opensearch-project/.github/blob/main/RESPONSIBILITIES.md) に追加しました。1 年間活動のないメンテナーは emeritus (名誉メンテナー) に移ります。
- **AI コードポリシー:** AI が生成したコードのコントリビューションに関する[プロジェクトのポリシー](https://github.com/opensearch-project/.github/blob/main/CONTRIBUTING.md#ai-usage-policy)を、TSC が正式に承認してマージしました。
- **`.github` の管理担当:** ポリシーファイルは TSC、設計テンプレートは Build TAG が管理し、行動規範 (Code of Conduct) の関連ファイルは community リポジトリに集約しました。

### 新たに 2 つの TAG を発足

特定の分野を専門に主導するグループとして、TSC は新しい [Technical Advisory Group](https://github.com/opensearch-project/technical-steering/tree/main/technical-advisory-groups) (TAG) を 2 つ承認し、発足させました。

- **[Security TAG](https://github.com/opensearch-project/technical-steering/tree/main/technical-advisory-groups/security-tag):** プロジェクトのセキュリティ戦略と脆弱性への対応体制について、専門的な指針を示します。
- **[Search TAG](https://github.com/opensearch-project/technical-steering/tree/main/technical-advisory-groups/search-tag):** コアの検索機能から AI ワークフロー、システムのパフォーマンスまで、幅広い範囲を担当します。

### セキュリティ、コンプライアンス、LTS の強化

OpenSearch は世界中で企業の重要なワークロードを支えているため、セキュリティとコンプライアンスは引き続き最優先事項です。

- **Fossology と SPDX によるライセンススキャン:** Linux Foundation の SPDX スキャンの仕組みを評価し、全リポジトリを対象にした包括的なレビューを実施しました。ライセンスの欠落や不一致といった見落とされがちなケースを洗い出し、メンテナーと直接協力して解消を進めています。
- **[Long-Term Support](https://opensearch.org/long-term-support/) (LTS) の戦略:** Linux Foundation の法務部門が最終決定する前に、TSC が LTS のバージョン管理の枠組みについて技術的なレビューを行いました。

### FIPS 準拠の加速

企業や公共部門のユーザーにとって、Federal Information Processing Standards (FIPS) への準拠は欠かせない要件です。

- **FIPS のインデックス認可:** 重要なインデックス認可の RFC について、TSC が議論を主導し、コミュニティからフィードバックを集めました。
- **リリース 3.6 を目標に設定:** この優先事項を実現するため、TSC は[完全な FIPS 準拠](https://opensearch.org/blog/fips-140-3-support-in-opensearch/)の目標を正式に**リリース 3.6** と定め、エンジニアリングチームに実装を急ぐよう求めました。

### 退任メンバーへの感謝

選挙が終わったこの機会に、プロジェクトを前進させるために尽力してくれた TSC の退任メンバーに心から感謝します。

- Bryan Burkholder (Slack/Salesforce)
- Pallavi Priyadarshini (AWS)
- Shubham Gupta (Uber)
- Yakun Li (Bytedance)
- Yupeng Fu (Apple)

彼らの専門知識、貢献、リーダーシップは、これまでの成果に欠かせないものでした。

### 新任・再任メンバーの紹介

Technical Steering Committee は、2028 年まで任期を務める以下のメンバーを迎えます。

- Abdul Muneer Kolarkunnu (NetApp)
- Andrew Ross (AWS): 再任、委員長
- Craig Perkins (AWS)
- Jeff Zemerick (Mountain Fog Inc)
- Karsten Schnitter (SAP): 再任
- Kris Freedain (AWS)
- Philip Chan (Uber)

今後もプロジェクトを築いていくうえで、彼らの経験と視点は重要になります。新任・再任のメンバーは、2027 年まで任期のある以下の現メンバーとともに活動します。

- Amitai Stern (Independent)
- Eric Pugh (OpenSource Connections)
- Jonah Kowall (Spacelift)
- Michael Froh (Apple)
- Mikhail Stepura (Apple)
- Nils Bandener (Eliatra)
- Prudhvi Godithi (AWS)
- Samuel Herman (Oracle)

これからの取り組みに向けて、Technical Steering Committee は引き続きコミュニティ全体と関わりながら、皆さんとともに未来を築いていきます。
