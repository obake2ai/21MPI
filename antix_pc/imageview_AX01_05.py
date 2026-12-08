
import os
import subprocess
import time
from pathlib import Path
import random
from PIL import Image

# 指定したフォルダのパス
axname='AX01'
folder_path_A = f'/home/antix01/GDrive/{axname}/01'
folder_path_B = f'/home/antix01/GDrive/{axname}/02'

# fehプロセスの最大数
max_feh_processes = 100

# 画面解像度を固定値として設定
screen1_width = 1920*2  # 画面の幅
screen1_height = 1080*2  # 画面の高さ
screen2_width = screen1_width
screen2_height = screen1_height
# fehプロセスリスト

screen2_start_x = screen1_width

feh_processes = {}

# ウィンドウの初期位置（ランダム）
x_position = random.randint(0, screen1_width)
y_position = random.randint(0, screen1_height)

# 画面縦の5%を計算
vertical_offset = screen1_height * 0.01

while True:
    # 指定フォルダ内の最新ファイルを取得
    subprocess.run(['rclone', 'sync', f'googledrive:/HATRA24SS/21M/{axname}/01', folder_path_A])
    latest_file_A = max(Path(folder_path_A).glob('*'), key=os.path.getctime, default=None)

    if latest_file_A:
        with Image.open(latest_file_A) as img:
            original_width, original_height = img.size
            width = original_width * 2
            height = original_height * 2

        x_position = random.randint(0, screen1_width - width)
        y_position = random.randint(0, screen1_height - height)

        process = subprocess.Popen(['feh', '--geometry', f'{width}x{height}+{x_position}+{y_position}', '--auto-zoom', str(latest_file_A)])
        feh_processes[process.pid] = process

    subprocess.run(['rclone', 'sync', f'googledrive:/HATRA24SS/21M/{axname}/02', folder_path_B])
    latest_file_B = max(Path(folder_path_B).glob('*'), key=os.path.getctime, default=None)

    if latest_file_B:
        with Image.open(latest_file_B) as img:
            original_width, original_height = img.size
            width = original_width * 2
            height = original_height * 2

        x_position = random.randint(screen2_start_x, screen2_start_x + screen2_width - width)
        y_position = random.randint(0, screen2_height - height)

        process = subprocess.Popen(['feh', '--geometry', f'{width}x{height}+{x_position}+{y_position}', '--auto-zoom', str(latest_file_B)])
        feh_processes[process.pid] = process

    # fehプロセスが最大数を超えた場合、最も古いプロセスを終了
    if len(feh_processes) > max_feh_processes:
        oldest_pid = min(feh_processes.keys())
        oldest_process = feh_processes.pop(oldest_pid)
        oldest_process.kill()

    # 10秒待機
    time.sleep(1)

