---
title: "smabo-ros"
description: "ROS 2のNav2とMoveIt2を、smaboにつなぐコンポーネントです。"
---

<div class="points">

**要旨**

- なくてもsmaboは動く。ナビゲーションと動作計画を使うときだけPCで動かす。
- `server_bridge` がsmaboのサーバーとROS 2の間を通訳する。
- ナビゲーションと動作計画は、自分の画面（`:9091`）から別々に始めて止められる。

</div>

## 全体像

役割とつなぎ方は、[コンポーネントの役割](/ja/architecture/design/components/)にあります。このページでは、中の作りを書きます。

- **サーバーとのつなぎ**: `smabo_ros_bridge` の `server_bridge` がsmabo-appのサーバーにつなぐ。smaboのトピックをROS 2のトピックに変換します（[カチャカ](https://github.com/pf-robotics/kachaka-api)のROS 2ブリッジと同じ考え方）。
- **トピックの名前**: ROS 2でもそのままの名前（`/scan` など）。smabo-rosの操作画面も、rosbridgeにそのままの名前で送る。
- **操作画面**: ナビゲーションと動作計画は、smabo-rosが自分で配る画面（Navigation / Motion Plan、リポジトリーの `web/`）で操作する。
  `ui_server` が画面を `:9091` で配り、画面は同じPCのrosbridge_suite（`:9090`）につなぐ。ブラウザーで `http://<PC のアドレス>:9091/` を開いて使う。

@fig-k30に、全体像を示します。

![server_bridgeがサーバーとWebSocketでつながり、ROS 2へ /scanなどを渡し、/cmd_velや /joint_trajectoryを受け取る。カメラの映像はWebRTCでwebrtc_camera_nodeに届く。操作画面はrosbridge 9090でROS 2とつながる](/images/design/ros-overview.drawio.svg)

: 全体像 {#fig-k30}

## ノード

@tbl-g96に、ノードをまとめます。

| ノード | 役割 |
|---|---|
| `server_bridge` | smabo-appのサーバー ⇄ ROS 2の橋渡し（下の「server_bridgeがすること」） |
| `odom_node` | サーバーが配る `/odom`（smabo-mcuが積分したもの。ROS 2では `/server/odom`）→ ROSの時刻に付け直した `/odom` ＋tf。`odom_source:=ros` では `/joint_states` の車輪の角度と `/mobile_robot_info` から自分で計算 |
| `ui_server` | smabo-rosの操作画面（`web/` をビルドしたもの、`/opt/smabo_ui`）をHTTP（`:9091`）で配る |
| `robot_state_publisher` / `robot_model_server` | URDFの配信と、rosbridge越しのURDF・SRDF・メッシュの提供（`/smabo/get_file`） |
| `robot_manager` | ナビゲーション・動作計画を、操作画面からそれぞれ別々に開始・停止する。動いている機能のモデルを合わせたURDFをrobot_state_publisherに渡し、状態を `/robot/state`（`RobotState`）で知らせる。指令はサービス（`/robot/start_stack`・`/robot/stop_stack`・`/robot/reload_stack`・`/robot/set_model`）で受け、終わってから結果を返す |
| `stack_runner` | nav・planのコンテナの中で、開始された機能（Nav2・MoveIt2）を、その機能のモデルで起動・停止する |
| `nav_manager` | Navigationの中で、SLAM（Cartographer）と地図上の自己位置推定（AMCL）を切り替え、地図を保存。指令はサービス（`/nav/start_mapping`・`/nav/save_map`・`/nav/start_navigation`・`/nav/stop`）で受け、終わってから結果を返す |
| `servo_trajectory_bridge` | MoveIt2の軌道を `/joint_trajectory` としてマイコンへ渡し、`/joint_states` を見て結果を返す。軌道の終わりから2秒以内に、全部の関節が目標の ±0.05 radに入れば成功、入らなければ `GOAL_TOLERANCE_VIOLATED`。知らない関節の指令は `INVALID_JOINTS` |
| `llm_tools` | Nav2・MoveIt2を、smabo-appのLLMのツールとして登録する |
| `webrtc_camera_node` | smabo-appのWebRTC映像を終端し、`sensor_msgs/Image`（`/camera/image_raw`）と `sensor_msgs/CameraInfo`（`/camera/camera_info`）を出す（自分のノードで画像を扱うための入口）。frameは `camera_optical_frame` |

: ノード {#tbl-g96}

### server_bridgeがすること

smabo-appのサーバー ⇄ ROS 2。

- **サーバー → ROS 2**: 受けたトピックをそのままの名前（`/scan` など）でpublishする。マイコンとスマホの時刻は、ROSの時刻に換算して付け直す（`clock_sync.py`）。
- **ROS 2 → サーバー**: 次のトピックなどを送る。`/cmd_vel`・`/joint_trajectory`・`/robot_face/expression`・`/robot_face/look_at`・`/speech/say`。
- **読んだ指令**: サーバーから読んだロボットとappへの指令（誰が送ったものでも）は、`/observed/cmd_vel`・`/observed/joint_command` などに出す。元の名前で出すと、ROS 2のノードがもう一度従ってしまうため（見るだけ）。
- **両方へ流すトピック**: `/emergency_stop` と `/speech_to_text` は、同じ名前でROS 2に出し、ROS 2から送り返しもする。自分で出したものが戻ってきたときは、送り返さない（`EchoGuard`）。
- **アクションとサービス**: アクション `/smabo/say`・`/smabo/set_expression`（結果の返る指令）を持つ。設定のサービス `/smabo/mcu/get_config` など（サーバーの `/devices/…` を通る）も持つ。
- **ほかの機器**: 自分のROS 2ドライバーを持つ台車・アームは、そのロボットの情報を `/mobile_robot_info`・`/joint_info` で送る。これでロボットの機器になる（`device_link.py`）。ROS 2で出した `/cmd_vel`・`/joint_trajectory` は、サーバーへ送るほかに、そのドライバーにも渡す。
- **ツール**: ROS 2のノードが `/tools/list` に出したツールも、まとめてサーバーへ送る。
- **切れたとき**: `retry_s`（既定2秒）ごとにつなぎ直す。

@fig-d97に、server_bridgeがすることを示します。

![smabo-webの /cmd_velはサーバーからsmabo-mcuに届いて走る。server_bridgeもそれを読むが、元の名前のROS 2の /cmd_velに出すと、Nav2の指令と見分けがつかず、台車のドライバーなどがもう一度走らせてしまう。/observed/cmd_velに出せば見るだけで、どのノードも従わない](/images/design/ros-observed.drawio.svg)

: server_bridgeがすること {#fig-d97}

## コンテナと、機能の開始・停止

smabo-rosは **core**・**nav**（Nav2）・**plan**（MoveIt2）の3つのコンテナに分かれ、どれも起動したままです。
ナビゲーションと動作計画は、操作画面の各タブで別々に開始・停止します。片方を開始しても、もう片方は止まらないので、
片方だけでも両方同時にでも動かせます。

それぞれ自分で使うモデル（`smabo_description/robots/<名前>.yaml`：既定は
ナビゲーションが `mobile`、動作計画が `arm`。自分で書いたファイルも可）で起動します。

- coreの `robot_manager` は、動いている機能のモデルを合わせたURDF（両方なら `mobile + arm`）をrobot_state_publisherに渡す。
- nav・planのコンテナの `stack_runner` は `/robot/state` を見て、開始された機能を子プロセスで起動・停止する。
- MoveItは、自分のモデルのURDF・SRDFで計画する。

台車とアームを両方持つモデル（モバイルマニピュレーター）を作れば、両方の機能で
そのモデルを選んで、1つのモデルで両方を動かせます。起動したときは `SMABO_ROBOT` のモデルで、そのモデルにある機能が
すぐ動きます。どちらか一方のコンテナだけ（`docker compose up core nav`）でも動きます（@fig-j49）。

![操作画面からの開始・停止をcoreコンテナのrobot_managerが受け、/robot/stateでnavとplanのコンテナのstack_runnerに伝える。navではNav2とnav_manager（Cartographerかmap_serverとAMCL）が動く。planではmove_groupとservo_trajectory_bridgeが動く](/images/design/ros-containers.drawio.svg)

: コンテナと、機能の開始・停止 {#fig-j49}

コンテナは同じホストネットワークでROS 2（DDS）を話します。
navコンテナの中のSLAMとAMCLの切り替えは `nav_manager` が子プロセス（`child_process.py` の
`start_group` / `stop_group`）で行います。プロセスグループ全体にSIGINT → SIGTERM → SIGKILLを
段階的に送り、古いノードが消えてから次を起動します。

## 速さ・大きさの上限の合わせ方

ロボットの速さ・大きさ・関節の範囲は、マイコンの設定の1か所に書きます。サーバーがそれを `/mobile_robot_info`・`/joint_info` にして知らせます。
smabo-rosは機能を開始するときに取り込みます（`robot_limits.py`）（@tbl-h23）。

| 値 | 使う値 |
|---|---|
| Nav2の速さ | `nav2_params.yaml` とロボットの上限の遅いほう |
| `robot_radius` | 本体のほうが大きければ本体に合わせる |
| URDFとMoveItの関節の範囲 | ロボットの値 |
| 関節の速さ | 遅いほう |

: 速さ・大きさの上限の合わせ方 {#tbl-h23}

- ファイルに残すのは、走り方の調整と、ロボットがつながっていないときの値。
- 動いている間に設定が変わっても、走行中に止めないように起動し直さず、警告を出す。
- アップロードしたパッケージはそのまま使う。

## ロボットのパッケージ

smaboの部品で組んだロボットではなく、自分のURDFやMoveIt・Nav2の設定を持つロボットもあります。そうしたロボットは、必要なファイルをまとめたzipで使います（@fig-d96）。
zipは、操作画面のMotion Plan・Navigationタブから送ります（`ui_server.py`）。確かめるのは`robot_package_check.py`、保存するのは`robot_package.py`です。保存したパッケージから関節の範囲やMoveIt・Nav2の設定を作るのは、`robot_package_launch.py`です。

![操作画面からzipをui_serverに送り、robot_package_check.pyが確かめる。そろっていればrobot_package.pyが ~/smabo-robot/<名前>/ と <名前>.yamlに保存し、robot_managerがモデルに選ぶ・読み直す。robot_managerと起動ファイルは、robot_package_launch.pyで関節の範囲やMoveIt・Nav2の設定を作る。合わなければ保存せず、足りないもの・合わないものを画面に出す](/images/design/robot-package.drawio.svg)

: パッケージを送るときの流れ {#fig-d96}

@tbl-g82に、パッケージのAPIをまとめます。

| API（`:9091`） | すること |
|---|---|
| `GET /api/robots` | 送ったパッケージの一覧 |
| `POST /api/robots/<名前>?kind=plan` または `kind=nav` | zipを確かめ、そろっていれば保存する。`&connection=driver` は、自分のROS 2ドライバーを持つロボット |
| `DELETE /api/robots/<名前>` | 消す |

: パッケージのAPI {#tbl-g82}

@tbl-n8に、機能ごとに要るファイルをまとめます。

| 機能 | 要るファイル |
|---|---|
| 動作計画（`plan`） | URDF（`.urdf` か `.xacro`）、SRDF、`kinematics.yaml`、`joint_limits.yaml`、`moveit_controllers.yaml`。`ompl_planning.yaml` は任意 |
| ナビゲーション（`nav`） | URDF、`nav2_params.yaml`、SLAMの設定（Cartographerの `.lua` かslam_toolboxの `.yaml`） |

: 機能ごとに要るファイル {#tbl-n8}

- **ファイルの見つけ方**: URDF・SRDFは拡張子で、`.yaml`・`.lua` は中身（`bt_navigator` や `kinematics_solver` などの項目）で、どの役のファイルかを決める。`.urdf` がなければ、ほかのxacroから読み込まれていない `.xacro` をURDFにする。同じ役のファイルが2つあると、どちらを使うか決められないので断る。zipの中身が1つのフォルダーに入っているときは、そのフォルダーを外して読む。
- **断るもの**:
  - 足りないファイル
  - SRDFのグループの関節・リンク・グループが、URDFやSRDFにない
  - `kinematics.yaml` のグループがSRDFにない
  - コントローラーの欠け・型の違い・動かせない関節の使用
  - URDFの使うメッシュがzipにない
  - `nav` で、URDFに `base_link` がない（smaboのオドメトリーが動かすリンク）
- **警告だけのもの**:
  - `joint_limits.yaml` の関節がURDFにない
  - `nav` で、URDFに `laser` がない（マイコンのLiDARは `/scan` を `laser` で送る）
  - `nav2_params.yaml` のframeがURDFにない
  - `scan_topic` が `/scan` でない
  - `nav2_params.yaml` が読む絶対パスの `.xml`
- **名前**: 英数字・`_`・`-` の40文字まで。smabo自身のモデルの名前と、もう一方の機能で使っている名前は使えない。
- **動かし方（`connection`）**: 既定の `servo` は、アームをマイコンのサーボで動かす。コントローラーは `FollowJointTrajectory` だけで、`servo_trajectory_bridge` が受ける。
  `driver` は、ロボット自身のROS 2ドライバーで動かす。`plan` ではドライバーが `FollowJointTrajectory`・`GripperCommand` のアクションを出す。`nav` ではドライバーが `/robot/cmd_vel` を受けて `/odom` を出す。
  `robot_manager` が `/robot/driver` で知らせ、`server_bridge` がそのロボットをサーバーの機器としてつなぐ。
- **保存**: 一時フォルダーに書き出して確かめ、通ったら前のものと入れ替える。`~/smabo-robot/<名前>.yaml` には、どの役にどのファイルを使うかを書く。
- **使い方**: その機能のモデルに、この名前を選ぶ（`/robot/set_model`）。送り直したときは `/robot/reload_stack` で読み直し、動いていれば起動し直す。

## 操作画面のNavigationタブ

Navigationタブは、地図を作る **SLAM** と、保存した地図の上で動く **Navigation** の2つのサブタブに分かれます。
どちらもsmabo-rosのnavコンテナ（Nav2）を使い、3Dビューは共通です（@fig-f29）。

![Navigationタブは、SLAM（開始・停止、地図の保存）とNavigation（地図を選ぶ、開始・停止）に分かれ、もう片方が動いていれば止めてよいか確かめる。下の3Dビューは共通](/images/design/nav-tab.drawio.svg)

: Navigationタブの画面 {#fig-f29}

@tbl-n88に、Navigationタブの部分と動きをまとめます。

| 部分 | 動き |
|---|---|
| Start / Stop | 1つのボタン。そのサブタブの側（SLAMか地図ナビ）が動いていればStop、止まっていればStart。Nav2が動いていないとき（Nav2を開始していない・navコンテナがない）と、nav_managerの処理中は押せない |
| 起動の仕方 | Nav2は、「Nav2を開始」してから止めるまで、navコンテナで動いている。サービス `/nav/start_mapping`（SLAM）・`/nav/start_navigation`（地図ナビ）・`/nav/stop`（止める）で、Nav2を止めずに切り替える |
| 切り替えの確認 | もう片方が動いているときは`Stop it and start …?`と確認してから切り替える（SLAMを止めると保存していない地図は消える） |
| Save | サービス `/nav/save_map` を呼び、成功（`success`）が返ったらSLAMを止める（`/nav/stop`）。失敗したらSLAMを続ける |
| 矢印ツール | SLAM中は出さない（SLAMが自分で位置を推定する）。Cancel goalはNav2 Goalを送ってから、着く・断られる・取り消すまでの間だけ押せる |
| Display | レイヤー（Map・Global / Local costmap・Plan・Footprint・Particles・Scan・Robot）。Particlesは既定で非表示 |

: Navigationタブの部分と動き {#tbl-n88}

## Navigationの起動と、SLAM / 地図ナビの切り替え

切り替えの流れは、次のとおりです。

1. navコンテナの `stack_runner` は、「Nav2を開始」されるとNav2を動かす。`nav_manager` は何も始めずに待ちます（`off`）。
2. `SMABO_MAP` に地図の名前を渡したときは、最初に起動したときだけ、その地図でAMCLを始めます（`nav.launch.py` の `map` 引数。`slam:=true` ならSLAM）。
3. その後の開始・切り替え・停止は `nav_manager`（サービス `/nav/…`）が担い、Nav2は動かしたまま。地図が無ければ何も止めずに `no such map` を返す。

@fig-c51に、Navigationの状態を示します。

![停止・mapping・navigationのどれか1つになる。/nav/start_mappingでmapping、/nav/start_navigationでnavigationへ移り、/nav/stopで停止に戻る。mappingからnavigationへは、同じ地図なら位置を引き継ぐ](/images/design/nav-state.drawio.svg)

: Navigationの状態 {#fig-c51}

smabo-rosの操作画面のSLAMタブで保存したときの流れは@fig-e18のとおりです。

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-rosの操作画面（SLAMタブ）
    participant nm as nav_manager

    web-&gt;&gt;nm: サービス /nav/save_map（name: room_1）
    Note over nm: map_saver_cliでroom_1.yaml / .pgmを書く
    alt保存できた
        nm--&gt;&gt;web: success: true
        web-&gt;&gt;nm: サービス /nav/stop
        Note over web: Navigationタブでroom_1を選んでStart Navigation
    else失敗
        nm--&gt;&gt;web: success: false、message: "save failed: …"
        Note over web: SLAMは続ける（地図を失わない）
    end
</pre>

: 地図を保存するときの流れ {#fig-e18}

## カメラの映像

カメラ映像はWebSocketを**バイパス**します。映像を `/camera/image/compressed`（base64 JSON）として通すと、リアルタイム性が落ちるためです。

- smabo-rosは **WebRTC 終端ノード**（`webrtc_camera_node`）を持つ。smabo-appからのWebRTC映像を終端してフレームを取り出す。それを**ネイティブ ROS の `sensor_msgs/Image`（`/camera/image_raw`）として DDS に publish** する。
- WebRTCのシグナリング（`/webrtc/*`、小さいメッセージ）は、サーバーと `server_bridge` を通る。

## DDSの設定

コンテナ内のDDS（Fast DDS）はUDPだけを使い、共有メモリーのトランスポートは使いません（`docker/fastdds_udp.xml`）。

> 共有メモリー（SHM）を使うと、ノードの再起動を繰り返したときに残った共有メモリーのせいで、ノードの
> 送信が止まる（デッドロックする）ことがありました。`FASTRTPS_DEFAULT_PROFILES_FILE` で UDP だけのプロファイルを
> 既定にし、コンテナの起動時に `/dev/shm` の Fast DDS のファイルを消します。

Nav2の値を変えた理由と、測定の結果は、[smabo-ros の調整](/ja/architecture/design/smabo-ros-tuning/)にあります。
