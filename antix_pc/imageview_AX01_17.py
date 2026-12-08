
import os
import sys
import subprocess
import time
from pathlib import Path
import random
from PIL import Image
from datetime import datetime

if len(sys.argv) != 2 or sys.argv[1] not in ['01', '02']:
    print("Error: Invalid argument. Please specify '01' or '02'.")
    sys.exit(1)

# 指定したフォルダのパス
ax_idx = sys.argv[1]
axname=f'AX{ax_idx}'
folder_path_A = f'/home/antix{ax_idx}/GDrive/{axname}/01'
folder_path_B = f'/home/antix{ax_idx}/GDrive/{axname}/02'

# Scale
UP_SCALE = 3
VIDEO_ZOOM = 0

# fehプロセスの最大数
max_feh_processes = 35

# 画面解像度を固定値として設定
screen1_width = 1920*2  # 画面の幅
screen1_height = 1080*2  # 画面の高さ
screen2_width = screen1_width
screen2_height = screen1_height
# fehプロセスリスト

screen2_start_x = screen1_width

feh_processes_A = {}
feh_processes_B = {}

# ウィンドウの初期位置（ランダム）
x_position_A = random.randint(0, screen1_width)
y_position_A = random.randint(0, screen1_height)
x_position_B = random.randint(screen2_start_x, screen2_start_x + screen2_width)
y_position_B = random.randint(0, screen2_height)

# 画面縦の5%を計算
vertical_offset = screen1_height * 0.01

# ログファイルの保存場所を指定
log_file_name = datetime.now().strftime("%Y%m%d%H%M%S") + "_log.txt"
log_file_path = os.path.join(f'/home/antix{ax_idx}/log/', log_file_name)  
os.makedirs(os.path.dirname(log_file_path), exist_ok=True)

def log_message(message):
    print (message)
    with open(log_file_path, 'a') as log_file:
        log_file.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {message}\n")

def open_image_viewer(file_path, width, height, x_position, y_position):
    if file_path.suffix.lower() == '.gif':
        # GIFの場合、mpvでループ再生
        #return subprocess.Popen(['mpv', '--loop', f'--video-zoom={VIDEO_ZOOM}', '--geometry=' + f'{width}x{height}-{x_position}-{y_position}', str(file_path)])
        return subprocess.Popen(['feh', '--geometry', f'{width}x{height}+{x_position}+{y_position}', '--auto-zoom', str(file_path)])
    else:
        # GIF以外の場合、fehで表示
        return subprocess.Popen(['feh', '--geometry', f'{width}x{height}+{x_position}+{y_position}', '--auto-zoom', str(file_path)])

while True:
    # 指定フォルダ内の最新ファイルを取得
    subprocess.run(['rclone', 'sync', f'googledrive:/HATRA24SS/21M/{axname}/01', folder_path_A])
    latest_file_A = max(Path(folder_path_A).glob('*'), key=os.path.getctime, default=None)

    if latest_file_A:
        with Image.open(latest_file_A) as img:
            original_width, original_height = img.size
            width = original_width * UP_SCALE
            height = original_height * UP_SCALE

        #x_position_A = (x_position_A + vertical_offset) % screen1_width
        #y_position_A = (y_position_A + vertical_offset) % screen1_height
        x_position_A = random.randint(0, screen1_width - width)
        y_position_A = random.randint(0, screen1_height - height)

        process = open_image_viewer(latest_file_A, width, height, x_position_A, y_position_A)
        feh_processes_A[process.pid] = {'process': process, 'start_time': datetime.now()}
        log_message(f'A add PID:{process.pid} | {process}')

    if len(feh_processes_A) > max_feh_processes:
        oldest_pid = min(feh_processes_A, key=lambda pid: feh_processes_A[pid]['start_time'])
        oldest_process = feh_processes_A.pop(oldest_pid)
        oldest_process['process'].kill()
        log_message(f'A PID List: {feh_processes_A.keys()}')
        log_message(f'A kill PID:{oldest_pid} | {oldest_process}')  

    subprocess.run(['rclone', 'sync', f'googledrive:/HATRA24SS/21M/{axname}/02', folder_path_B])
    latest_file_B = max(Path(folder_path_B).glob('*'), key=os.path.getctime, default=None)

    if latest_file_B:
        with Image.open(latest_file_B) as img:
            original_width, original_height = img.size
            width = original_width * UP_SCALE
            height = original_height * UP_SCALE

        #x_position_B = screen2_start_x + (x_position_B - screen2_start_x + vertical_offset) % screen2_width
        #y_position_B = (y_position_B + vertical_offset) % screen2_height
        x_position_B = random.randint(screen2_start_x, screen2_start_x + screen2_width - width)
        y_position_B = random.randint(0, screen2_height - height)

        process = open_image_viewer(latest_file_B, width, height, x_position_B, y_position_B)
        feh_processes_B[process.pid] = {'process': process, 'start_time': datetime.now()}
        log_message(f'B add PID:{process.pid} | {process}')

    # fehプロセスが最大数を超えた場合、最も古いプロセスを終了
    if len(feh_processes_B) > max_feh_processes:
        oldest_pid = min(feh_processes_B, key=lambda pid: feh_processes_B[pid]['start_time'])
        oldest_process = feh_processes_B.pop(oldest_pid)
        oldest_process['process'].kill()
        log_message(f'B PID List: {feh_processes_B.keys()}')
        log_message(f'B kill PID:{oldest_pid} | {oldest_process}')
    # 10秒待機
    time.sleep(10)
