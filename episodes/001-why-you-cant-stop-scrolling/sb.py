"""Storyboard stills from the real renderer with the real captions burned in (libass, same captions.ass).
  python3 sb.py t1 t2 ...        -> shots/t_<t>.png + storyboard/sb_<t>.png + /tmp/sb_strip.jpg (review strip)"""
import sys, os, subprocess
from PIL import Image
PRJ = os.path.dirname(os.path.abspath(__file__)); os.chdir(PRJ)
ROOT = os.path.abspath(os.environ.get('VDS_ENGINE') or os.path.join(PRJ, '..', '..', 'engine'))  # the engine: video-director-skill (scripts/setup.sh puts it in ./engine)
ts = [float(a) for a in sys.argv[1:]]
subprocess.run([sys.executable, 'render.py', 'stills'] + [f'{t}' for t in ts], check=True)
os.makedirs('storyboard', exist_ok=True)
for t in ts:
    shot = f'shots/t_{t:05.2f}.png'; out = f'storyboard/sb_{t:05.2f}.png'
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', shot,
                    '-vf', f'setpts=PTS+{t:.3f}/TB,subtitles=captions.ass:fontsdir={ROOT}/fonts', '-frames:v', '1', '-update', '1', out], check=True)
ims = [Image.open(f'storyboard/sb_{t:05.2f}.png').convert('RGB').resize((432, 768)) for t in ts]
strip = Image.new('RGB', (len(ims) * 440, 768), (90, 90, 90))
for k, im in enumerate(ims): strip.paste(im, (k * 440, 0))
strip.save('/tmp/sb_strip.jpg', quality=88); print('strip', len(ims))
