set -eu
../virtualkarting/.venv/bin/python driving.py --video
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 320x200 -r 25 -i player.rgb -vf scale=960:600:flags=neighbor -c:v libx264 -crf 14 -pix_fmt yuv420p -movflags +faststart VK2-player.mp4
ffmpeg -v error -y -i VK2-player.mp4 -vf "select='eq(n,5)+eq(n,55)+eq(n,110)+eq(n,121)+eq(n,130)+eq(n,155)',scale=320:200,tile=2x3" -frames:v 1 player-review.png
