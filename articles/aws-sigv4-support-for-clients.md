---
title: "[翻訳] OpenSearch クライアントの AWS SigV4 対応"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "aws", "iam", "sigv4"]
publication_name: "opensearch"
published: true
published_at: 2022-12-13
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/aws-sigv4-support-for-clients/

OpenSearch クライアントで、[AWS Signature V4](https://docs.aws.amazon.com/general/latest/gr/sigv4_signing.html) によるリクエストの署名ができるようになりました。これはコミュニティから以前より要望のあった機能で、外部のコントリビューターと協力して、すべてのクライアントで対応を完了しました。きめ細かなアクセスコントロールを使って AWS 上の Amazon OpenSearch Service にアクセスするには、各言語のクライアントからリクエストに署名できることが不可欠でした。クライアントが SigV4 に標準で対応したことで、cURL でリクエストを送るなどの回避策は不要になります。

## きめ細かなアクセスコントロールを使うためのマネージドサービスの設定

アクセスコントロールの種類は、必ず AWS Identity and Access Management (IAM) のロールまたはユーザーに変更してください。マスターユーザーのロールは使いません。以下の画像では、選択した特定の OpenSearch ドメインへのアクセスを IAM ロールに許可しています。

![](/images/aws-sigv4-support-for-clients/f59d8d872064.png)

きめ細かなアクセスコントロールを使わずに、ドメインレベルのアクセスポリシーを設定する方法もあります。その場合は、使用する IAM ロールにドメインへの読み取り・書き込み権限があることを確認してください。

![](/images/aws-sigv4-support-for-clients/88a1655616ca.png)

## SigV4 署名を使ったクライアント接続の作成

始める前に、手元のマシンに [AWS 認証情報](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)が設定されていることを確認してください。AWS 認証情報は `~/.aws/credentials` に保存するか、`AWS_` で始まる環境変数として設定します。認証情報はアクセスキー、シークレットキー、および省略可能なセッショントークンで構成され、IAM を使って AWS リソースに対する認証を行うために使います。

### Java でのクライアント接続の作成

```java
import java.io.IOException;

import org.opensearch.client.opensearch.OpenSearchClient;
import org.opensearch.client.opensearch.core.InfoResponse;
import org.opensearch.client.transport.aws.AwsSdk2Transport;
import org.opensearch.client.transport.aws.AwsSdk2TransportOptions;

import software.amazon.awssdk.http.SdkHttpClient;
import software.amazon.awssdk.http.apache.ApacheHttpClient;
import software.amazon.awssdk.regions.Region;

public static void main(final String[] args) throws IOException {
    SdkHttpClient httpClient = ApacheHttpClient.builder().build();
    try {

        OpenSearchClient client = new OpenSearchClient(
            new AwsSdk2Transport(
                httpClient,
                "search-xxx.region.es.amazonaws.com",
                Region.US_WEST_2,
                AwsSdk2TransportOptions.builder().build()
            )
        );

        InfoResponse info = client.info();
        System.out.println(info.version().distribution() + ": " + info.version().number());
    } finally {
      httpClient.close();
    }
}
```

### Python でのクライアント接続の作成

Python クライアントを使うには `boto3` をインストールしておく必要があります。また、`connection_class` には `RequestsHttpConnection` を指定してください。

```python
from urllib.parse import urlparse

from boto3 import Session
from opensearchpy import AWSV4SignerAuth, OpenSearch, RequestsHttpConnection

url = urlparse("https://search-xxx.region.es.amazonaws.com")
region = 'us-east-1'

credentials = Session().get_credentials()

auth = AWSV4SignerAuth(credentials, region)

client = OpenSearch(
  hosts=[{
    'host': url.netloc,
    'port': url.port or 443
  }],
  http_auth=auth,
  use_ssl=True,
  verify_certs=True,
  connection_class=RequestsHttpConnection
)

info = client.info()
print(f"{info['version']['distribution']}: {info['version']['number']}")
```

### JavaScript でのクライアント接続の作成

JavaScript クライアントを使うには `aws-sdk` をインストールしておく必要があります。使用している SDK のバージョンに応じて、以下のコードのようにクライアントを初期化します。

#### AWS SDK V2 を使う場合

```javascript
const AWS = require('aws-sdk');
const { Client } = require('@opensearch-project/opensearch');
const { AwsSigv4Signer } = require('@opensearch-project/opensearch/aws');

const client = new Client({
  ...AwsSigv4Signer({
    region: 'us-east-1',
    getCredentials: () =>
      new Promise((resolve, reject) => {
        AWS.config.getCredentials((err, credentials) => {
          if (err) {
            reject(err);
          } else {
            resolve(credentials);
          }
        });
      }),
  }),
  node: "https://search-xxx.region.es.amazonaws.com"
});
```

#### AWS SDK V3 を使う場合

```javascript
const { defaultProvider } = require("@aws-sdk/credential-provider-node");
const { Client } = require('@opensearch-project/opensearch');
const { AwsSigv4Signer } = require('@opensearch-project/opensearch/aws');

async function main() {
  const client = new Client({
    ...AwsSigv4Signer({
      region: "us-east-1",
      getCredentials: () => {
        const credentialsProvider = defaultProvider();
        return credentialsProvider();
      },
    }),
    node: "https://search-xxx.region.es.amazonaws.com"
  });

  var info = await client.info();
  var version = info.body.version
  console.log(version.distribution + ": " + version.number);
}

main();
```

### Ruby でのクライアント接続の作成

[opensearch-aws-sigv4](https://github.com/opensearch-project/opensearch-ruby/tree/main/opensearch-aws-sigv4) gem は `OpenSearch::Aws::Sigv4Client` クラスを提供します。このクラスは `OpenSearch::Client` の機能をすべて備えています。2 つのクライアントの違いは、`OpenSearch::Aws::Sigv4Client` がインスタンス化の際に、AWS で認証するための `Aws::Sigv4::Signer` のインスタンスを必要とする点だけです。

```ruby
require 'opensearch-aws-sigv4'
require 'aws-sigv4'

signer = Aws::Sigv4::Signer.new(
  service: 'es',
  region: 'us-east-1',
  access_key_id: '...',
  secret_access_key: '...',
  session_token: '...'
)

client = OpenSearch::Aws::Sigv4Client.new({
  host: "https://search-xxx.region.es.amazonaws.com",
  log: false
}, signer)

info = client.info
puts info['version']['distribution'] + ': ' + info['version']['number']
```

### .NET でのクライアント接続の作成

リクエストの署名に必要な処理は、すべて `AwsSigV4HttpConnection` の実装が行います。デフォルトでは、`AwsSigV4HttpConnection` は .NET 用 AWS SDK のデフォルトの認証情報プロバイダーを使って、環境から認証情報を取得します。ロールを引き受ける場合など、独自の認証情報プロバイダーを渡すこともできます。詳しい手順は [OpenSearch.Net User Guide](https://github.com/opensearch-project/opensearch-net/blob/main/USER_GUIDE.md#opensearchnetauthawssigv4) を参照してください。

```csharp
using OpenSearch.Client;
using OpenSearch.Net.Auth.AwsSigV4;

namespace Application
{
    class Program
    {
        static void Main(string[] args)
        {
            var endpoint = new Uri("https://search-xxx.region.es.amazonaws.com");
            var connection = new AwsSigV4HttpConnection();
            var config = new ConnectionSettings(endpoint, connection);
            var client = new OpenSearchClient(config);

            Console.WriteLine($"{client.RootNodeInfo().Version.Distribution}: {client.RootNodeInfo().Version.Number}");
        }
    }
}
```

### Rust でのクライアント接続の作成

リクエストの署名は、enum のバリアント [`Credentials::AwsSigV4`](https://docs.rs/opensearch/latest/opensearch/auth/enum.Credentials.html#variant.AwsSigV4) を使うか、AWS SDK の設定からこのバリアントへの変換ヘルパーを使って設定します。ロールを引き受ける場合など、その他の AWS 認証情報プロバイダーの実装については [aws-config](https://docs.rs/aws-config/latest/aws_config/) を参照してください。

```rust
#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    use std::{convert::TryInto, env, thread, time};

    use serde_json::Value;

    use opensearch::{
        http::transport::{SingleNodeConnectionPool, TransportBuilder},
        OpenSearch,
    };

    use url::Url;

    let url = Url::parse("https://search-xxx.region.es.amazonaws.com");
    let conn_pool = SingleNodeConnectionPool::new(url?);
    let aws_config = aws_config::load_from_env().await.clone();
    let transport = TransportBuilder::new(conn_pool)
        .auth(aws_config.clone().try_into()?)
        .build()?;
    let client = OpenSearch::new(transport);

    let info: Value = client.info().send().await?.json().await?;
    println!(
        "{}: {}",
        info["version"]["distribution"].as_str().unwrap(),
        info["version"]["number"].as_str().unwrap()
    );

    Ok(())
}
```

### PHP でのクライアント接続の作成

PHP クライアントでは、`setSigV4CredentialProvider` 属性を使ってローカルの認証情報ストアから認証情報を取得します。AWS リージョンは `setSigV4Region` 属性で設定します。

```php
<?php

require_once __DIR__ . '/vendor/autoload.php';

$client = (new \OpenSearch\ClientBuilder())
  ->setHosts(["https://search-xxx.region.es.amazonaws.com"])
  ->setSigV4Region("us-east-1")
  ->setSigV4CredentialProvider(true)
  ->build();

$info = $client->info();

echo "{$info['version']['distribution']}: {$info['version']['number']}\n";
```

### Go でのクライアント接続の作成

```go
package main

import (
	"context"
	"encoding/json"
	"fmt"
	"log"
	"strings"

	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/opensearch-project/opensearch-go/v2"
	requestsigner "github.com/opensearch-project/opensearch-go/v2/signer/awsv2"
)

func main() {
	ctx := context.Background()
	cfg, _ := config.LoadDefaultConfig(ctx)
	signer, _ := requestsigner.NewSigner(cfg)

	endpoint := "https://search-xxx.region.es.amazonaws.com"

	client, _ := opensearch.NewClient(opensearch.Config{
		Addresses: []string{endpoint},
		Signer:    signer,
	})

	if info, err := client.Info(); err != nil {
		log.Fatal("info", err)
	} else {
		var r map[string]interface{}
		json.NewDecoder(info.Body).Decode(&r)
		version := r["version"].(map[string]interface{})
		fmt.Printf("%s: %s\n", version["distribution"], version["number"])
	}
}
```

## Amazon OpenSearch Serverless (プレビュー) での利用

Amazon OpenSearch Serverless でクライアントを使う方法については、[こちらのドキュメント](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-clients.html)を参照してください。

## まとめ

回避策を使わなくても、クライアントの API でリクエストに直接署名できるようになりました。今後も、非同期接続、圧縮されたリクエスト、コネクションプーリングへの対応など、クライアントの SigV4 機能の改善を続けていきます。[GitHub](https://github.com/opensearch-project/) での Pull Request や、Issue の形でのフィードバックをお待ちしています。
