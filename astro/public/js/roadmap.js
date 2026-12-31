// smabo — interactive roadmap / skill-tree (no dependencies)
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var GUIDE_DIR = "/guides/";

  // ---- data ------------------------------------------------------------
  // Tabler Icons v3.62.0 (MIT, Copyright (c) 2020-2026 Paweł Kuna), outline, 24×24 grid,
  // except "robot-arm" (Tabler has none) and "pc-smabo" (a PC wired to smabo), drawn for smabo
  // in the same style.
  // Only the paths of the icons used by NODES; drawn as strokes by .node__icon.
  var ICONS = {
    "car": ["M5 17a2 2 0 1 0 4 0a2 2 0 1 0 -4 0", "M15 17a2 2 0 1 0 4 0a2 2 0 1 0 -4 0", "M5 17h-2v-6l2 -5h9l4 5h1a2 2 0 0 1 2 2v4h-2m-4 0h-6m-6 -6h15m-6 0v-5"],
    "cpu": ["M5 6a1 1 0 0 1 1 -1h12a1 1 0 0 1 1 1v12a1 1 0 0 1 -1 1h-12a1 1 0 0 1 -1 -1l0 -12", "M9 9h6v6h-6l0 -6", "M3 10h2", "M3 14h2", "M10 3v2", "M14 3v2", "M21 10h-2", "M21 14h-2", "M14 21v-2", "M10 21v-2"],
    "device-desktop": ["M3 5a1 1 0 0 1 1 -1h16a1 1 0 0 1 1 1v10a1 1 0 0 1 -1 1h-16a1 1 0 0 1 -1 -1v-10", "M7 20h10", "M9 16v4", "M15 16v4"],
    "device-mobile": ["M6 5a2 2 0 0 1 2 -2h8a2 2 0 0 1 2 2v14a2 2 0 0 1 -2 2h-8a2 2 0 0 1 -2 -2v-14", "M11 4h2", "M12 17v.01"],
    "device-mobile-vibration": ["M3 5a2 2 0 0 1 2 -2h8a2 2 0 0 1 2 2v14a2 2 0 0 1 -2 2h-8a2 2 0 0 1 -2 -2l0 -14", "M8 4l2 0", "M9 17l0 .01", "M21 6l-2 3l2 3l-2 3l2 3"],
    "eye": ["M10 12a2 2 0 1 0 4 0a2 2 0 0 0 -4 0", "M21 12c-2.4 4 -5.4 6 -9 6c-3.6 0 -6.6 -2 -9 -6c2.4 -4 5.4 -6 9 -6c3.6 0 6.6 2 9 6"],
    "gauge": ["M3 12a9 9 0 1 0 18 0a9 9 0 1 0 -18 0", "M11 12a1 1 0 1 0 2 0a1 1 0 1 0 -2 0", "M13.41 10.59l2.59 -2.59", "M7 12a5 5 0 0 1 5 -5"],
    "hand-grab": ["M8 11v-3.5a1.5 1.5 0 0 1 3 0v2.5", "M11 9.5v-3a1.5 1.5 0 0 1 3 0v3.5", "M14 7.5a1.5 1.5 0 0 1 3 0v2.5", "M17 9.5a1.5 1.5 0 0 1 3 0v4.5a6 6 0 0 1 -6 6h-2h.208a6 6 0 0 1 -5.012 -2.7l-.196 -.3c-.312 -.479 -1.407 -2.388 -3.286 -5.728a1.5 1.5 0 0 1 .536 -2.022a1.867 1.867 0 0 1 2.28 .28l1.47 1.47"],
    "map-2": ["M12 18.5l-3 -1.5l-6 3v-13l6 -3l6 3l6 -3v7.5", "M9 4v13", "M15 7v5.5", "M21.121 20.121a3 3 0 1 0 -4.242 0c.418 .419 1.125 1.045 2.121 1.879c1.051 -.89 1.759 -1.516 2.121 -1.879", "M19 18v.01"],
    "message-chatbot": ["M18 4a3 3 0 0 1 3 3v8a3 3 0 0 1 -3 3h-5l-5 3v-3h-2a3 3 0 0 1 -3 -3v-8a3 3 0 0 1 3 -3h12", "M9.5 9h.01", "M14.5 9h.01", "M9.5 13a3.5 3.5 0 0 0 5 0"],
    "microphone": ["M9 5a3 3 0 0 1 3 -3a3 3 0 0 1 3 3v5a3 3 0 0 1 -3 3a3 3 0 0 1 -3 -3l0 -5", "M5 10a7 7 0 0 0 14 0", "M8 21l8 0", "M12 17l0 4"],
    "mood-smile": ["M3 12a9 9 0 1 0 18 0a9 9 0 1 0 -18 0", "M9 10l.01 0", "M15 10l.01 0", "M9.5 15a3.5 3.5 0 0 0 5 0"],
    "puzzle": ["M4 7h3a1 1 0 0 0 1 -1v-1a2 2 0 0 1 4 0v1a1 1 0 0 0 1 1h3a1 1 0 0 1 1 1v3a1 1 0 0 0 1 1h1a2 2 0 0 1 0 4h-1a1 1 0 0 0 -1 1v3a1 1 0 0 1 -1 1h-3a1 1 0 0 1 -1 -1v-1a2 2 0 0 0 -4 0v1a1 1 0 0 1 -1 1h-3a1 1 0 0 1 -1 -1v-3a1 1 0 0 1 1 -1h1a2 2 0 0 0 0 -4h-1a1 1 0 0 1 -1 -1v-3a1 1 0 0 1 1 -1"],
    "pc-smabo": ["M3 5a1 1 0 0 1 1 -1h8a1 1 0 0 1 1 1v6a1 1 0 0 1 -1 1h-8a1 1 0 0 1 -1 -1z", "M2 15h12", "M15 13h5a2 2 0 0 1 2 2v3a2 2 0 0 1 -2 2h-5a2 2 0 0 1 -2 -2v-3a2 2 0 0 1 2 -2z", "M16 16.5h.01", "M19 16.5h.01", "M8 12v3", "M13 8h3a2 2 0 0 1 2 2v3"],
    "robot-arm": ["M4 21h10", "M6 21v-2a1 1 0 0 1 1 -1h4a1 1 0 0 1 1 1v2", "M9 18l-2 -8", "M5 8a2 2 0 1 0 4 0a2 2 0 1 0 -4 0", "M9 7.5l7 -2", "M16 5.5l3 -2.5", "M16 5.5l3 2"],
    "rotate-360": ["M12 16h4v4", "M19.458 11.042c.86 -2.366 .722 -4.58 -.6 -5.9c-2.272 -2.274 -7.185 -1.045 -10.973 2.743c-3.788 3.788 -5.017 8.701 -2.744 10.974c2.227 2.226 6.987 1.093 10.74 -2.515"],
    "route": ["M3 19a2 2 0 1 0 4 0a2 2 0 0 0 -4 0", "M19 7a2 2 0 1 0 0 -4a2 2 0 0 0 0 4", "M11 19h5.5a3.5 3.5 0 0 0 0 -7h-8a3.5 3.5 0 0 1 0 -7h4.5"],
  };

  // ext: true → 別リポジトリの外部ツール（必須）。色を分けて区別する。
  var NODES = [
    { id: "app",       file: "smabo-app", icon: "device-mobile", label: "smabo-app", x: 600, y: 40, w: 140, h: 70, phase: "phone",
      tip: "「smabo-app」のセットアップ手順について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>smabo-appは<br>・<strong>smaboの顔</strong><br>・<strong>smaboのセンサー</strong><br>・<strong>各コンポーネントをつなぐサーバー</strong><br>の役割を担います。<svg class='sys-svg rmap-tip-sysmap' viewBox='0 0 1200 520' data-flows='[{\"from\":\"web\",\"to\":\"app\",\"transport\":\"ws\",\"lines\":[\"制御値\"]},{\"from\":\"app\",\"to\":\"web\",\"transport\":\"ws\",\"lines\":[\"センサ値\"]},{\"from\":\"app\",\"to\":\"web\",\"transport\":\"webrtc\",\"lines\":[\"画像\"]},{\"from\":\"app\",\"to\":\"mcu\",\"transport\":\"ws\",\"lines\":[\"制御値\"]},{\"from\":\"mcu\",\"to\":\"app\",\"transport\":\"ws\",\"lines\":[\"センサ値\"]}]' data-active='app'></svg>",
      tipEn: "Set up smabo-app — the smartphone app that is smabo's face, its sensors, and the server every other part connects to.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>smabo-app serves as:<br>・<strong>smabo's face</strong><br>・<strong>smabo's sensors</strong><br>・<strong>The server connecting all components</strong><br><svg class='sys-svg rmap-tip-sysmap' viewBox='0 0 1200 520' data-flows='[{\"from\":\"web\",\"to\":\"app\",\"transport\":\"ws\",\"lines\":[\"Control values\"]},{\"from\":\"app\",\"to\":\"web\",\"transport\":\"ws\",\"lines\":[\"Sensor values\"]},{\"from\":\"app\",\"to\":\"web\",\"transport\":\"webrtc\",\"lines\":[\"Camera feed\"]},{\"from\":\"app\",\"to\":\"mcu\",\"transport\":\"ws\",\"lines\":[\"Control values\"]},{\"from\":\"mcu\",\"to\":\"app\",\"transport\":\"ws\",\"lines\":[\"Sensor values\"]}]' data-active='app'></svg>" },
    { id: "web",       file: "smabo-web", icon: "device-desktop", label: "smabo-web",     x: 600, y: 180, w: 140, h: 70, phase: "phone", ext: true,
      tip: "smabo-webの使い方について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>smabo-webは<br>・<strong>smaboの設定の変更、手動操作、センサの可視化などの補助的ツール</strong><br>の役割を担います。smabo-appが配るので、ブラウザでスマホのアドレスを開くだけで使えます。<svg class='sys-svg rmap-tip-sysmap' viewBox='0 0 1200 520' data-flows='[{\"from\":\"web\",\"to\":\"app\",\"transport\":\"ws\",\"lines\":[\"制御値\"]},{\"from\":\"app\",\"to\":\"web\",\"transport\":\"ws\",\"lines\":[\"センサ値\"]},{\"from\":\"app\",\"to\":\"web\",\"transport\":\"webrtc\",\"lines\":[\"画像\"]},{\"from\":\"web\",\"to\":\"mcu\",\"transport\":\"rest\",\"lines\":[\"マイコンの設定変更\"]}]' data-active='web'></svg>",
      tipEn: "Use smabo-web — the browser-based tool for configuration, manual control, and sensor visualization.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>smabo-web serves as:<br>・<strong>An auxiliary tool for configuring smabo, manual control, and sensor visualization</strong><br>smabo-app serves it, so you only open the phone's address in a browser.<svg class='sys-svg rmap-tip-sysmap' viewBox='0 0 1200 520' data-flows='[{\"from\":\"web\",\"to\":\"app\",\"transport\":\"ws\",\"lines\":[\"Control values\"]},{\"from\":\"app\",\"to\":\"web\",\"transport\":\"ws\",\"lines\":[\"Sensor values\"]},{\"from\":\"app\",\"to\":\"web\",\"transport\":\"webrtc\",\"lines\":[\"Camera feed\"]},{\"from\":\"web\",\"to\":\"mcu\",\"transport\":\"rest\",\"lines\":[\"ESP32 config\"]}]' data-active='web'></svg>" },
    { id: "face",      file: "smabo_face", icon: "mood-smile", label: "smaboの顔",   labelEn: "smabo's Face",   x: 260, y: 390, w: 140, h: 70, phase: "phone",
      tip: "「smaboの顔機能」の使い方について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>smabo-webから、smaboの表情を変更</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/eye-change.mp4\" type=\"video/mp4\"></video><br>・<strong>smabo-webから、smaboの目をコントロール</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/eye-control-manual.mp4\" type=\"video/mp4\"></video>",
      tipEn: "Learn how to use smabo's face feature.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Change smabo's expressions via smabo-web</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/eye-change.mp4\" type=\"video/mp4\"></video><br>・<strong>Control smabo's eyes via smabo-web</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/eye-control-manual.mp4\" type=\"video/mp4\"></video>" },
    { id: "sensors",   file: "smabo_sensors", icon: "device-mobile-vibration", label: "スマホセンサ", labelEn: "Phone Sensors", x: 470, y: 390, w: 140, h: 70, phase: "phone",
      tip: "「smaboのセンサー」について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>スマホのセンサデータ（画像、IMU、GPS）をsmabo-webで可視化</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/smabo-web-sensor.mp4\" type=\"video/mp4\"></video>",
      tipEn: "Learn about smabo's Smartphone Sensors.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Visualize smartphone sensor data (camera, IMU, GPS) in smabo-web</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/smabo-web-sensor.mp4\" type=\"video/mp4\"></video>" },
    { id: "voice",     file: "audioproc", icon: "microphone", label: "音声処理",     labelEn: "Audio Processing", x: 730, y: 390, w: 140, h: 70, phase: "phone",
      tip: "「音声処理機能」について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>スマホで取得した音声を、音声認識</strong><br><img data-src=\"/images/app-recognized-speech.png\"><br>・<strong>smabo-webで指定した文字列を発話</strong><br><img data-src=\"/images/app-speech-say.jpg\">",
      tipEn: "Learn about the Audio Processing feature.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Speech recognition from phone microphone</strong><br><img data-src=\"/images/app-recognized-speech.png\"><br>・<strong>Text-to-speech via smabo-web</strong><br><img data-src=\"/images/app-speech-say.jpg\">" },
    { id: "llm",       file: "llm", icon: "message-chatbot", label: "LLM", x: 760, y: 520, w: 140, h: 70, phase: "phone",
      tip: "「LLM」との会話機能について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>smaboに話しかけた内容をLLMに送信し、返信を読み上げ</strong><br>・<strong>smabo-webから、文字でLLMに話しかける</strong><br><img data-src=\"/images/web-llm-chat.png\">",
      tipEn: "Learn how to talk with an LLM through smabo.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Send what you say to an LLM and hear the reply</strong><br>・<strong>Talk to the LLM in text from smabo-web</strong><br><img data-src=\"/images/web-llm-chat.png\">" },
    { id: "imgproc",   file: "imgproc", icon: "eye", label: "画像処理",      labelEn: "Image Processing",   x: 940, y: 390, w: 140, h: 70, phase: "phone",
      tip: "「画像処理機能」について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>カメラから取得した画像をもとに、対象物体を識別</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/img-proc-smabo-web.mp4\" type=\"video/mp4\"></video><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/eye-control-img-proc.mp4\" type=\"video/mp4\"></video>",
      tipEn: "Learn about the Image Processing feature.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Object detection from camera feed</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/img-proc-smabo-web.mp4\" type=\"video/mp4\"></video><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/eye-control-img-proc.mp4\" type=\"video/mp4\"></video>" },
    { id: "baseparts", file: "base", icon: "puzzle", label: "ベースパーツの作成", labelEn: "Base Parts",   x: 600, y: 520, w: 140, h: 70, phase: "mcu",
      tip: "「ベースパーツの作成」手順について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>自分のスマホのサイズに合わせた3Dモデルの修正</strong><br><img data-src=\"/images/base-long-inner-extrude.jpg\"><br>・<strong>ベースパーツの3Dプリンタによる印刷</strong><br><img data-src=\"/images/base-print-base.jpg\">",
      tipEn: "Learn how to create the Base Parts.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Modify 3D models to fit your smartphone</strong><br><img data-src=\"/images/base-long-inner-extrude.jpg\"><br>・<strong>3D-print the base parts</strong><br><img data-src=\"/images/base-print-base.jpg\">" },
    { id: "mcu",     file: "smabo-mcu", icon: "cpu", label: "smabo-mcu",   x: 600, y: 650, w: 140, h: 70, phase: "mcu",
      tip: "「smabo-mcu」のセットアップ手順について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>smabo-mcuは<br>・<strong>マイコン（既定はESP32）に繋いだセンサやアクチュエータの制御</strong><br>の役割を担います。<svg class='sys-svg rmap-tip-sysmap' viewBox='0 0 1200 520' data-flows='[{\"from\":\"web\",\"to\":\"mcu\",\"transport\":\"rest\",\"lines\":[\"マイコンの設定\"]},{\"from\":\"app\",\"to\":\"mcu\",\"transport\":\"ws\",\"lines\":[\"制御値\"]},{\"from\":\"mcu\",\"to\":\"app\",\"transport\":\"ws\",\"lines\":[\"センサ値\"]}]' data-active='mcu'></svg>",
      tipEn: "Set up smabo-mcu — the firmware controlling sensors and actuators connected to the microcontroller (ESP32 by default).<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>smabo-mcu is responsible for:<br>・<strong>Controlling sensors and actuators connected to the microcontroller (ESP32 by default)</strong><br><svg class='sys-svg rmap-tip-sysmap' viewBox='0 0 1200 520' data-flows='[{\"from\":\"web\",\"to\":\"mcu\",\"transport\":\"rest\",\"lines\":[\"ESP32 config\"]},{\"from\":\"app\",\"to\":\"mcu\",\"transport\":\"ws\",\"lines\":[\"Control values\"]},{\"from\":\"mcu\",\"to\":\"app\",\"transport\":\"ws\",\"lines\":[\"Sensor values\"]}]' data-active='mcu'></svg>" },
    { id: "hand",      file: "hand", icon: "hand-grab", label: "ハンド",              labelEn: "Hand",           x: 320, y: 790, w: 140, h: 70, phase: "mcu",
      tip: "「ハンド機能」について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>ハンドのコントローラー制御</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/smabo-hand-manual.mp4\" type=\"video/mp4\"></video><br>・<strong>ハンドのランダム制御</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/smabo-hand-random.mp4\" type=\"video/mp4\"></video>",
      tipEn: "Learn about the Hand feature.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Manual controller control of the hand</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/smabo-hand-manual.mp4\" type=\"video/mp4\"></video><br>・<strong>Random motion control of the hand</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/smabo-hand-random.mp4\" type=\"video/mp4\"></video>" },
    { id: "neck",      file: "neck", icon: "rotate-360", label: "首振り",              labelEn: "Head Rotation", x: 500, y: 790, w: 140, h: 70, phase: "mcu",
      tip: "「首振り機能」について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>首振りのコントローラー制御</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/smabo-neck-manual.mp4\" type=\"video/mp4\"></video><br>・<strong>首振りのランダム制御</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/smabo-neck-random.mp4\" type=\"video/mp4\"></video><br>・<strong>画像認識による首振り制御</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/smabo-neck-img-proc.mp4\" type=\"video/mp4\"></video>",
      tipEn: "Learn about the Head Rotation (Neck) feature.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Manual controller control</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/smabo-neck-manual.mp4\" type=\"video/mp4\"></video><br>・<strong>Random motion control</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/smabo-neck-random.mp4\" type=\"video/mp4\"></video><br>・<strong>Image-recognition-based head tracking</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/smabo-neck-img-proc.mp4\" type=\"video/mp4\"></video>" },
    { id: "mobile",    icon: "car", label: "移動ロボット",   labelEn: "Mobile Robot",   x: 860, y: 790, w: 140, h: 70, phase: "mcu",
      tip: "「移動ロボット機能」について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>移動ロボットのコントローラー制御</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/tt-motor-manual-control.mp4\" type=\"video/mp4\"></video><br>・<strong>移動ロボットの画像処理による制御</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/tt-motor-img-proc.mp4\" type=\"video/mp4\"></video>",
      tipEn: "Learn about the Mobile Robot feature.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Controller control of the mobile robot</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/tt-motor-manual-control.mp4\" type=\"video/mp4\"></video><br>・<strong>Image-processing based control of the mobile robot</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/tt-motor-img-proc.mp4\" type=\"video/mp4\"></video>" },
    { id: "arm",       icon: "robot-arm", label: "ロボットアーム", labelEn: "Robot Arm",       x: 680, y: 790, w: 140, h: 70, phase: "mcu",
      tip: "「ロボットアーム機能」について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>ロボットアームのコントローラー制御</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/smabo-arm-manual.mp4\" type=\"video/mp4\"></video>",
      tipEn: "Learn about the Robot Arm feature.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Manual controller control of the robot arm</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/smabo-arm-manual.mp4\" type=\"video/mp4\"></video>" },
    { id: "encmobile", icon: "gauge", label: "エンコーダ付",   labelEn: "w/ Encoder",     x: 860, y: 920, w: 140, h: 70, phase: "mcu",
      tip: "「エンコーダ付移動ロボット機能」について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>エンコーダ付きDCモータによる移動量推定</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/encmobile-drive-real.mp4\" type=\"video/mp4\"></video>",
      tipEn: "Learn about the Encoder Mobile Robot feature.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Estimating the distance traveled with encoder DC motors</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/encmobile-drive-real.mp4\" type=\"video/mp4\"></video>" },
    { id: "ros",  file: "smabo-ros", icon: "pc-smabo", label: "smabo-ros",                      x: 770, y: 1040, w: 140, h: 70, phase: "ros",
      tip: "「smabo-ros」のセットアップ手順について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>smabo-rosは<br>・<strong>smabo-appのサーバーにつなぎ、smaboのセンサ値や制御値をROS2通信として扱う</strong><br>の役割を担います（PCで動かす、追加の機能です）。<svg class='sys-svg rmap-tip-sysmap' viewBox='0 0 1200 520' data-flows='[{\"from\":\"app\",\"to\":\"ros\",\"transport\":\"ws\",\"lines\":[\"センサ値\"]},{\"from\":\"ros\",\"to\":\"app\",\"transport\":\"ws\",\"lines\":[\"制御値\"]},{\"from\":\"app\",\"to\":\"ros\",\"transport\":\"webrtc\",\"lines\":[\"画像\"]},{\"from\":\"web\",\"to\":\"ros\",\"transport\":\"ws\",\"lines\":[\"ナビ・動作計画の指示\"]},{\"from\":\"ros\",\"to\":\"web\",\"transport\":\"ws\",\"lines\":[\"地図・計画した動作\"]}]' data-active='ros'></svg>",
      tipEn: "Set up smabo-ros — it connects to smabo-app's server and handles smabo's sensor and control values as ROS 2 messages.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>smabo-ros is responsible for:<br>・<strong>Connecting to smabo-app's server and handling smabo's sensor and control values as ROS 2 messages</strong> (an add-on that runs on a PC)<svg class='sys-svg rmap-tip-sysmap' viewBox='0 0 1200 520' data-flows='[{\"from\":\"app\",\"to\":\"ros\",\"transport\":\"ws\",\"lines\":[\"Sensor values\"]},{\"from\":\"ros\",\"to\":\"app\",\"transport\":\"ws\",\"lines\":[\"Control values\"]},{\"from\":\"app\",\"to\":\"ros\",\"transport\":\"webrtc\",\"lines\":[\"Camera feed\"]},{\"from\":\"web\",\"to\":\"ros\",\"transport\":\"ws\",\"lines\":[\"Nav / planning commands\"]},{\"from\":\"ros\",\"to\":\"web\",\"transport\":\"ws\",\"lines\":[\"Map / planned motion\"]}]' data-active='ros'></svg>" },
    { id: "nav",       icon: "map-2", label: "ナビゲーション", labelEn: "Navigation",      x: 860, y: 1170, w: 140, h: 70, phase: "ros",
      tip: "「ナビゲーション機能」について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>SLAMによる地図作成</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/nav-slam-real.mp4\" type=\"video/mp4\"></video><br>・<strong>地図上の目的地への自律移動</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/nav-goal-real.mp4\" type=\"video/mp4\"></video>",
      tipEn: "Learn about the Navigation feature.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Building a map with SLAM</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/nav-slam-real.mp4\" type=\"video/mp4\"></video><br>・<strong>Driving autonomously to a goal on the map</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/nav-goal-real.mp4\" type=\"video/mp4\"></video>" },
    { id: "plan",      icon: "route", label: "動作計画",       labelEn: "Motion Planning", x: 680, y: 1170, w: 140, h: 70, phase: "ros",
      tip: "「動作計画機能」について解説します。<br><a class='rmap-tip-btn' data-guide-btn>ガイドを読む</a><br>・<strong>ロボットアームの動作計画と実行</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source src=\"/video/plan-real.mp4\" type=\"video/mp4\"></video>",
      tipEn: "Learn about the Motion Planning feature.<br><a class='rmap-tip-btn' data-guide-btn>Read Guide</a><br>・<strong>Planning and executing robot arm motions</strong><br><video autoplay loop muted playsinline style=\"max-width:100%\"><source data-vsrc=\"/video/plan-real.mp4\" type=\"video/mp4\"></video>" }
  ];

  // node centers (cx = x + w/2):
  //   app/web/baseparts/mcu = 670（中央列）
  //   smabo-app の子機能を横一列に: face = 330, sensors = 540, voice = 800, imgproc = 1010
  //   baseparts は web の子（中央, mcu の親）→ app → web → baseparts → mcu
  //   hand = 390, neck = 570, arm = 750, mobile/encmobile = 930
  //   PC の段: ros = 840（arm と mobile の線の間）, plan = 750, nav = 930

  var EDGES = [
    { from: "app",       to: "web",       d: "M 670 110 L 670 178" },
    { from: "web",       to: "face",      d: "M 670 250 L 670 348 Q 670 358 660 358 L 340 358 Q 330 358 330 368 L 330 388" },
    { from: "web",       to: "sensors",   d: "M 670 250 L 670 348 Q 670 358 660 358 L 550 358 Q 540 358 540 368 L 540 388" },
    { from: "web",       to: "voice",     d: "M 670 250 L 670 348 Q 670 358 680 358 L 790 358 Q 800 358 800 368 L 800 388" },
    { from: "voice",     to: "llm",       d: "M 800 460 L 800 518" },
    { from: "web",       to: "imgproc",   d: "M 670 250 L 670 348 Q 670 358 680 358 L 1000 358 Q 1010 358 1010 368 L 1010 388" },
    { from: "web",       to: "baseparts", d: "M 670 250 L 670 518" },
    { from: "baseparts", to: "mcu",     d: "M 670 590 L 670 648" },
    { from: "mcu",     to: "hand",      d: "M 670 720 L 670 746 Q 670 756 660 756 L 400 756 Q 390 756 390 766 L 390 788" },
    { from: "mcu",     to: "neck",      d: "M 670 720 L 670 746 Q 670 756 660 756 L 580 756 Q 570 756 570 766 L 570 788" },
    { from: "mcu",     to: "mobile",    d: "M 670 720 L 670 746 Q 670 756 680 756 L 920 756 Q 930 756 930 766 L 930 788" },
    { from: "mcu",     to: "arm",       d: "M 670 720 L 670 746 Q 670 756 680 756 L 740 756 Q 750 756 750 766 L 750 788" },
    { from: "mcu",     to: "ros",  d: "M 670 720 L 670 746 Q 670 756 680 756 L 830 756 Q 840 756 840 766 L 840 1038" },
    { from: "mobile",    to: "encmobile", d: "M 930 860 L 930 918" },
    { from: "encmobile", to: "nav",       d: "M 930 990 L 930 1168" },
    { from: "arm",       to: "plan",      d: "M 750 860 L 750 1168" },
    { from: "ros",  to: "nav",       d: "M 840 1110 L 840 1128 Q 840 1138 850 1138 L 920 1138 Q 930 1138 930 1148 L 930 1168" },
    { from: "ros",  to: "plan",      d: "M 840 1110 L 840 1128 Q 840 1138 830 1138 L 760 1138 Q 750 1138 750 1148 L 750 1168" }
  ];

  // LLM のガイドは、今は URL でだけ開ける（サイドバーにも出さない）。
  // ロードマップには、そのガイドのページの中でだけ出す。
  if (!/\/guides\/llm\/?$/.test(window.location.pathname)) {
    NODES = NODES.filter(function (n) { return n.id !== "llm"; });
    EDGES = EDGES.filter(function (e) { return e.from !== "llm" && e.to !== "llm"; });
  }

  // 必要な機器ごとの区切り（上から 基礎 / 変形 / 機能拡張）。
  var BANDS = [
    { cls: "phone",    d: "M -10 -24 H 1440 V 620 H -10 Z",
      label: "基礎（スマホだけ）", labelEn: "Basics (phone only)", lx: 236, ly: 4 },
    { cls: "mcu",    d: "M 222 620 H 1138 V 1000 H 222 Z",
      label: "変形（スマホ+マイコン）", labelEn: "Transform (phone + microcontroller)", lx: 236, ly: 640 },
    { cls: "ros", d: "M 222 1000 H 1138 V 1262 H 222 Z",
      label: "機能拡張（スマホ+マイコン+PC/SBC）", labelEn: "Extensions (phone + microcontroller + PC/SBC)", lx: 236, ly: 1030 }
  ];

  // Shared with guide-nav.js (header menu, guide list, "you are here"
  // strip and next-guide cards are all built from this one roadmap).
  window.smaboRoadmap = { nodes: NODES, edges: EDGES };

  // ---- derived graph ---------------------------------------------------
  var byId = {};
  NODES.forEach(function (n) { byId[n.id] = n; });

  var parents = {}, children = {};
  NODES.forEach(function (n) { parents[n.id] = []; children[n.id] = []; });
  EDGES.forEach(function (e) {
    parents[e.to].push(e.from);
    children[e.from].push(e.to);
  });

  function collect(start, map) {
    var seen = {}, stack = map[start].slice();
    while (stack.length) {
      var id = stack.pop();
      if (seen[id]) continue;
      seen[id] = true;
      map[id].forEach(function (x) { stack.push(x); });
    }
    return seen;
  }
  var ancestorsOf = {}, descendantsOf = {};
  NODES.forEach(function (n) {
    ancestorsOf[n.id] = collect(n.id, parents);
    descendantsOf[n.id] = collect(n.id, children);
  });
  // tests (tests/js/) read the data and the pure functions; pages never set __smaboTest
  if (window.__smaboTest) window.__smaboTest.roadmap = { NODES: NODES, EDGES: EDGES, collect: collect, ancestorsOf: ancestorsOf };

  // ---- build the SVG (one instance per .rmap-svg element on the page) ---
  function buildRoadmap(svg, idx) {
  var isEn = (document.documentElement.lang || 'en').indexOf('ja') !== 0;
  var guideDir = GUIDE_DIR;
  /* Starlight: media paths are site-absolute ("/images/…") */
  function abs(p) { return p.charAt(0) === "/" ? p : guideDir + p; }
  if (svg.hasAttribute("data-guide-dir")) guideDir = svg.getAttribute("data-guide-dir");
  var markerId = "rmap-arrow-" + idx;
  var nodeEls = {}, edgeEls = [];

  function el(tag, attrs) {
    var e = document.createElementNS(SVGNS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    return e;
  }

  // arrow marker (uses context-stroke so head matches the line colour)
  var defs = el("defs", {});
  var marker = el("marker", {
    id: markerId, viewBox: "0 0 10 10", refX: "8", refY: "5",
    markerWidth: "7", markerHeight: "7", orient: "auto-start-reverse"
  });
  marker.appendChild(el("path", { d: "M 0 1 L 9 5 L 0 9 z", class: "edge-arrow" }));
  defs.appendChild(marker);
  svg.appendChild(defs);

  // bands (background)
  var gBands = el("g", {});
  BANDS.forEach(function (b) {
    gBands.appendChild(el("path", { class: "band band--" + b.cls, d: b.d }));
  });
  BANDS.forEach(function (b) {
    var t = el("text", { class: "band-label band-label--" + b.cls, x: b.lx, y: b.ly, "dominant-baseline": "hanging" });
    t.textContent = isEn ? b.labelEn : b.label;
    gBands.appendChild(t);
  });
  svg.appendChild(gBands);

  // edges
  var gEdges = el("g", {});
  EDGES.forEach(function (e) {
    if (e.logical) return;
    var p = el("path", { class: "edge", d: e.d, "marker-end": "url(#" + markerId + ")" });
    p._edge = e;
    gEdges.appendChild(p);
    edgeEls.push(p);
  });
  svg.appendChild(gEdges);

  // jump crossings – white gap then colored arc, rendered over all edges
  var gJumps = el("g", {});
  EDGES.forEach(function (e) {
    if (!e.jumps) return;
    e.jumps.forEach(function (j) {
      var r = j.r || 10, mx = j.x, my = j.y;
      // horizontal white mask: erases the "over" line gap so endpoints meet the arc cleanly
      gJumps.appendChild(el("path", {
        d: "M " + (mx + r) + " " + my + " L " + (mx - r) + " " + my,
        class: "edge-gap", fill: "none", stroke: "#fff", "stroke-width": 10,
      }));
      // vertical white mask: erases the "under" line(s) at the crossing
      gJumps.appendChild(el("path", {
        d: "M " + mx + " " + (my - r - 1) + " L " + mx + " " + (my + r + 1),
        class: "edge-gap", fill: "none", stroke: "#fff", "stroke-width": 10,
      }));
      // colored arc bridging the gap
      var arc = el("path", { class: "edge",
        d: "M " + (mx + r) + " " + my + " A " + r + " " + r + " 0 0 0 " + (mx - r) + " " + my });
      arc._edge = e;
      edgeEls.push(arc);
      gJumps.appendChild(arc);
    });
  });
  svg.appendChild(gJumps);

  // nodes
  var gNodes = el("g", {});
  NODES.forEach(function (n) {
    var cx = n.x + n.w / 2;
    var g = el("g", { class: n.ext ? "node is-ext" : "node", "data-id": n.id });

    var link = el("a", {});

    link.appendChild(el("rect", { class: "node__box", x: n.x, y: n.y, width: n.w, height: n.h, rx: 11, ry: 11 }));

    var icon = el("g", { class: "node__icon", transform: "translate(" + (cx - 12) + " " + (n.y + 6) + ")" });
    (ICONS[n.icon] || []).forEach(function (d) { icon.appendChild(el("path", { d: d })); });
    link.appendChild(icon);

    var labelY = n.sub ? n.y + 44 : n.y + 46;
    var label = el("text", { class: "node__label", x: cx, y: labelY, "text-anchor": "middle" });
    label.textContent = isEn && n.labelEn ? n.labelEn : n.label;
    link.appendChild(label);
    if (n.sub) {
      var sub = el("text", { class: "node__sub", x: cx, y: n.y + 58, "text-anchor": "middle" });
      sub.textContent = n.sub;
      link.appendChild(sub);
    }


    g.appendChild(link);

    g.addEventListener("mouseenter", (function (node, gEl) {
      return function () { stopBlink(); highlight(node.id); showTooltip(node, gEl, false); };
    })(n, g));
    g.addEventListener("mouseleave", function () {
      hideTooltip();
    });
    g.addEventListener("touchend", (function (node, gEl) {
      return function (ev) {
        var t = ev.changedTouches[0];
        var dx = t.clientX - touchStartX;
        var dy = t.clientY - touchStartY;
        if (dx * dx + dy * dy > 100) return;
        ev.preventDefault();
        if (activeNode === node.id) {
          activeNode = null;
          clearHighlight();
          hideTooltipImmediate();
        } else {
          stopBlink();
          activeNode = node.id;
          highlight(node.id);
          showTooltip(node, gEl, true);
        }
      };
    })(n, g));

    gNodes.appendChild(g);
    nodeEls[n.id] = g;
  });
  svg.appendChild(gNodes);

  // ---- tooltip ---------------------------------------------------------
  var activeNode  = null;
  var touchStartX = 0, touchStartY = 0;
  svg.addEventListener('touchstart', function(ev) {
    if (ev.touches.length === 1) {
      touchStartX = ev.touches[0].clientX;
      touchStartY = ev.touches[0].clientY;
    }
  }, { passive: true });
  /* Starlight: the pages carry no tooltip markup, so build the same one */
  if (!document.getElementById("rmap-tooltip")) {
    var tt = document.createElement("div");
    tt.id = "rmap-tooltip"; tt.className = "rmap-tooltip"; tt.hidden = true;
    tt.innerHTML =
      '<div class="rmap-tooltip__handle"><svg viewBox="0 0 20 20" width="18" height="18" fill="currentColor" aria-hidden="true">' +
      '<path d="M10 2 L13 6 L11 6 L11 9 L14 9 L14 7 L18 10 L14 13 L14 11 L11 11 L11 14 L13 14 L10 18 L7 14 L9 14 L9 11 L6 11 L6 13 L2 10 L6 7 L6 9 L9 9 L9 6 L7 6 Z"/></svg></div>' +
      '<p class="rmap-tooltip__label"></p><p class="rmap-tooltip__body"></p><img class="rmap-tooltip__img" src="" alt="" hidden />';
    tt.querySelector(".rmap-tooltip__label").textContent = isEn ? "Overview" : "概要";
    document.body.appendChild(tt);
  }
  var tooltip     = document.getElementById("rmap-tooltip");
  var tipBody     = tooltip && tooltip.querySelector(".rmap-tooltip__body");
  var tipImg      = tooltip && tooltip.querySelector(".rmap-tooltip__img");

  var hideTimer = null;

  /* close button + fullscreen title — added once, reused across tooltips */
  var titleEl = null;
  if (tooltip) {
    titleEl = document.createElement('p');
    titleEl.className = 'rmap-tooltip__title';
    tooltip.insertBefore(titleEl, tooltip.firstChild);

    var closeBtn = document.createElement('button');
    closeBtn.className = 'rmap-tooltip__close';
    closeBtn.setAttribute('aria-label', '閉じる');
    closeBtn.innerHTML = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>';
    closeBtn.addEventListener('click', function() { hideTooltipImmediate(); });
    tooltip.appendChild(closeBtn);
  }

  function showTooltip(n, nodeEl, lock) {
    clearTimeout(hideTimer);
    var activeTip = isEn && n.tipEn ? n.tipEn : n.tip;
    if (!tooltip || !activeTip) return;
    tipBody.innerHTML = activeTip;
    tipBody.querySelectorAll('img[data-src]').forEach(function(img) {
      img.src = abs(img.getAttribute('data-src'));
    });
    tipBody.querySelectorAll('source[data-vsrc]').forEach(function(src) {
      src.src = abs(src.getAttribute('data-vsrc'));
      var v = src.closest('video');
      if (v) v.load();
    });
    tipBody.querySelectorAll('a[data-guide-btn]').forEach(function(a) {
      a.href = guideDir + (n.file || n.id) + "/";   /* Starlight: /guides/<id>/ */
    });
    if (lock) svg.classList.add("has-tooltip");
    else svg.classList.remove("has-tooltip");
    tooltip.classList.toggle('rmap-tooltip--fullscreen', !!lock);
    if (titleEl) titleEl.textContent = ((isEn && n.labelEn ? n.labelEn : n.label) || '');
    if (n.tipImg && tipImg) {
      tipImg.src = abs(n.tipImg);
      tipImg.alt = (isEn && n.labelEn ? n.labelEn : n.label) || '';
      tipImg.hidden = false;
    } else if (tipImg) {
      tipImg.hidden = true;
    }
    tooltip.style.visibility = 'hidden';
    tooltip.hidden = false;
    if (window.sysmapBuild) {
      tipBody.querySelectorAll('.sys-svg').forEach(function(s) {
        window.sysmapBuild(s);
      });
    }
    var r = nodeEl.getBoundingClientRect();
    function reposition() {
      var tw  = tooltip.offsetWidth;
      var th  = tooltip.offsetHeight;
      var gap = 14;
      var vw  = window.innerWidth;
      var vh  = window.innerHeight;
      var left, top;
      if (r.right + gap + tw <= vw - 8) {
        left = r.right + gap;
      } else if (r.left - gap - tw >= 8) {
        left = r.left - tw - gap;
      } else {
        left = Math.max(8, (vw - tw) / 2);
      }
      top = r.top + (r.height - th) / 2;
      top = Math.max(8, Math.min(top, vh - th - 8));
      tooltip.style.left = left + "px";
      tooltip.style.top  = top  + "px";
    }
    requestAnimationFrame(function() {
      requestAnimationFrame(function() {
        reposition();
        tooltip.style.visibility = '';
        tipBody.querySelectorAll('img').forEach(function(img) {
          if (!img.complete) {
            img.addEventListener('load', function() {
              if (!tooltip.hidden) reposition();
            }, { once: true });
          }
        });
      });
    });
  }
  function hideTooltip() {
    clearTimeout(hideTimer);
    hideTimer = setTimeout(function () {
      if (tooltip) {
        tooltip.hidden = true;
        tooltip.classList.remove('rmap-tooltip--fullscreen');
      }
      svg.classList.remove("has-tooltip");
      clearHighlight();
      applyInitial();
    }, 120);
  }
  function hideTooltipImmediate() {
    clearTimeout(hideTimer);
    if (tooltip) {
      tooltip.hidden = true;
      tooltip.classList.remove('rmap-tooltip--fullscreen');
    }
    svg.classList.remove("has-tooltip");
    clearHighlight();
    applyInitial();
  }

  if (tooltip) {
    tooltip.addEventListener("mouseenter", function () { clearTimeout(hideTimer); });
    tooltip.addEventListener("mouseleave", function () { if (!isDragging) hideTooltip(); });

    var isDragging = false, justDragged = false, dragOffX = 0, dragOffY = 0;

    function startDrag(clientX, clientY) {
      isDragging = true;
      var rect = tooltip.getBoundingClientRect();
      dragOffX = clientX - rect.left;
      dragOffY = clientY - rect.top;
      tooltip.classList.add("is-dragging");
    }
    function moveDrag(clientX, clientY) {
      if (!isDragging) return;
      var left = clientX - dragOffX;
      var top  = clientY - dragOffY;
      left = Math.max(8, Math.min(left, window.innerWidth  - tooltip.offsetWidth  - 8));
      top  = Math.max(8, Math.min(top,  window.innerHeight - tooltip.offsetHeight - 8));
      tooltip.style.left = left + "px";
      tooltip.style.top  = top  + "px";
    }
    function endDrag() {
      if (!isDragging) return;
      isDragging = false;
      tooltip.classList.remove("is-dragging");
      justDragged = true;
      setTimeout(function () { justDragged = false; }, 0);
    }

    tooltip.addEventListener("mousedown", function (ev) {
      if (ev.target.closest("a, button")) return;
      if (tooltip.classList.contains('rmap-tooltip--fullscreen')) return;
      startDrag(ev.clientX, ev.clientY);
      ev.preventDefault();
    });
    document.addEventListener("mousemove", function (ev) { moveDrag(ev.clientX, ev.clientY); });
    document.addEventListener("mouseup", endDrag);

    tooltip.addEventListener("touchstart", function (ev) {
      if (ev.target.closest("a, button")) return;
      if (tooltip.classList.contains('rmap-tooltip--fullscreen')) return;
      startDrag(ev.touches[0].clientX, ev.touches[0].clientY);
      ev.stopPropagation();
    }, { passive: true });
    document.addEventListener("touchmove", function (ev) {
      if (!isDragging) return;
      ev.preventDefault();
      moveDrag(ev.touches[0].clientX, ev.touches[0].clientY);
    }, { passive: false });
    document.addEventListener("touchend", function (ev) {
      if (!isDragging) return;
      endDrag();
      ev.preventDefault();
    });
  }

  document.addEventListener("click", function (ev) {
    if (justDragged) return;
    // keep the popup when clicking a node (or the popup itself); only dismiss
    // when clicking outside any node (empty space / elsewhere on the page).
    if (ev.target && ev.target.closest &&
        (ev.target.closest(".node") || ev.target.closest("#rmap-tooltip"))) return;
    activeNode = null;
    hideTooltipImmediate();
  });

  // ---- interactions ----------------------------------------------------
  function highlight(id) {
    svg.classList.add("rmap--hovering");
    var anc = ancestorsOf[id], desc = descendantsOf[id];
    NODES.forEach(function (n) {
      var g = nodeEls[n.id];
      g.classList.remove("is-hover", "is-prereq", "is-unlock");
      if (n.id === id) g.classList.add("is-hover");
      else if (anc[n.id]) g.classList.add("is-prereq");
      else if (desc[n.id]) g.classList.add("is-unlock");
    });
    edgeEls.forEach(function (p) {
      p.classList.remove("is-prereq", "is-unlock");
      var e = p._edge;
      var inAnc = (e.to === id || anc[e.to]) && (e.from === id || anc[e.from]);
      var inDesc = (e.from === id || desc[e.from]) && (e.to === id || desc[e.to]);
      if (inAnc) p.classList.add("is-prereq");
      else if (inDesc) p.classList.add("is-unlock");
    });
  }
  function clearHighlight() {
    svg.classList.remove("rmap--hovering");
    NODES.forEach(function (n) { nodeEls[n.id].classList.remove("is-hover", "is-prereq", "is-unlock"); });
    edgeEls.forEach(function (p) { p.classList.remove("is-prereq", "is-unlock"); });
  }

  // ---- initial highlight (guide pages set data-active to their node) ----
  // data-active may be a single id, or several comma-separated ids. With 2+
  // ids the highlight alternates between them — a blinking "next steps" cue.
  var initialIds = (svg.getAttribute("data-active") || "")
    .split(",").map(function (s) { return s.trim(); })
    .filter(function (id) { return id && byId[id]; });
  var initialActive = initialIds[0] || null;
  var blinkTimer = null, blinkIdx = 0;

  function startBlink() {
    stopBlink();
    if (!initialIds.length) return;
    blinkIdx = 0;
    highlight(initialIds[0]);
    if (initialIds.length < 2) return;
    blinkTimer = setInterval(function () {
      blinkIdx = (blinkIdx + 1) % initialIds.length;
      highlight(initialIds[blinkIdx]);
    }, 900);
  }
  function stopBlink() {
    if (blinkTimer) { clearInterval(blinkTimer); blinkTimer = null; }
  }
  // Restore the page's default highlight (single node, or the blink cycle).
  function applyInitial() {
    if (initialIds.length) startBlink();
  }

  if (initialIds.length) {
    activeNode = initialActive;
    startBlink();
  }
  } // ---- end buildRoadmap ----

  var rmapSvgs = document.querySelectorAll(".rmap-svg");
  for (var rmapI = 0; rmapI < rmapSvgs.length; rmapI++) buildRoadmap(rmapSvgs[rmapI], rmapI);
})();
