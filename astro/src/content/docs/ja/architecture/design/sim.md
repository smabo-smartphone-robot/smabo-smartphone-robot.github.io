---
title: "smabo-sim"
description: "実機の代わりをするシミュレーターの、中の作りです。"
---

<div class="points">

**要旨**

- smabo-simは実機と同じトピック・同じAPIで話すので、相手からは区別がつかない。

</div>

役割とつなぎ方は、[コンポーネントの役割](/ja/architecture/design/components/)にあります。このページでは、中の作りを書きます。

- **実機と同じもの**: サーバーへの接続、トピック、REST API（`GET/POST /config`、`POST /mode`、`GET /status`。ポート80が使えないときは8080）。そのため、smabo-webとサーバーはシミュレーターと実機を区別しません。
- **スマホなしで試すとき**: PCの `dart run smabo_server` につなぐ。
- **マイコンの写し**: 走行の制御部（`firmware.DriveFirmware`）は、smabo-mcuの `dc_motors.py` の写し。台車の運動学（`firmware.DiffKinematics`）は`drive_diff.py`の写しで、simも左右2輪だけ。写しが元と同じに動くかは、CIがsmabo-mcuも取り込んで確かめる。設定の既定値（`config.DEFAULTS`）は `config.py` の写し。
  `tests/test_firmware_parity.py` が隣にあるsmabo-mcuのファイルを読み込む。既定値と駆動の出力（duty）が一致することを確かめる（smabo-mcuが無いときはskip）。

@fig-f80に、smabo-mcuの写しを示します。

![smabo-mcuのdrive_diff.py・dc_motors.py・config.py・wheel_publisher.pyの写しがsmabo-simのfirmware（DiffKinematics・DriveFirmware）・config・robot.py。tests/test_firmware_parity.pyが両方を読み込んで比べる。smabo-simは実機と同じトピックとRESTでサーバーとつながる](/images/design/sim-copies.drawio.svg)

: smabo-mcuの写し {#fig-f80}

## シミュレーターの中身

@fig-n98に、smabo-simの部品を示します。

![smabo-simは、サーバーにWebSocketでつなぐ2つのかわりを持つ。smabo-mcuのかわりはrobot.py・firmware.py・エンジン（kinematicかmujoco）、smabo-appのかわりはphone/ の顔・声・カメラ・設定。エンジンはワールド（world.py）とモデル（models.py）を使う。HTTPは :80のRESTと :8090の /view・/phone](/images/design/sim-parts.drawio.svg)

: smabo-simの部品 {#fig-n98}

@tbl-n10に、シミュレーターの中身をまとめます。

| 中身 | ファイル（`smabo_sim/` の下） | すること |
|---|---|---|
| マイコンのかわり | `robot.py`・`firmware.py`・`random_motion.py`・`robot_info.py`・`odom.py`・`link.py` | smabo-mcuと同じ接続・トピック・モード・REST。走行の制御、`/odom` と車輪の `/joint_states`、`/emergency_stop` で止めること、サーボの動きはマイコンの写し。速さで動かす関節はなく、`/joint_command` は受けて無視する。時刻だけは、マイコンと違ってホストの時計を使う |
| スマホのかわり | `phone/` | 顔（表情・視線・まばたき・吹き出し）、`/imu/data`・`/gps/fix`、カメラの写真とWebRTCの映像、読み上げ、話しかける（打った文字・合成した声・マイク・WAV）、スマホの `/config` |
| エンジン | `engines/` | 車輪・エンコーダー・LiDAR・サーボで、実際に何が起きるか。@tbl-k67 |
| ワールド | `world.py`・`worlds/room.yaml` | 部屋の形と、画像処理の的。この表のあとで説明 |
| モデル | `models.py` | ロードマップの段階ごとのロボット（phone・base・hand・neck・mobile・encmobile・arm・nav）。選ぶと、その段階にある部品のモードとサーボだけをオンにする |
| HTTP | `http_api.py`・`view.py` | REST（`:80`）はマイコンと同じものだけ。シミュレーターだけのものは `:8090` に分け、3Dの表示 `/view`（モデルの切り替え・的を動かす）と、まねたスマホ `/phone`（画面・カメラ・`POST /phone/speech` で話しかける） |
| 地図の書き出し | `__main__.py`・`world.py` | `smabo-sim export-map <ワールド> -o <名前>` で、ワールドからNav2の地図を作る |
| 画像処理の的 | `scripts/make_vision_targets.py` | ArUco・QRコード・顔の画像を作る |

: シミュレーターの中身 {#tbl-n10}

エンジンは2つあり、ファームウェアの層（何をするように言われたか）はそのままで、何が起きるかだけを替えます（@tbl-k67）。

| | kinematic（既定。速い） | mujoco（物理。追加のライブラリーが要る） |
|---|---|---|
| 車輪 | 目標の速さに一次遅れ（`sim.motor_time_constant`）で近づく | 止まっているときがいちばん強く、全速で0になるDCモーターのトルクで回す。タイヤと床の摩擦で進むので、すべる |
| 壁 | 壁に入る動きはしない。車輪は回り続けるので、オドメトリーがずれる | 接触で止まる。車輪がすべっても、エンコーダーは数え続ける |
| エンコーダー | 車輪の進みに、掛け算のノイズ（`sim.encoder_noise`） | 車輪の関節の実際の回転に、同じノイズ |
| LiDAR | `laser` の位置からワールドに光線を当てる。ノイズ（`sim.lidar_noise`）。当たらなければ0 | 360本の光線を `laser` の面で当てる。車体が傾けば、面も傾く |
| サーボ | 指令の角度にそのままいる。何にもぶつからない | トルクの上限（SG90）がある位置サーボ。棚や床で止まる。`/joint_states` はマイコンと同じく指令の角度 |
| スマホ | なし | 前の持ち手のスマホの画面に顔を出し、前のカメラとIMUを作る |

: エンジンごとの違い {#tbl-k67}

ワールドはYAMLで、`map` の座標（m・度）で形を並べます。

- **形**: `room`（4つの壁）・`box`・`wall`・`cylinder`。LiDARは水平な1つの面しか見ないので、使うのは形の輪郭だけ。
- **高さ**: MuJoCoでは、形ごとの高さ（`height`）も使う。
- **的（`targets`）**: 画像処理の的（柱に貼ったArUco・QRコード・顔の画像と、色の付いた球や箱）。障害物にはならず、横に揺らして追従を試せる。
