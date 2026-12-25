import json,re,sys,marisa_trie
sys.path.insert(0,'/tmp/claude-0/s/664455173977/scratchpad/dic/x')
import importlib.util
t=marisa_trie.BytesTrie(); t.load('/tmp/claude-0/s/664455173977/scratchpad/dic/x/ukrainian_word_stress/data/stress.trie')
spec=importlib.util.spec_from_file_location('tags','/tmp/claude-0/s/664455173977/scratchpad/dic/x/ukrainian_word_stress/tags.py');T=importlib.util.module_from_spec(spec);spec.loader.exec_module(T)
RS,PS=T.TAGS['Record-separator'],T.TAGS['POS-separator']
extra=['Ті́льки','ти','се́рія','Затемнення']
words=[w for l in json.load(open('lines.json')) for w in re.findall(r"[А-Яа-яІіЇїЄєҐґ'́]+",l[2])]+extra[:3]
for w in dict.fromkeys(words):
    plain=w.replace('\u0301','')
    if len(re.findall('[аеєиіїоуюяАЕЄИІЇОУЮЯ]',plain))<2: continue
    mine=w.find('\u0301')  # index after stressed vowel
    v=t.get(plain) or t.get(plain.lower())
    if not v: print('NOT FOUND',w); continue
    v=v[0]
    opts=[[b for b in (r.partition(PS)[0] if RS in v else r)] for r in (v.split(RS) if RS in v else [v]) if r]
    opts={tuple(o) for o in opts}
    print(w,'OK' if (mine,) in opts else 'MISMATCH', sorted(plain[:o[0]]+'\u0301'+plain[o[0]:] for o in opts if o))
