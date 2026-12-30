---
title: "[翻訳] OpenObservability Talks で語る OpenSearch 3.0: AI、オブザーバビリティ、ガバナンス"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "observability", "podcast", "linuxfoundation"]
publication_name: "opensearch"
published: true
published_at: 2025-08-08
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/unpacking-opensearch-3-0-ai-observability-and-governance-on-the-openobservability-talks-podcast/

[OpenObservability Talks podcast](https://creators.spotify.com/pod/show/openobservability) の最近のエピソードで、番組ホストの筆者 (Dotan Horovits) が [OpenSearch Software Foundation](https://opensearch.org/foundation/) の Governing Board 議長である Carl Meadows と、Technical Steering Committee のメンバーで OpenSearch 3.0 のリリースマネージャーを務めた Pallavi Priyadarshini に話を聞きました。話題は 2025 年 5 月にリリースされた OpenSearch 3.0 と、Linux Foundation のガバナンスのもとで進んできたプロジェクトの変化がこのリリースにどう表れているかです。

Carl と Pallavi が番組内で振り返ったとおり、OpenSearch プロジェクトは 2024 年 9 月に [Linux Foundation に参加](https://www.linuxfoundation.org/press/linux-foundation-announces-opensearch-software-foundation-to-foster-open-collaboration-in-search-and-analytics)しました。このとき OpenSearch Software Foundation が設立され、透明性と協調を重視するプロジェクトの方針がより強固になりました。それ以降は、11 の組織の代表者で構成される Technical Steering Committee (TSC) が OpenSearch 3.0 のリリースに先立って技術的な方向性を主導してきました。

https://www.youtube.com/watch?v=u4T-ksTAmxg

番組では、[3.0 リリース](https://opensearch.org/blog/unveiling-opensearch-3-0/)の主な動機を掘り下げています。その 1 つが Apache Lucene 10 の採用で、これにより[検索性能が大きく向上](https://opensearch.org/blog/opensearch-project-update-performance-progress-in-opensearch-3-0/)しました。JDK 21 への移行によって、新しい Java の機能を使えるようになり、性能も向上しました。これだけの変更が入ったため、セマンティックバージョニングの原則を守るにはメジャーバージョンを上げる必要がありました。

3.0 の主なアーキテクチャ上の改善についても詳しく話しています。具体的には、reader/writer 分離と、gRPC と Protobuf によるデータ転送の刷新で、いずれも Uber、Atlassian、ByteDance が中心となって貢献しました。ほかにも、GPU アクセラレーションによってベクトルのインデックス作成が 9.3 倍高速になったことや、コンテキストを踏まえた言語モデルとのやり取りを円滑に行うための [Model Context Protocol](https://opensearch.org/blog/introducing-mcp-in-opensearch/) (MCP) のサポートにも触れています。

番組のテーマに沿って、プロジェクト全体のオブザーバビリティ関連の進展も取り上げています。OpenSearch Dashboards や [Piped Processing Language (PPL)](https://opensearch.org/blog/enhanced-log-analysis-with-opensearch-ppl-introducing-lookup-join-and-subsearch/) に加え、テレメトリーデータの取り込みに特化した OpenSearch のパイプラインである [Data Prepper](https://opensearch.org/blog/announcing-opensearch-data-prepper-2-12-additional-source-and-sinks-for-your-data-ingestion-needs/) の最近の動向も紹介しています。

今後の開発の優先事項を含め、3.x 系の最新情報を知りたい方は、エピソード全編を [YouTube で視聴する](https://www.youtube.com/watch?v=u4T-ksTAmxg&list=PLd57eY2edRXz4djMETYTm-2p8WGTdoX3D)か、[お好みのポッドキャストプラットフォームで聴いて](https://creators.spotify.com/pod/show/openobservability/episodes/OpenSearch-3-0-Unveile%255b%E2%80%A6%255d-Steroids-and-More---OpenObservability-Talks-S6E01-e340s9m)ください。
