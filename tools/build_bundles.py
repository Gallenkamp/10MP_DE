import sys, os, json, hashlib, UnityPy
SRC = sys.argv[1]; OUT = sys.argv[2]; TR = sys.argv[3]; os.makedirs(OUT, exist_ok=True)
tr = json.load(open(TR, encoding='utf-8'))
shared_env = UnityPy.load(os.path.join(SRC, 'localization-assets-shared_assets_all.bundle'))
keymap = {}
for o in shared_env.objects:
    if o.type.name == 'MonoBehaviour':
        t = o.read_typetree(); keymap[o.path_id] = {e['m_Id']: e['m_Key'] for e in t['m_Entries']}
def h(s): return hashlib.md5(s.encode()).hexdigest()

def rename_cab(env, newcab):
    bf = env.file
    old = list(bf.files.keys())[0]
    sf = bf.files.pop(old)
    sf.name = newcab
    bf.files[newcab] = sf
    for di in getattr(bf, 'm_DirectoryInfo', []) or []:
        if di.path == old: di.path = newcab
    return old, sf

def build(src_name, dst_name, cabseed, transform):
    env = UnityPy.load(os.path.join(SRC, src_name))
    newcab = 'CAB-' + h(cabseed)
    old, sf = rename_cab(env, newcab)
    abname = h(cabseed + 'ab')
    transform(env, sf, abname)
    data = env.file.save(packer='lz4')
    p = os.path.join(OUT, dst_name); open(p, 'wb').write(data)
    print('wrote', p, len(data), 'cab', newcab, 'abname', abname, 'oldcab', old)
    return abname, len(data)

def tables(env, sf, abname):
    for o in list(sf.objects.values()):
        t = o.read_typetree()
        if o.type.name == 'AssetBundle':
            t['m_Name'] = t['m_AssetBundleName'] = abname + '.bundle'
            t['m_Container'] = [[p.replace('_en.asset', '_de.asset'), v] for p, v in t['m_Container']]
        elif o.type.name == 'MonoBehaviour':
            base = t['m_Name'][:-3]
            assert t['m_Name'].endswith('_en')
            t['m_Name'] = base + '_de'; t['m_LocaleId']['m_Code'] = 'de'
            km = keymap[t['m_SharedData']['m_PathID']]
            for e in t['m_TableData']:
                e['m_Localized'] = tr[base][km[e['m_Id']]]
        o.save_typetree(t)

def locale(env, sf, abname):
    keep = 6073373270906492580  # Japanese -> German
    for pid, o in list(sf.objects.items()):
        if o.type.name == 'MonoBehaviour' and pid != keep:
            del sf.objects[pid]
    for o in list(sf.objects.values()):
        t = o.read_typetree()
        if o.type.name == 'AssetBundle':
            t['m_Name'] = t['m_AssetBundleName'] = abname + '.bundle'
            c = [x for x in t['m_Container'] if x[1]['asset']['m_PathID'] == keep]
            pi, ps = c[0][1]['preloadIndex'], c[0][1]['preloadSize']
            t['m_PreloadTable'] = t['m_PreloadTable'][pi:pi+ps]
            c[0][1]['preloadIndex'] = 0
            c[0] = ('Assets/Localization/Locales/German (de).asset', c[0][1])
            t['m_Container'] = c
        else:
            t['m_Name'] = 'German (de)'; t['m_LocaleName'] = 'German (de)'
            t['m_Identifier']['m_Code'] = 'de'; t['m_SortOrder'] = 3
        o.save_typetree(t)

r1 = build('localization-string-tables-english(en)_assets_all.bundle', 'localization-string-tables-german(de)_assets_all.bundle', '10MP-german-stringtables', tables)
r2 = build('localization-locales_assets_all.bundle', 'localization-locales-german_assets_all.bundle', '10MP-german-locale', locale)
json.dump({'tables': r1, 'locale': r2}, open(os.path.join(OUT, 'build_info.json'), 'w'))
