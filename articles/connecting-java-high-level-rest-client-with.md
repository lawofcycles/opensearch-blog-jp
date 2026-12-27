---
title: "[翻訳] Java High-Level REST Client で OpenSearch に HTTPS 接続する"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "java", "https", "ssl"]
publication_name: "opensearch"
published: true
published_at: 2021-12-09
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/connecting-java-high-level-rest-client-with-opensearch-over-https/

Java アプリケーションから OpenSearch を使ったことがあれば、[OpenSearch Java high-level REST client](https://opensearch.org/docs/latest/clients/java-rest-high-level/) を目にしたことがあるかもしれません。この REST クライアントは OpenSearch の API をメソッドとして提供しており、Java アプリケーションからリクエスト / レスポンスのオブジェクトを使って OpenSearch を操作できます。

本記事では、Java high-level REST client を設定して OpenSearch に HTTPS で接続する方法を説明します。説明のために、まず SSL 証明書を設定した OpenSearch サーバーを用意します。すでにサーバーが動いている場合、この手順は飛ばしてかまいません。続いて、Java アプリケーションで Java High Level REST Client を設定して使う手順を順に説明します。

## OpenSearch サーバーのセットアップ

まず、OpenSearch の Web サイトから最新の [Linux ディストリビューション](https://opensearch.org/downloads.html) をダウンロードします。本記事では、執筆時点の最新バージョンである `1.2.0` を使いました。以下のように `wget` コマンドでこのバージョンをダウンロードすることもできます。

```bash
wget https://artifacts.opensearch.org/releases/bundle/opensearch/1.2.0/opensearch-1.2.0-linux-x64.tar.gz
```

次に、ダウンロードした `tar.gz` ファイルを展開します。

```bash
tar -xf opensearch-1.2.0-linux-x64.tar.gz
```

OpenSearch のディストリビューションには security プラグインがあらかじめインストールされています。初期セットアップでは、クライアントとノード間、およびノード同士の通信を暗号化するための SSL 証明書を設定する必要があります。ディストリビューションには、すぐに試せるようにデモ用の証明書を設定するツールが付属しています。ただし、信頼できる [認証局 (CA)](https://en.wikipedia.org/wiki/Certificate_authority) が発行した証明書を使うことを強く推奨します。こちらの [ドキュメント](https://opensearch.org/docs/latest/security-plugin/configuration/generate-certificates/) の手順で自己署名証明書を設定することもできます。本記事では、[install_demo_configuration.sh](https://github.com/opensearch-project/security/blob/main/tools/install_demo_configuration.sh) ツールで作成できるデモ証明書を使いました。

```bash
cd opensearch-1.2.0/
# Provide executable permissions to the tool if missing 
chmod +x plugins/opensearch-security/tools/install_demo_configuration.sh
# Install demo ssl certificates with install_demo_configuration.sh tool
./plugins/opensearch-security/tools/install_demo_configuration.sh -y -i -s
```

証明書を設定したら、[`vm.max_map_count` の上限](https://opensearch.org/docs/latest/opensearch/install/important-settings/) をデフォルト値から引き上げ、OpenSearch クラスターを起動します。

```bash
# Increase mmap count limit 
sudo sysctl -w vm.max_map_count=262144
# To start the OpenSearch cluster
bin/opensearch
```

これでサーバーの準備ができました。以下の `curl` コマンドで動作を確認できます。

```bash
curl -k -XGET https://localhost:9200 -u 'admin:admin'
```

次のようなレスポンスが返ってくるはずです。

```json
{
  "name" : "smoketestnode",
  "cluster_name" : "opensearch",
  "cluster_uuid" : "2oMfOxJKQcmrDZ1e0OgXKw",
  "version" : {
    "distribution" : "opensearch",
    "number" : "1.2.0",
    "build_type" : "tar",
    "build_hash" : "15e9f137622d878b79103df8f82d78d782b686a1",
    "build_date" : "2021-10-04T21:29:03.079792Z",
    "build_snapshot" : false,
    "lucene_version" : "8.9.0",
    "minimum_wire_compatibility_version" : "6.8.0",
    "minimum_index_compatibility_version" : "6.0.0-beta1"
  },
  "tagline" : "The OpenSearch Project: https://opensearch.org/"
}
```

OpenSearch サーバーの準備ができたので、次はクライアントに移ります。

## Java High Level REST Client のセットアップ

OpenSearch Java High Level REST Client は [Maven Central](https://search.maven.org/search?q=a:opensearch-rest-high-level-client) で公開されています。Java アプリケーションの依存関係に追加してください。

Gradle を使う場合は、プロジェクトの `build.gradle` ファイルに以下の依存関係を追加します。

```groovy:build.gradle
dependencies {
    implementation 'org.opensearch.client:opensearch-rest-high-level-client:1.2.0'
}
```

Maven を使う場合は、プロジェクトの `pom.xml` ファイルに以下の依存関係を追加します。

```xml:pom.xml
<dependency>
  <groupId>org.opensearch.client</groupId>
  <artifactId>opensearch-rest-high-level-client</artifactId>
  <version>1.2.0</version>
</dependency>
```

次は Java アプリケーションで `RestHighLevelClient` のインスタンスを作成し、それを使ってインデックスを作成してデータを投入します。ただし、その前に少し確認しておくことがあります。サーバーのセットアップ時に、HTTPS を有効にする (そして HTTP を無効にする) ために SSL 証明書を設定しました。このサーバー証明書はデモ用のもので、信頼できる認証局 (CA) が発行したものではありません。そのため、Java アプリケーションはこの証明書を信頼せず、SSL 接続を確立できません。接続できるようにするには、サーバー証明書に署名したルート認証局の証明書をアプリケーションのトラストストアに追加する必要があります。以下では Java アプリケーションのトラストストアの設定方法を説明します。

Java アプリケーションは、SSL 接続でサーバーが提示した証明書を検証する際に、デフォルトで JVM のトラストストアを使います。JVM のトラストストアには、信頼できる [認証局 (CA)](https://en.wikipedia.org/wiki/Certificate_authority) の証明書が格納されています。JVM のトラストストアにある信頼済み CA の一覧は、Java の `keytool` で確認できます。

```bash
keytool -keystore $JAVA_HOME/lib/security/cacerts -storepass changeit -list 
```

`RestHighLevelClient` を使うには、ルート CA 証明書 `root-ca.pem` をアプリケーションのトラストストアに追加する必要があります。これにより、Java アプリケーションはこのルート認証局が署名したすべての証明書を信頼するようになります。`root-ca.pem` ファイルは、サーバーのセットアップ時に `install_demo_configuration.sh` ツールが `opensearch-1.2.0/config/` ディレクトリに作成しています。この証明書は JVM のトラストストアに追加することも、独自のトラストストアに追加して Java アプリケーションからそのトラストストアを使うこともできます。本記事では、JVM のトラストストアに手を加えずに済むよう、独自のトラストストアを使う方法を採りました。

Java の `keytool` で独自のトラストストアを作成し、ルート認証局の証明書をインポートします。`keytool` は `.pem` 形式を扱えないため、まず暗号ライブラリの `openssl` でルート認証局の証明書を `.der` 形式に変換し、その後 Java の `keytool` で独自のトラストストアに追加します。ほとんどの Linux ディストリビューションには `openssl` があらかじめインストールされています。

### ステップ 1: ルート認証局の証明書を `.pem` 形式から `.der` 形式に変換する

```bash
openssl x509 -in opensearch-1.2.0/config/root-ca.pem -inform pem -out root-ca.der --outform der
```

### ステップ 2: 独自のトラストストアを作成し、`root-ca.der` 証明書を追加する

ルート認証局の証明書をアプリケーションのトラストストアに追加すると、アプリケーションはこのルート CA が署名したすべての証明書を信頼するようになります。

```bash
keytool -import root-ca.der -alias opensearch -keystore myTrustStore
```

トラストストア内の証明書を一覧表示して、追加できたことを確認します。証明書が正しく追加されていれば、`grep` で opensearch エイリアスが見つかります。

```bash
keytool -keystore myTrustStore -storepass changeit -list | grep opensearch
```

### ステップ 3: Java アプリケーションのコードで、独自のトラストストアを指すようにトラストストアのプロパティを設定する

```java
// Point to keystore with appropriate certificates for security.
System.setProperty("javax.net.ssl.trustStore", "/full/path/to/myCustomTrustStore");
System.setProperty("javax.net.ssl.trustStorePassword", "password-for-myCustomTrustStore");
```

### ステップ 4: クライアントのインスタンスを作成し、HTTPS で OpenSearch に接続する

```java
// Create the client.
RestClientBuilder builder = RestClient.builder(new HttpHost("localhost", 9200, "https"))
        .setHttpClientConfigCallback(new RestClientBuilder.HttpClientConfigCallback() {
            @Override
            public HttpAsyncClientBuilder customizeHttpClient(HttpAsyncClientBuilder httpClientBuilder) {
                return httpClientBuilder.setDefaultCredentialsProvider(credentialsProvider);
            }
        });
RestHighLevelClient client = new RestHighLevelClient(builder);
// Create an index with custom settings.
CreateIndexRequest createIndexRequest = new CreateIndexRequest("custom-index");
createIndexRequest.settings(Settings.builder() //Specify in the settings how many shards you want in the index.
    .put("index.number_of_shards", 4)
    .put("index.number_of_replicas", 1)
    );
CreateIndexResponse createIndexResponse = client.indices().create(createIndexRequest, RequestOptions.DEFAULT);
// Adding data to the index.
IndexRequest request = new IndexRequest("custom-index"); //Add a document to the custom-index we created.
request.id("1"); //Assign an ID to the document.
HashMap<String, String> stringMapping = new HashMap<String, String>();
stringMapping.put("message:", "Testing Java REST client");
request.source(stringMapping); //Place your content into the index's source.
IndexResponse indexResponse = client.index(request, RequestOptions.DEFAULT);
```

完全なサンプルコードはこちらの [ドキュメント](https://opensearch.org/docs/latest/clients/java-rest-high-level/) を参照してください。

これで Java high level REST client をセットアップし、安全な HTTPS 通信で OpenSearch に接続できました。

本記事が、Java アプリケーションで OpenSearch を使い始める助けになれば幸いです。今後は OpenSearch を使い始めるまでの手順をさらに簡単にする方法を検討しています。ご意見は [OpenSearch#1618](https://github.com/opensearch-project/OpenSearch/issues/1618) にお寄せください。
