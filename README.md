# LEVIPI (21MPI)

Google Drive の `HATRA24SS/21M/AX01/<番号>/` に置かれた生成画像を、表示機が rclone で 10 秒ごとに取り直し、feh で画面に出す仕組み。

2026-12-08 に、最後まで残っていた表示機 (antiX の PC、ユーザー `antix01`) からスクリプトと設定を回収して、このリポジトリに足した。その PC は別の展示に使うため、この仕組みは止めてある。生成画像・ログ・rclone の設定 (Drive の認証情報) は、このリポジトリには入れていない。

## Raspberry Pi 用 (`/home/pi`)

| ファイル | 働き |
|---|---|
| `sync_image_21m.py <番号>` | `AX01/<番号>/` を `~/sync/` に同期し、いちばん新しい画像を全画面で出す |
| `run_with_delay.sh <番号>` | 5 秒待ってから `sync_image_21m.py` を起動する |
| `play_loop_video.py <動画>` | omxplayer で動画をループ再生する (2024-09-20) |
| `check_and_restart.sh` | `play_loop_video.py` が止まっていたら起動し直す (2024-09-20) |

## antiX の PC 用 (`/home/antix01`)

| ファイル | 働き |
|---|---|
| `75_sync_image_21m.py 01` | `sync_image_21m.py` と同じ仕組みで、画像を 90 度回してから全画面で出す |
| `75_run_with_delay.sh` | 2 秒待ってから `75_sync_image_21m.py` を起動する。PC にあったままの形で入れた。`python3` が 2 回書かれているため、この行は起動に失敗する |
| `antix_pc/crontab.txt` | cron の設定。毎分 `75_sync_image_21m.py 01` を 1 本起動し、30 分ごとに同期スクリプト・feh・rclone を止めて起動し直し、swap を入れ直す |
| `antix_pc/bashrc_excerpt.sh` | `.bashrc` の末尾。端末を開くたびにこのリポジトリを `git reset --hard` して取り直し、マウスの矢印を消す |
| `antix_pc/imageview_AX01*.py` | 2023-12 の版。`~/GDrive/AX01` の画像を feh の窓として画面のあちこちに開き、窓が上限を超えると古いものから閉じる。`_02` 以降は 2 画面 (`01` と `02` のフォルダ) で、窓の上限は版によって 30〜300 |
