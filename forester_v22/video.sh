set -eu
gcc -O3 -fPIC -shared raster.c -lm -o raster.so
python scene.py
ffmpeg -loglevel error -y -framerate 20 -i frames/%03d.png -crf 17 -pix_fmt yuv420p -movflags +faststart results/ONAR22.mp4
ffmpeg -loglevel error -y -i results/ONAR22.mp4 -filter_complex 'fps=10,scale=500:400,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none' -loop 0 results/ONAR22.gif
