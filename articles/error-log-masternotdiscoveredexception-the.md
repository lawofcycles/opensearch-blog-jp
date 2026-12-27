---
title: "[翻訳] エラーログ: MasterNotDiscoveredException (リーダーを見失ったクラスタ)"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "troubleshooting"]
publication_name: "opensearch"
published: true
published_at: 2025-11-19
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/error-logs/error-log-masternotdiscoveredexception-the-clusters-lost-leader/

**エラーログ:** ノードがクラスタに参加しようとしているときや再接続しようとしているときに、ノードのログによく出力されます。

```
[WARN ][o.o.c.c.ClusterFormationFailureHelper] [your-node-name] master not discovered yet, this node has not previously joined a bootstrapped cluster, and this node must discover master-eligible nodes {your-master-node-names-or-IPs} to form a new cluster or join a running cluster; discovery will continue using [...]
```

単に次のように出力されることもあります。

```
[ERROR][o.o.c.c.ClusterFormationFailureHelper] [your-node-name] no master-eligible nodes found in the list of seeds
```

## なぜ発生するのか

`MasterNotDiscoveredException` は、クラスタ内のノードが、選出されたクラスタマネージャーノードを所定のタイムアウト時間内に見つけられない、または接続できないときに発生します。クラスタマネージャーノードは、シャードの割り当て、インデックスの作成、ノードの管理を含むクラスタの状態の管理を担っているので、この問題は深刻です。クラスタマネージャーがいなければクラスタは正しく動作せず、個々のノードがクラスタに参加できないこともあります。

主な原因は次のとおりです。

- **`discovery.seed_hosts` の誤り:** マスター候補ノードが互いを見つけるために使う、`opensearch.yml` 内の IP アドレスまたはホスト名のリストが間違っているか、不足しています。
- **ネットワーク接続の問題:** ファイアウォール、セキュリティグループ、ネットワークのルーティングの問題によって、ノード同士がディスカバリー用のポート (デフォルトでは通常 9300) で通信できなくなっています。
- **クラスタマネージャーノードの障害:** 現在のクラスタマネージャーノード、またはクラスタマネージャー候補ノードのすべてがクラッシュしているか、到達できないか、過負荷になっています。
- **スプリットブレイン:** 最近の OpenSearch ではあまり起きませんが、設定が不適切だと「スプリットブレイン」が発生することがあります。これは複数のノードがそれぞれ自分をクラスタマネージャーだと認識する状態で、クラスタが不安定になります。通常は `cluster.initial_master_nodes` と `discovery.seed_hosts` を正しく設定すれば防げます。
- **DNS の名前解決の問題:** `discovery.seed_hosts` にホスト名を指定している場合、DNS に問題があると名前を解決できません。

## ベストプラクティス

- **`discovery.seed_hosts` を確認する:** すべてのクラスタマネージャー候補ノードの `opensearch.yml` に、ほかのすべてのクラスタマネージャー候補ノードの IP アドレス (または名前解決できるホスト名) が記載されていることを確認します。
- **ネットワーク接続を確認する:** `ping`、`telnet` (ポート 9300)、`netcat` などのツールを使って、ノード同士がディスカバリー用のポートで互いに到達できることを確認します。送信側と受信側の両方で、ファイアウォールのルール (`iptables` やセキュリティグループなど) を確認します。
- **`cluster.initial_master_nodes` をそろえる:** クラスタを最初にブートストラップするときは、すべてのクラスタマネージャー候補ノードに、まったく同じ初期クラスタマネージャーノードのリストを設定します。クラスタが形成された後は、この設定は無視されます。
- **クラスタマネージャーノードの状態を監視する:** マスター候補ノードの状態とリソース使用率を継続的に確認します。
- **ログを確認する:** すべてのマスター候補ノードと、エラーを出力しているノードのログを確認し、状況を把握する手がかりになる関連メッセージがないか調べます。

## ほかにできること

OpenSearch クラスタがリーダーを見つけられずに困っている場合は、`MasterNotDiscoveredException` で運用を止めたままにせず、OpenSearch コミュニティフォーラムに参加して相談してください。**help@opensearchsoftwarefoundation.org** に直接問い合わせてサポートを受けることもできます。クラスタを正常な状態に戻すお手伝いをします。
