# vendor（任意）

第三者配布などで **`../cc-slides` を置けない**場合のみ、ここに cc-slides リポジトリの **コピー** を `cc-slides/` として置く。

```
vendor/cc-slides/slides/engine/generate.js   # まで揃うように
```

**通常の開発では不要**です。親ディレクトリに `../cc-slides/` があると、そちらが常に優先され、本プロジェクトは **cc-slides 本体のファイルを変更しません。**
