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
| お知らせは「許可証」ではなく「仕様書」 | `astro/public/images/design/robot-parts.drawio.svg` | 振り分けと操作権 |
| 位置と向きは、base_link から測る | `astro/public/images/design/robot-frames.drawio.svg` | 関節・走行・センサー |
| アームの形は、base_link から関節を順にたどって書く | `astro/public/images/design/robot-arm.drawio.svg` | 関節・走行・センサー |
| smabo のコンポーネントと、動く場所 | `astro/public/images/design/overall-look.drawio.svg` | はじめに |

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
| `neck_parts.py` | 首振りのガイドの首を、パン・チルトの首（MG996R）に替える。組み立て STEP がまだないので、`smabo-hardware/stl/neck/mg996r/` の部品を組み立てた位置に置く |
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
  - 組み立て STEP に入っていなくても、ガイドが前のガイドの上に作るときは、その部品を足す。例えば、アームの STEP には背面のブレッドボードの部品がないが、アームは smabo-mcu の上に作るので足す。
- **穴をふさぐ板（`half_wall_plate` を2枚で1つの穴）は、物理的にはめられる所だけに付ける。** 上に付く物（アームの土台、LiDAR）がある所や、横にハンドが付く所には付けない。
- **買う部品は、作り手の 3D モデルがあればそれを使い、なければ作り手の図面や仕様の数字で作る。** 推測で寸法を決めない。使った出典は、`render_guides.py` の先頭と下の表に書く。
  - 3D モデルは、サイトで公開してよいライセンスの物だけ使う。ライセンスの書かれていない物や、同じライセンスでの公開を求める物（CC-BY-SA など）は使わない。
  - 取り込むときは、`fetch_vendor.sh` に足し、`export_vendor.py` で STL にして、`render_guides.py` の `vmodel` で置く。色は `parts.json` の種類で分ける。
  - ライセンスが求める表示は、3D ファイルの著作権の欄（`export_copyright`）と、`astro/public/images/design/robots/THIRD_PARTY_NOTICES.txt` に書く。使うガイドは `VENDOR_USED` に足す。
  - ガイドのパーツ一覧のリンク先が Amazon のときは、自動では読めない。同じ型番を、作り手のページで探す。
  - 数字が見つからない物は、ガイドの写真に合わせて形を描き、下の表にそう書く。
  - 形は箱で済ませず、見える所（軸の平らな面、ねじ穴、ピン、コネクター、チップ、ブレッドボードの穴）まで描く。
- **データシートの寸法図は、画像として見て読む。** 文字だけ取り出すと、図の数字が抜ける。
- **部品は、実際に付ける所に置く。** 止める部品（stopper、stand）の面に、裏や底をぴったり付ける。宙に浮かせない。止める部品に部品が入るくぼみや溝があるときは、その形と位置を STL から測って合わせ、止める部品から部品が突き出ないようにする。例えば、ミニブレッドボードは、`mini_bread_board_stand` の L 字のへこみに、裏を両面テープで貼る（裏が板の面、底が下の出っ張りの上）。
- **基板は、ガイドの組み立て写真（`mcu-assembly-points.jpg`）と、止める部品（stopper）の位置に合わせる。** 寸法は近い値でよい。配線は描かない。そのガイドで使わない基板は描かない（例：PCA9685 はハンド・首振り・アームだけ）。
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
| ESP32-DevKitC | 基板 48.2、アンテナまで 54.4、幅 27.9、19 ピン × 2 | [Espressif の寸法図](https://docs.espressif.com/projects/esp-idf/en/v5.2.2/mcu/hw-reference/mcu/get-started-devkitc.html)。Espressif の 3D はモジュールだけで CC-BY-SA なので使わない |
| ブレッドボード SAD-101 | 83 × 52 × 9 mm、穴 2.54 mm おき | [サンハヤト](https://shop.sunhayato.co.jp/en/products/sad-101) |
| SG90 | 22.8 × 12.6 × 26.7 mm、耳の幅 32.2 | [秋月電子](https://akizukidenshi.com/catalog/g/gM-08761/) |
| タイヤ | 直径 65・幅 26 mm | 数字の出典なし。ガイドの写真に合わせた |
| ミニブレッドボード・TB6612FNG | 170 穴、スタンドに合わせた大きさ。TB6612FNG は 8 ピン × 2 | 数字の出典なし（リンク先が Amazon で読めない） |
| どこでもキャスターS | 止める部品から床までの高さで描いた | 数字の出典なし |
| LD19 | 38 × 38 mm の土台と丸い頭 | `render_parts.py` と同じ。Waveshare の 3D はライセンスが書かれていないので使わない |

## 紹介の動画

smabo がスマホを付けて、ガイドの形に変わりながら動く、30 秒ほどの動画です。ガイドの 3D（`make_guides.sh` で作る `.work/g_<ガイド>.glb`）を、机の上に並べて動かします。

```bash
tools/robot-figures/make_intro.sh          # .work/intro/smabo_intro.mp4 と、編集用の smabo_intro.blend
RES=50 tools/robot-figures/make_intro.sh   # 半分の大きさで、早く見る
```

| ファイル | 役割 |
| --- | --- |
| `make_intro.py` | 場面を組み立てて `smabo_intro.blend` に保存する（Blender）。`render` を付けると 3D の絵も書き出す |
| `make_intro.sh` | 上を動かし、3D の絵を 2 つ同時に書き出してから、字幕を重ねて動画にする |
| `intro_common.py` | 動画どうしで同じ物: ロボットの読み込みと動く所の支点、机と背景、光とカメラ、字幕、書き出しの設定 |
| `make_clip.py`・`make_clip.sh` | 1 つのことだけを見せる短い動画（下の「短い動画」） |
| `make_teaser.py` | 最初に入れる、できることを一画面に並べた動画（下の「全体の動画」） |
| `make_full.py` | 最初の動画・紹介の動画・短い動画を 1 本につなぐ（下の「全体の動画」） |
| `check_overlap.py` | ロボットと机の上の物が、3D で重なっていないかを数コマおきに調べる |
| `make_extend.py` | ナビゲーションと動作計画の動画を、「さらなる機能拡張も」の 1 本にまとめる |
| `collect_movies.sh` | できた動画を、残しておく場所（既定はリポジトリと同じ階層の `smabo-movies/`）に全体の動画の順の名前で写し、一覧（README.md）を作る |
| `vision_frame.py` | センサーの動画で、カメラ映像の中のボールを囲む枠を、コマごとに置く（`make_clip.py` が呼ぶ） |
| `nav_map.py` | ナビゲーションの動画で、ノートパソコンの画面の地図（この机の Nav2 のコストマップ）とナビゲーションのタブの表示を、コマごとに描く（`make_clip.py` が呼ぶ） |
| `intro_faces/` | スマホの画面に貼る表情の絵（smabo-app の `docs/images/face.gif` から取り出した物）と、架空のホーム画面（`home.png`） |
| `intro_screens/` | ノートパソコンの画面に映す smabo-ros の画面（smabo-ros の `docs/images/` から） |

### Blender で直すとき

`.work/intro/smabo_intro.blend` を開きます。シーンは 2 つです。

- `3D`: ロボット・机・カメラ。動きは、ふつうのキーフレームです。
  - コレクション: `smabo`（本体とスマホ）、`形_<ガイド名>`（その形で付く部品）、`机と背景`、`カメラ`
  - 動かす所は、日本語の名前の空のオブジェクトです: `本体`（ロボット全体の位置・高さ・向き）、`スマホ`、`目_左`・`目_右`（まばたき）、`手_左`・`手_右`、`首の台`、`車輪_…`、`アーム_関節1`〜`3`、`LiDAR_頭`、`カメラの台`（カメラがゆっくり回る）、`カメラの的`（カメラが見る所）
  - タイムラインのマーカーが、場面の始まりです。
- `動画`: `3D` の絵の上に、字幕を重ねます。字幕は動画の編集（Video Sequencer）の文字のストリップで、そこで言葉を直せます。

直したら、`3D` を書き出してから（`frames3d/`）、`動画` を書き出します（`smabo_intro.mp4`）。`make_intro.py` を動かし直すと `.blend` を作り直すので、Blender で直した分は消えます。直した `.blend` は別の名前で保存してください。

### 短い動画

紹介の動画に足す前に、1 つのことだけを見せる短い動画として作って確かめます。よければ、紹介の動画に組み込みます。

```bash
tools/robot-figures/make_clip.sh face build llm   # .work/clip_<名前>/clip_<名前>.mp4 と、編集用の .blend
```

`.blend` はリポジトリに入れません（`.work/` は git の対象外です）。直したいときは、スクリプトで `.blend` を作ってから Blender で直します。

| 名前 | 見せること |
| --- | --- |
| `phone` | 全体の動画のオープニング（最初のコマから、smabo の顔と、最後の場面と同じ題名が出ている。smabo は題名の右にいて、まばたきして見回し、笑って跳ねて手を振る。タイムラインで最初のコマがサムネイルになるため） |
| `face` | 表情を変える（アプリの表情の絵を、スマホの画面に順に出す） |
| `build` | 工具なしで組み立てる（カバー、押さえ 4 つ付きのスマホ、穴埋めの板の順に、パチッとはまる。1 つ目はゆっくり、残りは続けて） |
| `llm` | LLM と話す（話しかけると、吹き出しで答えて、少し前に進む） |
| `ros_nav` | ナビゲーション（横のノートパソコンに、この机の地図が smabo-ros の画面で映り、smabo がボトルを 1 つの弧でよけて走り、最後にその場で向きを変えて笑う。速さと回る速さは Nav2 の上限の中） |
| `ros_plan` | 動作計画（ノートパソコンに smabo-ros の 3D ビューが映り、smabo が腕を動かす） |
| `size` | 大きさ（スマホと穴埋めの板を付けた箱に、10 cm の寸法線を 3 本同時に出す） |

表情は、スマホの画面の上の `表情_<名前>` の板で、出す間をキーフレームで決めています。吹き出しは `吹き出し_<名前>` で、文字は Blender の編集モードで打ち直せます。ノートパソコンの画面は、作るときに `screen/####.png` に書き出した連番の絵で、差し替えられます。ナビゲーションは `nav_map.py` が場面から描き、動作計画は ffmpeg で smabo-ros の絵から作ります。

### 全体の動画

短い動画、最初の動画（`make_teaser.py`）、紹介の動画の変形の場面（ハンドからロボットアームまで）、「さらなる機能拡張も」（`make_extend.py`）を、1 本につなぎます。紹介の動画のスマホを付ける場面は `phone` に、最後の場面は `ending`（題名の横の smabo が、まばたきの後にウインクして、首を少し傾けて終わる）に置き換えます。

```bash
Blender -b --factory-startup -P tools/robot-figures/make_teaser.py -- tools/robot-figures/.work   # 最初の動画の .blend
Blender -b --factory-startup -P tools/robot-figures/make_extend.py -- tools/robot-figures/.work   # さらなる機能拡張も（ナビゲーション → 動作計画）の .blend
Blender -b tools/robot-figures/.work/clip_extend/clip_extend.blend -S 動画 -a                    # .work/clip_extend/clip_extend.mp4
Blender -b --factory-startup -P tools/robot-figures/make_full.py -- tools/robot-figures/.work     # 全体の .blend
Blender -b tools/robot-figures/.work/full/smabo_full.blend -S まとめ -a                           # .work/full/smabo_full.mp4
```

先に、紹介の動画と短い動画の 3D の絵を書き出しておきます。どちらも新しく描かず、書き出した絵をつなぐだけです。順番は `make_full.py` の `PIECES` で、Blender ではシーン `まとめ` のストリップを動かして変えられます。

### 英語の動画

`SMABO_LANG=en` を付けると、字幕と 3D の中の言葉（吹き出し・「パチッ」・ノートパソコンの画面）を英語にした動画を、名前の最後に `_en` を付けて作ります。

```bash
SMABO_LANG=en tools/robot-figures/make_clip.sh phone size face ending vision build llm ros_nav ros_plan
SMABO_LANG=en Blender -b --factory-startup -P tools/robot-figures/make_intro.py -- tools/robot-figures/.work
Blender -b tools/robot-figures/.work/intro/smabo_intro_en.blend -S 動画 -a
```

全体の動画（`make_teaser.py`・`make_extend.py`・`make_full.py`）も、`SMABO_LANG=en` を付けて同じ順に動かします。

- 3D の中に言葉がない動画は、日本語の動画の 3D の絵をそのまま使い、字幕だけを替えます。先に日本語の動画を作っておきます。
- 言葉が 3D の中にある `llm`・`ros_nav`・`ros_plan` は、英語の 3D の絵（`frames3d_en/`）を書き出します。`build` の「Snap!」は `frames_snap_en/` です。
- ノートパソコンの画面は、smabo-ros の英語の画面（`intro_screens/screen_nav_en.png`・`screen_plan_en.png`）を使います。
- 英語の言葉は、各スクリプトの `L('日本語','English')` にあります。
- `SMABO_LANG=en tools/robot-figures/collect_movies.sh` で、残しておく場所の `en/` に写します。

### 決まり

- 部品の形は、ガイドの 3D と同じ物を使う（作り直さない）。形を直すときは、`render_guides.py` を直して `make_guides.sh` を動かす。
- 支点や親子のつなぎは、キーフレームを打つ前に作る。打った後につなぐと、そのときの動きの値が混ざって、部品がずれたり大きくなったりする。
- 字幕は 3D の中に置かず、動画の編集で重ねる。3D の中だと、カメラのぼかしでぼける。
- 字幕を 3D のシーンの上に直接重ねると、色の変換の違いで白く飛ぶので、3D は一度絵に書き出してから重ねる。
- 字幕は左下に置き、ロボットに重ならないようにする。字幕を変えたら、`動画` の絵を何コマか書き出して、重なりを確かめる。
- 題は「smabo」と「手のひらサイズのスマホロボット」（`intro_common.py` の `TITLE`・`TAGLINE`）。
- 机の上の物は、smabo（10 cm）の横で本物の大きさにする: ノート B5、鉛筆 17.6 cm、ノートパソコン 13 インチ、ペットボトル 500 ml。
- 動かしたら `check_overlap.py` で、物どうしが重なっていないかを調べる。
- 映画風の色（Filmic）では濃い青が水色に見えるので、サーボの青は動画の中だけ濃くしてある（`intro_common.py`）。
- 首振りの台（pan_stand の左右）は、2 つの足に見えるよう、動画の中だけ、くっついている所に細い濃い線を描いてある（`intro_common.py` の `LEG_SEAM`）。
- 首振りの場面の首は、smabo-mcu のランダム動作と同じ大きさ・速さ・止まり方で動く（`make_intro.py`）。そのため首振りの場面だけ 3 秒長い（`NECK_MORE`）。首振りの後の場面は前と同じ絵になるので、首だけを直したときは、書き出した絵の番号をずらして使える。
