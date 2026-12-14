set -eu
gcc -shared -fPIC -O3 raster.c -o raster.so -lm
python animate.py
ffmpeg -v error -y -framerate 12.5 -i frames/%03d.png -filter_complex "scale=816:578:flags=lanczos,split[s0][s1];[s0]palettegen=stats_mode=full:max_colors=124[p];[s1][p]paletteuse=dither=none:diff_mode=rectangle" -loop 0 results/onar-rise.gif
