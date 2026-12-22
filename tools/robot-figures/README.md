# smabo の図の作り方

設計書などに載せる「smabo の姿を使った説明の図」の作り方と、そのルールです。
印刷する部品の画像は [`tools/print-images`](../print-images/README.md) で作ります。
構成やつながりの図は [`tools/design-figures`](../design-figures/README.md) の決まりで描きます。

## ルール

### 進め方

1. 図の案を作り、**画像で見せる**。OK が出るまで、設計書には入れない。
2. 必要なら、設計書のコピーに図を入れて組み立て、同じ Wi-Fi の iPad などから見られるようにする。
3. OK が出たら、設計書に入れて PR を作る。

### ロボットの形

- **独自の絵を描かない。** smabo-hardware の STEP（なければ STL）を元に描く。
- STEP にない物（スマホ・車輪・モーター・LiDAR など）は、ガイドの完成写真（`*_complete.*`）に形と色を合わせる。
- 色は実物どおりにする。本体は白、スマホの目は青、タイヤは黒、ホイールは黄色、LiDAR は黒。
- 向きは、完成写真と同じ、左前の少し上から見た向きを基本にする。寸法などを見せるときは、それがいちばん見える向きにする。
- **実際に組める組み合わせだけを描く。** 例えば、アームと LiDAR はどちらも本体の上に付くので、同時には描かない。

### 見せ方

- **いちばん伝えたいことを、図の題にする。** 図だけを見て、それがわかるようにする。
- 実際と違う受け取り方をされないか確かめる。例えば、情報が届いていないだけの部品を消すと、「届くまで付いていない」と読まれる。
- 前と後で変わることは、表にして並べる。変わらないことも書く。
- 寸法・範囲・位置は、ロボットの絵の上に線で描く。色は、車輪が青、関節がオレンジ、距離センサーが緑。
- 説明は短くする。機能の名前（`move`、`/cmd_vel` など）を具体的に書く。
- iPad の縦向きの幅でも読める大きさにする。背景は白（ダークモードでも読める）。

### 正確さ

- 図の言葉は、コードで確かめてから書く。推測で書かない。
- わかりやすさのために実際と変えた点は、図のすぐ下に書く。
- 画像の代わりになる説明（alt）を付ける。

## 直し方

図は draw.io のファイルです。

| 図 | ファイル | 載っているページ |
| --- | --- | --- |
| お知らせは「許可証」ではなく「仕様書」 | `astro/public/images/design/robot_parts.drawio.svg` | 振り分けと操作権 |
| 位置と向きは、base_link から測る | `astro/public/images/design/robot_frames.drawio.svg` | 関節・走行・センサー |
| アームの形は、base_link から関節を順にたどって書く | `astro/public/images/design/robot_arm.drawio.svg` | 関節・走行・センサー |

- ロボットの絵は 1 枚の画像として貼ってあります。文字・線・矢印・表は draw.io の部品です。
- **文字・線・配置を直すとき**は、draw.io で開いて直し、同じファイルに保存します（開き方は [`tools/design-figures`](../design-figures/README.md#直し方)）。
- 書体は、ほかの draw.io の図と同じ `Noto Sans JP, Hiragino Sans, Yu Gothic, Meiryo, sans-serif` です。

### ロボットの絵を描き直すとき

ロボットの形や向きを変えるときだけ、絵を描き直します。macOS で、FreeCAD と Blender を使います。
`smabo-hardware` は、このリポジトリと同じフォルダに置きます（別の場所なら環境変数 `SMABO_HARDWARE`）。

```bash
tools/robot-figures/make.sh
```

1. `make.sh` が `.work/` に絵（背景が透明の PNG）を書き出します。
2. draw.io で古い絵を選び、「画像を編集」で新しい PNG に差し替えます。
3. 絵が動いたら、線や文字の位置を合わせます。寸法線などの端の位置は `.work/pts.json`（絵の幅・高さに対する割合）にあります。

| 絵 | 使う図 |
| --- | --- |
| `wheel.png`・`joint.png`・`sensor.png` | `robot_parts` |
| `top.png` | `robot_frames` |
| `armside.png` | `robot_arm` |

| ファイル | 役割 |
| --- | --- |
| `export_parts.py` | STEP を部品ごとの細かい STL にする（FreeCAD） |
| `render_parts.py` | 部品を組み立てて、1 枚ずつ描く（Blender）。形・色・向きはここ |
| `make.sh` | 上を順に動かす |

途中のファイルは `.work/` に入ります（コミットしません）。STEP が変わったら、`.work/step` を消してから動かします。

新しい図を作るときは、`render_parts.py` の `VIEWS` に向きを足して絵を描き、似た図の `.drawio.svg` を写して作ります。
