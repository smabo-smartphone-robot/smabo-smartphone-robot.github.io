---
title: "smabo-ros"
description: "ROS 2 の Nav2 と MoveIt2 を、smabo につなぐ部品です。"
---

<div class="points">

**要点**

- なくても smabo は動く。ナビゲーションと動作計画を使うときだけ PC で動かす。
- `hub_bridge` が smabo のサーバーと ROS 2 の間を通訳する。
- ナビゲーションと動作計画は、自分の画面（`:9091`）から別々に始めて止められる。

</div>

## 全体像

ROS 2 が必要な機能（Nav2・MoveIt2）のための、任意のコンポーネントです（ROS 2 Jazzy、Docker、PC）。
`smabo_ros_bridge` の `hub_bridge` が smabo-app のサーバーにつなぎ、
smabo のトピックを ROS 2 のトピックに変換します（[カチャカ](https://github.com/pf-robotics/kachaka-api)の ROS 2 ブリッジと同じ考え方）。
ナビゲーションと動作計画は、smabo-ros が自分で配る画面（Navigation / Motion Plan、リポジトリの `web/`）で操作します。
`ui_server` が画面を `:9091` で配り、画面は同じ PC の rosbridge_suite（`:9090`）につなぎます。
ブラウザで `http://<PC のアドレス>:9091/` を開いて使います。
トピックは ROS 2 でもそのままの名前（`/scan` など）で、smabo-ros の操作画面も rosbridge にそのままの名前で送ります。

![hub_bridge がサーバーと WebSocket でつながり、ROS 2 へ /scan などを渡し、/cmd_vel や /joint_trajectory を受け取る。カメラの映像は WebRTC で webrtc_camera_node に届く。操作画面は rosbridge 9090 で ROS 2 とつながる](/images/design/ros_overview.drawio.svg)

## ノード

| ノード | 役割 |
|---|---|
| `hub_bridge` | smabo-app のサーバー ⇄ ROS 2 の橋渡し（下の「hub_bridge がすること」） |
| `odom_node` | サーバーの `/odom`（ROS 2 では `/server/odom`）→ ROS の時刻に付け直した `/odom` ＋ tf。`odom_source:=ros` では `/wheel_vels` と `/mobile_robot_info` から自分で計算 |
| `ui_server` | smabo-ros の操作画面（`web/` をビルドしたもの、`/opt/smabo_ui`）を HTTP（`:9091`）で配る |
| `robot_state_publisher` / `robot_model_server` | URDF の配信と、rosbridge 越しの URDF・SRDF・メッシュの提供（`/smabo/get_file`） |
| `robot_manager` | ナビゲーション・動作計画を、操作画面からそれぞれ別々に開始・停止する。動いている機能のモデルを合わせた URDF を robot_state_publisher に渡し、状態を `/robot/state`（`RobotState`）で知らせる。指令はサービス（`/robot/start_stack`・`/robot/stop_stack`・`/robot/reload_stack`・`/robot/set_model`）で受け、終わってから結果を返す |
| `stack_runner` | nav・plan のコンテナの中で、開始された機能（Nav2・MoveIt2）を、その機能のモデルで起動・停止する |
| `nav_manager` | Navigation の中で、SLAM（Cartographer）と地図上の自己位置推定（AMCL）を切り替え、地図を保存。指令はサービス（`/nav/start_mapping`・`/nav/save_map`・`/nav/start_navigation`・`/nav/stop`）で受け、終わってから結果を返す |
| `servo_trajectory_bridge` | MoveIt2 の軌道を `/joint_trajectory` として ESP32 へ渡し、`/joint_states` を見て結果を返す。軌道の終わりから 2 秒以内に、全部の関節が目標の ±0.05 rad に入れば成功、入らなければ `GOAL_TOLERANCE_VIOLATED`。知らない関節の指令は `INVALID_JOINTS` |
| `llm_tools` | Nav2・MoveIt2 を、smabo-app の LLM のツールとして登録する |
| `webrtc_camera_node` | smabo-app の WebRTC 映像を終端し、`sensor_msgs/Image`（`/camera/image_raw`）と `sensor_msgs/CameraInfo`（`/camera/camera_info`）を出す（自分のノードで画像を扱うための入口）。frame は `camera_optical_frame` |

### hub_bridge がすること

smabo-app のサーバー ⇄ ROS 2。

- **サーバー → ROS 2**: 受けたトピックをそのままの名前（`/scan` など）で publish する。ESP32 とスマホの時刻は、ROS の時刻に換算して付け直す（`clock_sync.py`）。
- **ROS 2 → サーバー**: `/cmd_vel`・`/joint_trajectory`・`/robot_face/expression`・`/robot_face/look_at`・`/speech/say` などを送る。
- **読んだ指令**: サーバーから読んだロボットと app への指令（誰が送ったものでも）は、`/observed/cmd_vel` などに出す。元の名前で出すと、ROS 2 のノードがもう一度従ってしまうため（見るだけ）。
- **アクションとサービス**: アクション `/smabo/say`・`/smabo/set_expression`（結果の返る指令）と、設定のサービス `/smabo/esp32/get_config` など（サーバーの `/devices/…` を通る）も持つ。
- **ほかの機器**: 自分の ROS 2 ドライバーを持つ台車・アームは、そのロボットの情報を `/mobile_robot_info`・`/joint_info` で送り、ロボットの機器になる（`device_link.py`）。ROS 2 で出した `/cmd_vel`・`/joint_trajectory` は、サーバーへ送るほかに、そのドライバーにも渡す。
- **ツール**: ROS 2 のノードが `/tools/list` に出したツールも、まとめてサーバーへ送る。
- **切れたとき**: `retry_s`（既定 2 秒）ごとにつなぎ直す。

![smabo-web の /cmd_vel はサーバーから smabo-esp32 に届いて走る。hub_bridge もそれを読むが、元の名前の ROS 2 の /cmd_vel に出すと、Nav2 の指令と見分けがつかず、台車のドライバーなどがもう一度走らせてしまう。/observed/cmd_vel に出せば見るだけで、どのノードも従わない](/images/design/ros_observed.drawio.svg)

## コンテナと、機能の開始・停止

smabo-ros は **core**・**nav**（Nav2）・**plan**（MoveIt2）の 3 つのコンテナに分かれ、どれも起動したままです。
ナビゲーションと動作計画は、操作画面の各タブで別々に開始・停止します。片方を開始しても、もう片方は止まらないので、
片方だけでも両方同時にでも動かせます。

それぞれ自分で使うモデル（`smabo_description/robots/<名前>.yaml`：既定は
ナビゲーションが `mobile`、動作計画が `arm`。自分で書いたファイルも可）で起動します。

core の `robot_manager` は、
動いている機能のモデルを合わせた URDF（両方なら `mobile + arm`）を robot_state_publisher に渡し、nav・plan の
コンテナの `stack_runner` は `/robot/state` を見て、開始された機能を子プロセスで起動・停止します。MoveIt は自分の
モデルの URDF・SRDF で計画します。

台車とアームを両方持つモデル（モバイルマニピュレータ）を作れば、両方の機能で
そのモデルを選んで、1 つのモデルで両方を動かせます。起動したときは `SMABO_ROBOT` のモデルで、そのモデルにある機能が
すぐ動きます。どちらか一方のコンテナだけ（`docker compose up core nav`）でも動きます。

![操作画面からの開始・停止を core コンテナの robot_manager が受け、/robot/state で nav と plan のコンテナの stack_runner に伝える。nav では Nav2 と nav_manager（Cartographer か map_server と AMCL）、plan では move_group と servo_trajectory_bridge が動く](/images/design/ros_containers.drawio.svg)

コンテナは同じホストネットワークで ROS 2（DDS）を話します。
nav コンテナの中の SLAM と AMCL の切り替えは `nav_manager` が子プロセス（`child_process.py` の
`start_group` / `stop_group`）で行います。プロセスグループ全体に SIGINT → SIGTERM → SIGKILL を
段階的に送り、古いノードが消えてから次を起動します。

## 速さ・大きさの上限の合わせ方

ロボットの速さ・大きさ・関節の範囲は、ESP32 の設定の 1 か所に書きます。サーバーがそれを `/mobile_robot_info`・`/joint_info` にして知らせ、
smabo-ros は機能を開始するときに取り込みます（`robot_limits.py`）。Nav2 の速さは `nav2_params.yaml` とロボットの上限の遅いほう、
`robot_radius` は本体のほうが大きければ本体に合わせ、URDF と MoveIt の関節の範囲はロボットの値、関節の速さは遅いほうです。
ファイルに残すのは、走り方の調整と、ロボットがつながっていないときの値です。動いている間に設定が変わっても、走行中に止めないように
起動し直さず、警告を出します。アップロードしたパッケージはそのまま使います。

## ロボットのパッケージ

smabo の部品で組んだロボットではなく、自分の URDF や MoveIt・Nav2 の設定を持つロボットは、必要なファイルをまとめた zip を
操作画面の Motion Plan・Navigation タブから送って使います（`ui_server.py`・`robot_package.py`）。

![操作画面から zip を ui_server に送り、robot_package.py が確かめる。そろっていれば ~/smabo-robot/<名前>/ と <名前>.yaml に保存し、robot_manager がモデルに選ぶ・読み直す。合わなければ保存せず、足りないもの・合わないものを画面に出す](/images/design/robot_package.drawio.svg)

| API（`:9091`） | すること |
|---|---|
| `GET /api/robots` | 送ったパッケージの一覧 |
| `POST /api/robots/<名前>?kind=plan` または `kind=nav` | zip を確かめ、そろっていれば保存する。`&connection=driver` は、自分の ROS 2 ドライバーを持つロボット |
| `DELETE /api/robots/<名前>` | 消す |

| 機能 | 要るファイル |
|---|---|
| 動作計画（`plan`） | URDF（`.urdf` か `.xacro`）、SRDF、`kinematics.yaml`、`joint_limits.yaml`、`moveit_controllers.yaml`。`ompl_planning.yaml` は任意 |
| ナビゲーション（`nav`） | URDF、`nav2_params.yaml`、SLAM の設定（Cartographer の `.lua` か slam_toolbox の `.yaml`） |

- **ファイルの見つけ方**: URDF・SRDF は拡張子で、`.yaml`・`.lua` は中身（`bt_navigator` や `kinematics_solver` などの項目）で、どの役のファイルかを決めます。`.urdf` がなければ、ほかの xacro から読み込まれていない `.xacro` を URDF にします。同じ役のファイルが 2 つあると、どちらを使うか決められないので断ります。zip の中身が 1 つのフォルダに入っているときは、そのフォルダを外して読みます。
- **断るもの**: 足りないファイル、SRDF のグループの関節・リンク・グループが URDF や SRDF にない、`kinematics.yaml` のグループが SRDF にない、コントローラーがない・型が違う・動かせない関節を使う、URDF が使うメッシュが zip にない、`nav` で URDF に `base_link` がない（smabo のオドメトリが動かすリンク）。
- **警告だけのもの**: `joint_limits.yaml` の関節が URDF にない、`nav` で URDF に `laser` がない（ESP32 の LiDAR は `/scan` を `laser` で送る）、`nav2_params.yaml` の frame が URDF にない、`scan_topic` が `/scan` でない、`nav2_params.yaml` が読む絶対パスの `.xml`。
- **名前**: 英数字・`_`・`-` の 40 文字まで。smabo 自身のモデルの名前と、もう一方の機能で使っている名前は使えません。
- **動かし方（`connection`）**: 既定の `servo` は、アームを ESP32 のサーボで動かします（コントローラーは `FollowJointTrajectory` だけで、`servo_trajectory_bridge` が受けます）。
  `driver` は、ロボット自身の ROS 2 ドライバーで動かします。`plan` ではドライバーが `FollowJointTrajectory`・`GripperCommand` のアクションを出し、`nav` ではドライバーが `/robot/cmd_vel` を受けて `/odom` を出します。
  `robot_manager` が `/robot/driver` で知らせ、`hub_bridge` がそのロボットをサーバーの機器としてつなぎます。
- **保存**: 一時フォルダに書き出して確かめ、通ったら前のものと入れ替えます。`~/smabo-robot/<名前>.yaml` には、どの役にどのファイルを使うかを書きます。
- **使い方**: その機能のモデルに、この名前を選びます（`/robot/set_model`）。送り直したときは `/robot/reload_stack` で読み直し、動いていれば起動し直します。

## 操作画面の Navigation タブ

Navigation タブは、地図を作る **SLAM** と、保存した地図の上で動く **Navigation** の 2 つのサブタブに分かれます。
どちらも smabo-ros の nav コンテナ（Nav2）を使い、3D ビューは共通です。

![Navigation タブは、SLAM（開始・停止、地図の保存）と Navigation（地図を選ぶ、開始・停止）に分かれ、もう片方が動いていれば止めてよいか確かめる。下の 3D ビューは共通](/images/design/nav_tab.drawio.svg)

| 部分 | 動き |
|---|---|
| Start / Stop | 1 つのボタン。そのサブタブの側（SLAM か地図ナビ）が動いていれば Stop、止まっていれば Start。Nav2 が動いていないとき（Nav2 を開始していない・nav コンテナがない）と、nav_manager の処理中は押せない |
| 起動の仕方 | Nav2 は、「Nav2 を開始」してから止めるまで、nav コンテナで動いている。サービス `/nav/start_mapping`（SLAM）・`/nav/start_navigation`（地図ナビ）・`/nav/stop`（止める）で、Nav2 を止めずに切り替える |
| 切り替えの確認 | もう片方が動いているときは「Stop it and start …?」と確認してから切り替える（SLAM を止めると保存していない地図は消える） |
| Save | サービス `/nav/save_map` を呼び、成功（`success`）が返ったら SLAM を止める（`/nav/stop`）。失敗したら SLAM を続ける |
| 矢印ツール | SLAM 中は出さない（SLAM が自分で位置を推定する）。Cancel goal は Nav2 Goal を送ってから、着く・断られる・取り消すまでの間だけ押せる |
| Display | レイヤー（Map・Global / Local costmap・Plan・Footprint・Particles・Scan・Robot）。Particles は既定で非表示 |

## Navigation の起動と、SLAM / 地図ナビの切り替え

nav コンテナの `stack_runner` は、「Nav2 を開始」されると Nav2 を動かし、`nav_manager` は何も始めずに待ちます（`off`）。
`SMABO_MAP` に地図の名前を渡すと、最初に起動したときだけ、その地図で AMCL を始めます（`nav.launch.py` の `map` 引数。`slam:=true` なら SLAM）。
その後の開始・切り替え・停止は `nav_manager`（サービス `/nav/…`）が担い、Nav2 は動かしたままです。
地図が無ければ何も止めずに `no such map` を返します。

![停止・mapping・navigation のどれか 1 つになる。/nav/start_mapping で mapping、/nav/start_navigation で navigation へ移り、/nav/stop で停止に戻る。mapping から navigation へは、同じ地図なら位置を引き継ぐ](/images/design/nav_state.drawio.svg)

smabo-ros の操作画面の SLAM タブで保存したときの流れ:

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-ros の操作画面（SLAM タブ）
    participant nm as nav_manager

    web-&gt;&gt;nm: サービス /nav/save_map（name: room_1）
    Note over nm: map_saver_cli で room_1.yaml / .pgm を書く
    alt 保存できた
        nm--&gt;&gt;web: success: true
        web-&gt;&gt;nm: サービス /nav/stop
        Note over web: Navigation タブで room_1 を選んで Start Navigation
    else 失敗
        nm--&gt;&gt;web: success: false、message: "save failed: …"
        Note over web: SLAM は続ける（地図を失わない）
    end
</pre>

## カメラの映像

カメラ映像は WebSocket を**バイパス**します。映像を
`/camera/image/compressed`（base64 JSON）として通すとリアルタイム性が落ちます。そこで
smabo-ros は **WebRTC 終端ノード**（`webrtc_camera_node`）を持ち、smabo-app からの WebRTC 映像を
終端してフレームを取り出し、**ネイティブ ROS の `sensor_msgs/Image`（`/camera/image_raw`）として DDS に publish** します。
WebRTC のシグナリング（`/webrtc/*`、小さいメッセージ）は、サーバーと `hub_bridge` を通ります。

## DDS の設定

コンテナ内の DDS（Fast DDS）は UDP だけを使い、共有メモリのトランスポートは使いません（`docker/fastdds_udp.xml`）。

> 共有メモリ（SHM）を使うと、ノードの再起動を繰り返したときに残った共有メモリのせいで、ノードの
> 送信が止まる（デッドロックする）ことがありました。`FASTRTPS_DEFAULT_PROFILES_FILE` で UDP だけのプロファイルを
> 既定にし、コンテナの起動時に `/dev/shm` の Fast DDS のファイルを消します。

Nav2 の値を変えた理由と、測定の結果は、[smabo-ros の調整](/architecture/design/smabo-ros-tuning/)にあります。
