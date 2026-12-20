# まっちゃ ROS 2ワークスペース

家の中を走るペットロボット「まっちゃ」のワークスペース（Ubuntu 24.04 + ROS 2 Jazzy）。
実機はRaspberry Pi 5、このPC（WSL）は開発とシミュレーション用。

## ロボットの仕様

- 4輪スキッドステア（左右2輪ずつ同じ速さで回す）。基本は前進で、旋回はその場回転
- 車輪の直径: 68.7 mm
- 左右の車輪の間隔: 168 mm / 前後の車輪の間隔: 146 mm
- 本体（タイヤを除く）: 242×140×140 mm（高さは載せる部品込みの概算）
- 地面から本体の底まで: 8 mm
- 2D LIDAR: RPLIDAR C1（本体上面の中央、地面から取り付け面まで 148 mm）
- Nav2のフットプリント: 旋回円、半径 0.16 m（タイヤ込みの外形の対角の半分）。後退はしない（緊急時の後退は後で考える）
- 深度カメラとIMUは後で足す
- 重さ（推定）: 全体 3.0 kg（本体 2.6 kg、車輪1個 0.1 kg）
- 寸法と重さは `src/maccha_description/urdf/maccha.urdf.xacro` の先頭にまとめ、数字だけ直せるようにする

## ルール

- build/install/logはコミットしない。依存はpackage.xmlに書く
- 説明は日本語で簡潔に。変更するときは理由も一言添える
- 小さく進めて、区切りごとにコミットを提案する

## コマンド

```bash
colcon build --symlink-install
source install/setup.bash
ros2 launch maccha_description display.launch.py            # rviz2で表示
ros2 launch maccha_description display.launch.py gui:=true  # スライダーで車輪を回す

ros2 launch maccha_bringup bringup.launch.py               # Gazebo + rviz2
ros2 launch maccha_bringup bringup.launch.py gz_gui:=false # Gazeboの画面なし（軽い）
ros2 launch maccha_bringup bringup.launch.py sim:=false    # 実機（ドライバは未実装）
ros2 run teleop_twist_keyboard teleop_twist_keyboard       # キーボード操作（別ターミナル）

ros2 launch maccha_bringup slam.launch.py                  # Gazebo + rviz2 + 地図作り
# 地図の保存（slam.launch.pyを動かしたまま、ワークスペースの先頭で。同名は上書き）
ros2 run nav2_map_server map_saver_cli -f src/maccha_bringup/maps/room

ros2 launch maccha_bringup nav.launch.py                   # Gazebo + rviz2 + Nav2（2D Goal Poseで目的地を指定）
```

## WSLでの通信設定

WSLでROSを使うターミナルでは、次の設定が必要（`~/.bashrc`に書いておく）。

```bash
export FASTRTPS_DEFAULT_PROFILES_FILE=/home/robostep/local/ws1_nav2_ros/config/fastdds_wsl.xml
```

理由: WSLのmirroredネットワークでは127.0.0.1宛ての1472バイトを超えるUDPが届かず、
ノードどうしが見つからない（rviz2にモデルもTFも出ない）。送信サイズを1400バイト以下に抑えて避ける。

## 予定

1. rviz2でモデルを表示（maccha_description）
2. Gazeboで走らせる（maccha_gazebo、maccha_bringup）
3. slam_toolboxで地図を作る（maccha_bringupのslam.launch.py、地図はmaps/）
4. Nav2で走らせる（maccha_bringupのnav.launch.py）← 今ここ

先の段階には、ユーザーの確認を得てから進む。
