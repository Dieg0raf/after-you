#!/bin/zsh
# join the parts, add sound, make master and share copy
cd ${0:h}; FF=$(./venv/bin/python -c "import imageio_ffmpeg as i;print(i.get_ffmpeg_exe())"); for i in 1 2 3 4; do echo "file 's$i.mp4'"; done > enc/l.txt
$FF -y -loglevel error -f concat -safe 0 -i enc/l.txt -i f2_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart -metadata title="AFTER YOU" enc/after-you-master.mp4 && echo master ok
nice $FF -y -loglevel error -i enc/after-you-master.mp4 -c:v libx264 -preset medium -crf 23 -maxrate 4M -bufsize 8M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart enc/after-you-share.mp4 && echo share ok; command ls -l enc/*.mp4 | awk '{print $5,$NF}'
