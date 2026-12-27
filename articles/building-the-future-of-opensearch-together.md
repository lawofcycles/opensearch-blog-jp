---
title: "[翻訳] OpenSearch の未来をともに築く"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "community", "foundation", "linuxfoundation"]
publication_name: "opensearch"
published: true
published_at: 2024-09-16
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/building-the-future-of-opensearch-together/

![OpenSearch Foundation](/images/building-the-future-of-opensearch-together/44a8f1b6c498.png)

[本日発表された](https://www.linuxfoundation.org/press/linux-foundation-announces-opensearch-software-foundation-to-foster-open-collaboration-in-search-and-analytics)とおり、OpenSearch Project は新たに設立された [OpenSearch Software Foundation](https://foundation.opensearch.org/) の一部になりました。OpenSearch Software Foundation は、[Linux Foundation](https://www.linuxfoundation.org/) の傘下でコミュニティが主導する取り組みです。これは OpenSearch Project の歴史における大きな節目です。この変化が OpenSearch コミュニティにとって何を意味するのか、私たちの考えを共有できることをとてもうれしく思います。

[2021 年に OpenSearch を立ち上げた](https://aws.amazon.com/blogs/opensource/introducing-opensearch/)とき、私たちはプロジェクトの使命を「新しく革新的な機能を盛り込んだ充実したロードマップとともに、安全で高品質な、完全にオープンソースの検索・分析スイートをユーザーが使い続けられるようにすること」と掲げました。この使命を支える体制とプロセスづくりは、プロジェクトに携わる私たちにとって、手間を惜しまず取り組んできた仕事です。そこには[パートナー](https://opensearch.org/partners/)の皆さんも含まれますし、コード、ドキュメント、製品へのフィードバックなど、さまざまな形で貢献して OpenSearch を支えてくれるユーザー、開発者、管理者、オープンソースソフトウェアの愛好家のコミュニティも含まれます。OpenSearch は皆でつくっているものです。

私たちは、[コミュニティが最も重視する領域](https://opensearch.org/blog/opensearch-project-roadmap-2024-2025/)でのイノベーションを優先する[ロードマップ](https://github.com/orgs/opensearch-project/projects/220)を維持してきました。そしてこのロードマップに沿って共同で開発を進め、[バージョン 2.16](https://opensearch.org/blog/introducing-opensearch-2-16/) までに 21 回のメジャー・マイナーリリースを行い、数百の新機能や機能改善を提供してきました。

プロジェクトは 122 の [GitHub リポジトリ](https://github.com/opensearch-project)にまで広がりました。これは 1,000 人を超えるコントリビューターと、これまでにマージされた 39,000 件以上のプルリクエストのおかげです。25 を超える組織に所属する 250 人以上のメンテナーの支えも欠かせませんでした。

OpenSearchCon も、シアトルの撮影スタジオでの[小さな始まり](https://logz.io/blog/opensearch-con-together-after-18-months/)から、[米国](https://opensearch.org/events/opensearchcon/2024/north-america/index.html)、[欧州](https://www.youtube.com/playlist?list=PLzgr9zSpws14zCETcKtCBwcOuTGMccpV9)、[インド](https://youtube.com/playlist?list=PLzgr9zSpws14KqWMk7IaR2roc62ocYADi&si=RJlbGKyx5wPGmHge)で開催する国際的なカンファレンスシリーズへと成長しました。

こうした取り組みの結果、OpenSearch のダウンロード数は 7 億回を超えています。

その過程で、私たちは OpenSearch をよりオープンで参加しやすいプロジェクトにするために多くのことを行ってきました。OpenSearch v1.0 のリリース前の 2021 年 5 月には、公開のコミュニティミーティングを始めました。その 1 年後には、AWS に所属しない初めてのメンテナーを迎えました。2022 年 9 月には、事前開示リストを含むセキュリティ問題の公開管理プロセスを整えました。2023 年 4 月には、議論をオープンに行えるよう公開の [Slack ワークスペース](https://opensearch.org/slack.html)を開設し、翌月にはリリースプロセスを AWS 外のコントリビューターにも開放しました。そして昨年 12 月には、幅広い組織のコントリビューターが集まる OpenSearch [Leadership Committee](https://opensearch.org/blog/announcing-opensearch-project-leadership-committee/) を設立しました。この委員会の目的は「OpenSearch コミュニティの利益のために OpenSearch Project を維持・発展させ、コミュニティの意見を代弁すること」です。

よりオープンな OpenSearch という目標に向けて前進してはいますが、幅広く多様なコントリビューター層をつくる道のりはまだ始まったばかりです。今月時点で、OpenSearch の GitHub リポジトリの 42% には Amazon 以外のメンテナーが 1 人以上います。Amazon 以外のコントリビューターによる貢献の割合は 2021 年から 2 倍以上に増えました。また、公開 Slack ワークスペースの 2,800 人を超えるメンバーのうち、80% 以上が Amazon の社員ではありません。

この進展は励みになりますが、まだやるべきことがあると認識しています。具体的には、プロジェクトをさらに開放し、より多くのコントリビューターと組織が参加しやすくすることです。Leadership Committee も同じ認識を持っており、その憲章に沿って、より多くの人が OpenSearch に関わる方法を探ることに力を注いできました。最終的に委員会は、OpenSearch をベンダー中立の非営利組織へ移行することを支持する提言をまとめました。これは OpenSearch コミュニティの多くの方から寄せられていたフィードバックと一致するものです。そして 4 月、この移行が本格的に始まりました。

本日の発表によって、OpenSearch Project は Linux Foundation がホストするベンダー中立の非営利財団の一部となり、この移行が実を結びました。Linux Foundation をご存じない方のために説明すると、この非営利組織は 2000 年に活動を始め、現在では 100 を超える財団と 980 以上のプロジェクトを抱え、オープンソースを通じた大規模なイノベーションを後押しする存在になっています。Linux Foundation は「財団の財団」として、OpenSearch Project のように大規模で多面的なプロジェクトを受け入れ、その成長とイノベーションを促すのに特に適しています。Linux Foundation はベストプラクティスを活用し、コントリビューター、ユーザー、ソリューションプロバイダーのニーズに応えることで、オープンな共同作業を持続させる仕組みをつくることに力を入れています。財団傘下のプロジェクトは、プロジェクトのガバナンス、商標や法務、マーケティング、イベント、トレーニング、技術インフラなどの支援を受けられます。

この変化は、オープンソースの OpenSearch に貢献している方、OpenSearch を利用している方、OpenSearch を支援している方の全員にとって素晴らしい知らせだと私たちは考えています。皆さんにもそう感じていただければ幸いです。以下では、このニュースが OpenSearch コミュニティにとって何を意味するのかを説明します。

## オープンな共同作業

OpenSearch の公開以来、AWS はプロジェクトの管理者 (steward) を務めながら、プロジェクトの重要な部分の開放を優先してきました。リリースプロセスやコードベースのメンテナンスの開放、Slack やフォーラムを通じた共同作業、そして AWS 以外のメンバーが過半数を占める Leadership Committee の設立がその例です。一方で、プロジェクトをさらに開放できる余地があることも認識しています。ベンダー中立の財団に移ることで、より多くの組織が OpenSearch に関わる機会が生まれます。たとえば、オープンな共同作業を支えるために私たちがその都度手探りで整えてきた多くの活動について、Linux Foundation は明確に定義され実績のあるプロセスをプロジェクトにもたらします。また実際に、ベンダー中立のガバナンスを持つオープンソースプロジェクトへの貢献を優先する組織は少なくありません。これまで OpenSearch との共同作業をためらっていた組織があれば、ぜひこれを参加へのお誘いと受け取ってください。

## オープンなガバナンス

OpenSearch Project は今後、オープンなガバナンスモデルのもとで運営されます。プロジェクトの技術ロードマップと発展に積極的に貢献しているメンバーで構成される Technical Steering Committee (TSC) が、OpenSearch ソフトウェアの技術的な開発を導きます。これとは別に、非営利財団のメンバーと TSC の代表者から選出される理事会 (governing board) が、プロジェクトを支援するための財団資金の使い道を決めます。これらの統治機関はそれぞれ、透明性、説明責任、OpenSearch コミュニティとのコミュニケーションに関する方針を定めます。

## イノベーションの加速

前述のとおり、OpenSearch Project の使命は常に、継続性とイノベーションを軸にしてきました。今回の移行によって、プロジェクトに貢献する個人や組織の数は大きく増えると見込んでいます。私たちにとって、その計算は単純です。より幅広い組織から集まるコントリビューターが増えれば、OpenSearch のイノベーションはさらに加速します。人手が多ければ仕事は楽になります。さらに、Linux Foundation が提供するプログラムや機能によって、ドキュメント、プログラム管理、運用など、大規模な貢献とイノベーションを支える重要な領域での進展も加速すると期待しています。

## 変わらないこと

今回の移行には多くの利点がありますが、私たちがともに取り組むやり方の多くは変わらないこともはっきりお伝えしておきます。OpenSearch ソフトウェアは引き続き同じ [GitHub Organization](https://github.com/opensearch-project) で開発・保守され、オープンソースの Apache License バージョン 2.0 のもとで提供されます。このウェブサイト、このブログ、フォーラム、Slack も、これまでどおり OpenSearch について学び、OpenSearch コミュニティとつながる場であり続けます。

言うまでもなく、コミュニティと手を取り合って優れたオープンソースの検索、分析、オブザーバビリティ、ベクトルデータベースのソフトウェアをつくるという私たちの決意は、これまで以上に強くなっています。そしてこの決意は Linux Foundation も完全に共有しています。むしろ今回の移行によって、コミュニティ全体での共同作業はこれまで以上にしやすくなり、私たち全員がより速く規模を拡大し、イノベーションを加速できると考えています。

OpenSearch Project に貢献してくださったすべての皆さんに感謝します。皆さんの取り組みが OpenSearch を成長させ、この大きな節目にたどり着くことを可能にしました。これは OpenSearch の歴史における素晴らしい新章の始まりです。皆さんと一緒に進めることを楽しみにしています。力を合わせれば、できることはまだまだたくさんあります。

OpenSearch Software Foundation の創設メンバーの皆さんにも感謝します。プレミアメンバーの AWS、SAP、Uber、ジェネラルメンバーの Aiven、Aryn、Atlassian、Canonical、DigitalOcean、Eliatra、Graylog、NetApp Instaclustr、Portal26 の皆さん、OpenSearch への投資と、ベンダー中立でコミュニティ主導のオープンソースソフトウェアへの献身に感謝します。

いつもどおり、皆さんからのフィードバックをお待ちしています。質問や議論のために[フォーラムのトピック](https://forum.opensearch.org/t/opensearch-joins-the-linux-foundation/21476)を用意しました。OpenSearch Software Foundation の詳細については [https://foundation.opensearch.org](https://foundation.opensearch.org/) を参照してください。
