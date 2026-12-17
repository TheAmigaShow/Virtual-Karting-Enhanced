set -eu
../virtualkarting/.venv/bin/python drive.py
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 320x200 -r 25 -i drive.rgb -vf scale=960:600:flags=neighbor -c:v libx264 -crf 14 -pix_fmt yuv420p -movflags +faststart VK2-pack.mp4
