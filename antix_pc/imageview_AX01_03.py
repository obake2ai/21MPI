
import os
import subprocess
import time
from pathlib import Path
import random
from PIL import Image

# 指定したフォルダのパス
axname = 'AX01'
folder_path_A = f'/home/antix01/GDrive/{axname}/01'
folder_path_B = f'/home/antix01/GDrive/{axname}/02'

# fehプロセスの最大数
max_feh_processes = 300

# 画面解像度
screen1_width = 1920 * 2
screen1_height = 1080 * 2
screen2_width = screen1_width
screen2_height = screen1_height
screen2_start_x = screen1_width

# fehプロセスリスト
feh_processes = {}

while True:
    # 同期
    subprocess.run(['rclone', 'sync', f'googledrive:/HATRA24SS/21M/{axname}/01', folder_path_A])
    subprocess.run(['rclone', 'sync', f'googledrive:/HATRA24SS/21M/{axname}/02', folder_path_B])

    # 最新ファイルを取得
    latest_file_A = max(Path(folder_path_A).glob('*'), key=os.path.getctime, default=None)
    latest_file_B = max(Path(folder_path_B).glob('*'), key=os.path.getctime, default=None)

    for latest_file in [latest_file_A, latest_file_B]:
        if latest_file:
            with Image.open(latest_file) as img:
                width, height = img.size

            x_position = random.randint(0, screen1_width - width)
            y_position = random.randint(0, screen1_height - height)

            process = subprocess.Popen(['feh', '--geometry', f'{width}x{height}+{x_position}+{y_position}', str(latest_file)])
            feh_processes[process.pid] = process

            # fehプロセスが最大数を超えた場合、最も古いプロセスを終了
            if len(feh_processes) > max_feh_processes:
                oldest_pid = min(feh_processes.keys())
                oldest_process = feh_processes.pop(oldest_pid)
                oldest_process.kill()

    # 10秒待機
    time.sleep(1)

