set -eu
../virtualkarting/.venv/bin/python cockpit.py
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 320x200 -r 25 -i cockpit.rgb -vf scale=960:600:flags=neighbor -c:v libx264 -crf 14 -pix_fmt yuv420p -movflags +faststart VK2-cockpit.mp4
