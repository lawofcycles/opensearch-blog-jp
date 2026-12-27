---
title: "[翻訳] パートナー紹介: Haystack と SageMaker JumpStart で作るエンタープライズ検索向け生成 AI アプリ"
emoji: "🔍"
type: "tech"
topics: ["opensearch", "sagemaker", "haystack", "rag", "genai"]
publication_name: "opensearch"
published: true
published_at: 2023-08-25
---

:::message
本記事は [OpenSearch Project Blog](https://opensearch.org/blog/) に投稿された以下の記事を日本語に翻訳したものです。
:::

https://opensearch.org/blog/sagemaker-haystack-opensearch/

![](/images/sagemaker-haystack-opensearch/2cfc69b25c02.png)

生成 AI を試してみたいけれど、何から手を付ければよいか分からないという方は、AWS Machine Learning Blog の記事「Build production-ready generative AI applications for enterprise search using Haystack pipelines and Amazon SageMaker JumpStart with LLMs」を参照してください。この記事では、検索拡張生成 (RAG) の仕組みと、Haystack、OpenSearch、SageMaker JumpStart を使って RAG パイプラインを構築する方法を解説しています。

記事ではまず、RAG の背景と、RAG パイプラインが一般的にどのように動作するかを簡単に説明します。続いて、OpenSearch と、Amazon SageMaker JumpStart 上のモデルをデプロイする手順を説明します。その後、Haystack の Python ライブラリを使って OpenSearch にドキュメントを取り込む手順を示し、最後に取り込んだデータを RAG パイプラインで利用する方法を紹介します。[記事の全文](https://aws.amazon.com/blogs/machine-learning/build-production-ready-generative-ai-applications-for-enterprise-search-using-haystack-pipelines-and-amazon-sagemaker-jumpstart-with-llms/)には、コードを収録した GitHub リポジトリも含まれているので、手元で同じ手順を試せます。
