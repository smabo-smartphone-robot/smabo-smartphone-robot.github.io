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
| smabo のコンポーネントと、動く場所 | `astro/public/images/design/overall_look.drawio.svg` | はじめに |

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
| `overview.png` | `overall_look` |

| ファイル | 役割 |
| --- | --- |
| `export_parts.py` | STEP を部品ごとの細かい STL にする（FreeCAD） |
| `render_parts.py` | 部品を組み立てて、1 枚ずつ描く（Blender）。形・色・向きはここ |
| `make.sh` | 上を順に動かす |

途中のファイルは `.work/` に入ります（コミットしません）。STEP が変わったら、`.work/step` を消してから動かします。

新しい図を作るときは、`render_parts.py` の `VIEWS` に向きを足して絵を描き、似た図の `.drawio.svg` を写して作ります。

## ガイドの完成形（絵と 3D）

シーケンス図集の各ガイドの節に置いている、完成形の絵（PNG）と 3D（glb）の作り方です。
3D は、設計書のページで絵の「3Dで見る」を押すと開きます（`astro/src/components/RobotView.astro`）。

```bash
tools/robot-figures/make_guides.sh
```

`.work/g_<ガイド>.png`・`.glb` を作り、`astro/public/images/design/robots/<ガイド>.png`・`.glb` に写します。

| ファイル | 役割 |
| --- | --- |
| `export_guides.py` | 各ガイドの組み立て STEP（`smabo-hardware/step/assembly/`）を、部品ごとの STL にする（FreeCAD） |
| `fetch_vendor.sh` | 作り手が出している、買う部品の 3D モデル（STEP）を `.work/vendor/` に取ってくる。コミットを固定してある |
| `export_vendor.py` | 上の STEP を、部品ごとの STL と `parts.json`（名前・種類・大きさ）にする（FreeCAD） |
| `render_guides.py` | ガイドごとに組み立てて、絵と 3D を書き出す（Blender）。買う部品の形、基板、穴をふさぐ板、向きはここ |
| `make_guides.sh` | 上を順に動かし、サイトへ写す。Blender は、ガイドを半分ずつ 2 つ同時に動かす |

### ガイドを足すとき

1. `export_guides.py` の `GUIDES` に、ガイドの名前と組み立て STEP の名前を足す。`.work/guides` を消してから動かす。
2. `render_guides.py` で、次を決める。
   - 見る向き（`VIEW`）。ほかのガイドと同じ、左前の少し上から。
   - 穴をふさぐ板（`plates`）。上と左右の穴のうち、何も付かない所だけ。
   - 基板（`boards`）。そのガイドで使う物だけ。
   - 買う部品の形（下の表）。
3. `GUIDES=<ガイド> N=16 BACK=1 NOGLB=1 ./make_guides.sh` で、前と後ろの絵を見て確かめる。
4. `./make_guides.sh` で仕上げて、サイトへ写す。
5. 設計書の、そのガイドの節に置く（下の書き方）。

```md
@fig-robot-<ガイド>は、このガイドを終えたときのsmaboです。配線と、中に隠れるサーボ・電池ボックスは描いていません。

![<ガイド名>の完成形。白い本体の前に、青い目を映したスマホが付いている](/images/design/robots/<ガイド>.png)

: <ガイド名>の完成形：<何が付くか> {#fig-robot-<ガイド>}
```

### 決まり

- **3D プリントする部品は、組み立て STEP にある物を全部使う。** 選んで減らさない。
  - 組み立て STEP に入っていなくても、ガイドが前のガイドの上に作るときは、その部品を足す。例えば、アームの STEP には背面のブレッドボードの部品がないが、アームは smabo-esp32 の上に作るので足す。
- **穴をふさぐ板（`padding_plate`）は、物理的にはめられる所だけに付ける。** 上に付く物（アームの土台、LiDAR）がある所や、横にハンドが付く所には付けない。
- **買う部品は、作り手の 3D モデルがあればそれを使い、なければ作り手の図面や仕様の数字で作る。** 推測で寸法を決めない。使った出典は、`render_guides.py` の先頭と下の表に書く。
  - 3D モデルは、サイトで公開してよいライセンスの物だけ使う。ライセンスの書かれていない物や、同じライセンスでの公開を求める物（CC-BY-SA など）は使わない。
  - 取り込むときは、`fetch_vendor.sh` に足し、`export_vendor.py` で STL にして、`render_guides.py` の `vmodel` で置く。色は `parts.json` の種類で分ける。
  - ライセンスが求める表示は、3D ファイルの著作権の欄（`export_copyright`）と、`astro/public/images/design/robots/THIRD_PARTY_NOTICES.txt` に書く。使うガイドは `VENDOR_USED` に足す。
  - ガイドのパーツ一覧のリンク先が Amazon のときは、自動では読めない。同じ型番を、作り手のページで探す。
  - 数字が見つからない物は、ガイドの写真に合わせて形を描き、下の表にそう書く。
  - 形は箱で済ませず、見える所（軸の平らな面、ねじ穴、ピン、コネクター、チップ、ブレッドボードの穴）まで描く。
- **データシートの寸法図は、画像として見て読む。** 文字だけ取り出すと、図の数字が抜ける。
- **部品は、実際に付ける所に置く。** 止める部品（stopper、stand）の面に、裏や底をぴったり付ける。宙に浮かせない。止める部品に部品が入るくぼみや溝があるときは、その形と位置を STL から測って合わせ、止める部品から部品が突き出ないようにする。例えば、ミニブレッドボードは、`mini_bread_board_stand` の L 字のへこみに、裏を両面テープで貼る（裏が板の面、底が下の出っ張りの上）。
- **基板は、ガイドの組み立て写真（`esp32_assembly_points.jpg`）と、止める部品（stopper）の位置に合わせる。** 寸法は近い値でよい。配線は描かない。そのガイドで使わない基板は描かない（例：PCA9685 はハンド・首振り・アームだけ）。
- **中に隠れる物（中のサーボ、電池ボックス）は描かない。** 設計書の本文に「配線と、中に隠れるサーボ・電池ボックスは描いていません」と書いているので、描いた物と合わなくなったら本文も直す。
- 本体は白なので、白い背景に溶けないよう、露出を少し下げる（`exposure=-.4`）。
- 3D のファイルは、CAD の面を間引き（`DECIMATE` 0.3）、角の丸めを 1 段にして軽くする。1 つ 2MB 以下を目安にする。
  - たくさん並ぶ小さな物（ブレッドボードの穴）は、1 つずつ箱で作らず、平らな四角を 1 つの形にまとめる（`grid`）。
- 曲線で作った物（スマホの形）も 3D に入れる（`MESH` だけでなく `CURVE` も書き出す）。

### 買う部品の寸法と出典

| 部品 | 使った寸法 | 出典 |
| --- | --- | --- |
| TT モーター | Adafruit の 3D モデル（3777 TT Motor、MIT） | [Adafruit_CAD_Parts](https://github.com/adafruit/Adafruit_CAD_Parts)。[SunFounder の寸法図](https://docs.sunfounder.com/projects/3in1-kit-v2/en/latest/components/component_tt_motor.html)と見比べた |
| PCA9685 | Adafruit の 3D モデル（815 Servo Driver 16 Channel、MIT）。アームでは、上の `pca9685_stopper` の溝（z 113〜115.5）に寝かせる | [Adafruit_CAD_Parts](https://github.com/adafruit/Adafruit_CAD_Parts) |
| DG01D-E | 全体が青（水色）。エンコーダーの端のふた 6.4 × 25.2 × 25.79（基板はこの中）、モーター部 22.30 × 25.2、ギア部 22.4 × 18.75、全長 79.95（出っ張りを除いて 75.15）、穴 3.08 × 2・3.98、軸の径 5.4（平らな面の間 3.7）・ギアの端から 13.81・両側に 8.65 | [SparkFun のデータシート](https://cdn.sparkfun.com/assets/8/3/b/e/4/DS-16413-DG01D-E_Motor_with_Encoder.pdf) の寸法図。置く所は止める部品の空間に合わせる：`DG01D-E_stopper1` のくぼみ（X 11 から）にエンコーダーの端、`DG01D-E_stopper2` の X 86 にギアの端、その溝に出っ張り。軸は Y 10.5・z -19 |
| ESP32-DevKitC | 基板 48.2、アンテナまで 54.4、幅 27.9、19 ピン × 2 | [Espressif の寸法図](https://docs.espressif.com/projects/esp-idf/en/v5.2.2/esp32/hw-reference/esp32/get-started-devkitc.html)。Espressif の 3D はモジュールだけで CC-BY-SA なので使わない |
| ブレッドボード SAD-101 | 83 × 52 × 9 mm、穴 2.54 mm おき | [サンハヤト](https://shop.sunhayato.co.jp/en/products/sad-101) |
| SG90 | 22.8 × 12.6 × 26.7 mm、耳の幅 32.2 | [秋月電子](https://akizukidenshi.com/catalog/g/gM-08761/) |
| タイヤ | 直径 65・幅 26 mm | 数字の出典なし。ガイドの写真に合わせた |
| ミニブレッドボード・TB6612FNG | 170 穴、スタンドに合わせた大きさ。TB6612FNG は 8 ピン × 2 | 数字の出典なし（リンク先が Amazon で読めない） |
| どこでもキャスターS | 止める部品から床までの高さで描いた | 数字の出典なし |
| LD19 | 38 × 38 mm の土台と丸い頭 | `render_parts.py` と同じ。Waveshare の 3D はライセンスが書かれていないので使わない |
