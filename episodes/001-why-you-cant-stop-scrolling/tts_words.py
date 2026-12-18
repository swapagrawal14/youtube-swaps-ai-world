"""Repo's tts_cartesia.py, word timestamps only (this voice/model rejects add_phoneme_timestamps). Key + voice from env, never printed."""
import sys, os, json, concurrent.futures as cf
PRJ = os.path.dirname(os.path.abspath(__file__)); os.chdir(PRJ)
ROOT = os.path.abspath(os.environ.get('VDS_ENGINE') or os.path.join(PRJ, '..', '..', 'engine'))  # the engine: video-director-skill (scripts/setup.sh puts it in ./engine)
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import tts_cartesia as T
P = json.load(open('project.json')); key = os.environ['CARTESIA_API_KEY']; v = os.environ['CARTESIA_VOICE_ID']
def go(i):
    s = P['scenes'][i]; out = f'vo/s{i:02d}.wav'
    b = T.build_body(s['vo'], v, P, s, P.get('language', 'en')); b['add_timestamps'] = True
    pcm, words, _ = T.synth(b, key, '2024-11-13')
    T.write_wav(out, pcm); json.dump(words, open(out[:-4] + '.words.json', 'w'))
    return i, round(len(pcm) / (2 * T.SR), 2), len(words), len(s['vo'].split())
only = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else range(len(P['scenes']))
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(go, only): print(r)
