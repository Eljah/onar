set -eu
export OPENBLAS_NUM_THREADS=1
gcc -shared -fPIC -O3 raster.c -o raster.so -lm
python animate.py
ffmpeg -v error -y -framerate 12.5 -i frames/%03d.png -pix_fmt yuv420p -crf 16 -movflags +faststart results/ONAR14.mp4
ffmpeg -v error -y -framerate 12.5 -i frames/%03d.png -filter_complex "scale=720:510:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=112[p];[s1][p]paletteuse=dither=none:diff_mode=rectangle" -loop 0 results/ONAR14.gif
