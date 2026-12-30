---
title: "[翻訳] Data Prepper 2.7.0 リリース"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "dataprepper", "geoip", "secretsmanager"]
publication_name: "opensearch"
published: true
published_at: 2024-03-27
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/announcing-data-prepper-2-7-0/

Data Prepper 2.7.0 が[ダウンロード](https://opensearch.org/downloads.html#data-prepper)できるようになりました。このリリースでは、IP アドレスからの地理的位置の抽出とシークレットの注入に対応し、新しいプロセッサーも多数追加しました。

## GeoIP プロセッサー

新しい `geoip` プロセッサーを使うと、IP アドレスから得た地理的位置のデータをイベントに付与できます。`geoip` プロセッサーは MaxMind GeoLite2 データベースを使って、IP アドレスに対応する地理的位置のデータを取得します。

OpenSearch や Data Prepper のユーザーからは、イベントに地理的位置を追加してデータを充実させたいという要望が多く寄せられています。このデータは、顧客分析、ネットワークアクセスの異常検知、地域ごとの負荷の把握など、さまざまな用途に役立ちます。地理的位置を特定する方法としては、IP アドレスを使うのが業界で一般的です。

例として、Web サーバーのユーザーの所在地を調べるケースを考えます。Data Prepper の `grok` プロセッサーは、Apache HTTP サーバーの Apache Common Log Format の解析にすでに対応しています。以下の例では、`grok` プロセッサーが抽出した `clientip` プロパティを使って、リクエストを送ったクライアントの所在地を特定します。

```yaml
processor:
  - grok:
      match:
        log: [ "%{COMMONAPACHELOG_DATATYPED}" ]
  - geoip:
      entries:
        - source: clientip
          target: clientlocation
          include_fields: [latitude, longitude, location, postal_code, country_name, city_name]
```

このパイプラインでデータを取り込むと、OpenSearch のインデックスには `latitude` や `city_name` など、上で指定した地理的位置のフィールドが含まれるようになります。さらに OpenSearch でテンプレートのマッピングを設定しておけば、OpenSearch Dashboards の [Maps 機能](https://opensearch.org/docs/latest/dashboards/visualize/maps/)でこれらのイベントを地図上に表示できます。

## AWS Secrets Manager のサポート

Data Prepper は、パイプラインプラグイン (ソース、バッファー、プロセッサー、シンク) から使える拡張プラグインとして [AWS Secrets Manager](https://aws.amazon.com/secrets-manager/) をサポートしました。AWS Secrets Manager 拡張は、`data-prepper-config.yaml` の `extensions` で設定します。

シークレットの設定例を以下に示します。

```yaml:data-prepper-config.yaml
extensions:
  aws:
    secrets:
      host-secret-config:
        secret_id: <YOUR_SECRET_ID_1>
        region: <YOUR_REGION_1>
        sts_role_arn: <YOUR_STS_ROLE_ARN_1>
        refresh_interval: <YOUR_REFRESH_INTERVAL_1>
      credential-secret-config:
        secret_id: <YOUR_SECRET_ID_2>
        region: <YOUR_REGION_2>
        sts_role_arn: <YOUR_STS_ROLE_ARN_2>
        refresh_interval: <YOUR_REFRESH_INTERVAL_2>
```

シークレットは、パイプラインの YAML ファイルの `pipeline_configurations` セクションでも設定できます。

上の例の `credential-secret-config` は、ユーザーが付けるシークレット設定の ID です。パイプラインの作成者は、`$aws_secrets:<<my-defined-secret>>` という形式でパイプラインプラグインの設定からシークレットを参照できます。シークレットの値を使って OpenSearch シンクを設定する例を以下に示します。

```yaml
source:
  - opensearch:
      hosts: [ "${{aws_secrets:host-secret-config}}" ]
      username: "${{aws_secrets:credential-secret-config:username}}"
      password: "${{aws_secrets:credential-secret-config:password}}"
```

この例では、`credential-secret-config` のシークレットが以下の JSON のキーと値のペアとして保存されていることを前提としています。

```json
{
  "username": <YOUR_USERNAME>
  "password": <YOUR_PASSWORD>
}
```

`host-secret-config` のシークレットはプレーンテキストとして保存されていることを前提としています。OpenSearch の[シークレットのローテーション](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)に対応するため、`opensearch` ソースは `refresh_interval` の間隔で最新のシークレット値をポーリングし、Basic 認証の認証情報 (ユーザー名とパスワード) を自動で更新します。

詳しくは [`aws` 拡張](https://opensearch.org/docs/latest/data-prepper/managing-data-prepper/configuring-data-prepper/#aws-extension-plugins)のドキュメントを参照してください。

なお、この機能は現時点では実験的な機能です。一部のフィールドの更新と動的な反映への対応を進めています。特に `opensearch` シンクと `kafka` プラグインは、シークレットを自動で更新しません。

## その他の機能

- `parse_xml` プロセッサーで、フィールド内の XML データを解析できるようになりました。
- 新しい `parse_ion` プロセッサーで、[Amazon Ion 形式](https://amazon-ion.github.io/ion-docs/)のフィールドを解析できます。
- フィールド単位で gzip 圧縮されたデータを持っている場合は、`decompress` プロセッサーでそのフィールドを展開できます。
- 複数の文字列を結合できるようになりました。区切り文字を指定して結合することもできます。
- 新しい `select_entries` プロセッサーを使うと、イベントから必要なフィールドだけを選択できます。不要なデータを除外する設定が簡単になります。
- OpenSearch に格納するフィールドのサイズを抑えたい場合は、`truncate` プロセッサーを使えます。このプロセッサーは、文字列を設定した最大長で切り詰めます。
- `file` ソースがコーデックに対応しました。`s3` ソースを使う前に、ローカルでパイプラインをテストするときに役立ちます。

## 使ってみる

- Data Prepper をダウンロードするには、[OpenSearch のダウンロード](https://opensearch.org/downloads.html)ページにアクセスしてください。
- Data Prepper の使い始め方については、[Getting started with Data Prepper](https://opensearch.org/docs/latest/data-prepper/getting-started/) を参照してください。
- Data Prepper 2.8 などのリリースに向けて進行中の作業については、[Data Prepper roadmap](https://github.com/orgs/opensearch-project/projects/221) を参照してください。

## コントリビューターへの感謝

このリリースに貢献してくださった以下の方々に感謝します。

- [asifsmohammed](https://github.com/asifsmohammed) — Asif Sohail Mohammed
- [asuresh8](https://github.com/asuresh8) — Adi Suresh
- [chenqi0805](https://github.com/chenqi0805) — Qi Chen
- [derek-ho](https://github.com/derek-ho) — Derek Ho
- [dinujoh](https://github.com/dinujoh) — Dinu John
- [dlvenable](https://github.com/dlvenable) — David Venable
- [emmachase](https://github.com/emmachase) — Emma
- [graytaylor0](https://github.com/graytaylor0) — Taylor Gray
- [GumpacG](https://github.com/GumpacG) — Guian Gumpac
- [kkondaka](https://github.com/kkondaka) — Krishna Kondaka
- [mallikagogoi7](https://github.com/mallikagogoi7)
- [oeyh](https://github.com/oeyh) — Hai Yan
- [rajeshLovesToCode](https://github.com/rajeshLovesToCode)
- [shaavanga](https://github.com/shaavanga) — Prathyusha Vangala
- [srikanthjg](https://github.com/srikanthjg) — Srikanth Govindarajan
- [travisbenedict](https://github.com/travisbenedict) — Travis Benedict
- [Utkarsh-Aga](https://github.com/Utkarsh-Aga)
- [venkataraopasyavula](https://github.com/venkataraopasyavula) — venkataraopasyavula
- [wanghd89](https://github.com/wanghd89)
