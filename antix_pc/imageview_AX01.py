
import os
import subprocess
import time
from pathlib import Path
import random
from PIL import Image

# 指定したフォルダのパス
axname='AX01'
folder_path = f'/home/antix01/GDrive/{axname}'

# fehプロセスの最大数
max_feh_processes = 30

# 画面解像度を固定値として設定
screen_width = 1920*2  # 画面の幅
screen_height = 1080*2  # 画面の高さ

# fehプロセスリスト
feh_processes = []

# ウィンドウの初期位置（ランダム）
x_position = random.randint(0, screen_width)
y_position = random.randint(0, screen_height)

# 画面縦の5%を計算
vertical_offset = screen_height * 0.01

while True:
    # 指定フォルダ内の最新ファイルを取得
    subprocess.run(['rclone', 'sync', f'googledrive:/HATRA24SS/21M/{axname}/', folder_path])
    latest_file = max(Path(folder_path).glob('*'), key=os.path.getctime, default=None)

    if latest_file:
        # 画像サイズの取得
        with Image.open(latest_file) as img:
            width, height = img.size

        # fehで最新ファイルを表示（位置指定）
        process = subprocess.Popen(['feh', '--geometry', f'{width}x{height}+{x_position}+{y_position}', str(latest_file)])
        feh_processes.append(process)

        # fehプロセスが最大数を超えた場合、最も古いプロセスを終了
        if len(feh_processes) > max_feh_processes:
            oldest_process = feh_processes.pop(0)
            oldest_process.kill()

        # 位置更新（左下に移動）
        x_position -= vertical_offset
        y_position += vertical_offset

        # 画面端を超えた場合、上部へ折り返し
        if x_position < 0 or y_position > screen_height - height:
            x_position = random.randint(0, screen_width - width)
            y_position = 0

    # 10秒待機
    time.sleep(10)
