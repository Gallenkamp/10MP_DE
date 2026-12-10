import sys, os, struct, json, hashlib
from catalog import Cat, MAX
src, bundledir, dst = sys.argv[1], sys.argv[2], sys.argv[3]
c = Cat(open(src, 'rb').read()); orig_len = len(c.b)
info = json.load(open(os.path.join(bundledir, 'build_info.json')))
def app(raw):            # raw bytes, no prefix
    o = len(c.b); c.b += raw; return o
def app_pref(raw):       # size-prefixed, returns offset after prefix
    c.b += struct.pack('<I', len(raw)); return app(raw)
def wstr(s):
    try: return app_pref(s.encode('ascii'))
    except UnicodeEncodeError: return app_pref(s.encode('utf-16-le')) | 0x80000000
def warr(vals): return app_pref(b''.join(struct.pack('<I', v) for v in vals))
def rawloc(o): return list(struct.unpack_from('<IIIIiII', c.b, o))
def wloc(fields): return app(struct.pack('<IIIIiII', *fields))
keys = c.arr(c.header()['keys'], 'II')
byname = {c.obj(k): (k, ls) for k, ls in keys}
str_type = struct.unpack_from('<II', c.b, keys[0][0])[0]
def wkey(s): return app(struct.pack('<II', str_type, app(struct.pack('<IHH', wstr(s), 0, 0))))
def single(name): return c.arr(byname[name][1], 'I')[0][0]

BS = chr(92); RT = '{UnityEngine.AddressableAssets.Addressables.RuntimePath}' + BS + 'StandaloneWindows64' + BS
new_keys = []  # (keyname, [locs])
def bundle_loc(template_key, fname, abname, size):
    t = rawloc(single(template_key))
    tid, oid = struct.unpack_from('<II', c.b, t[5])
    h, bn, crc, sz, com = struct.unpack_from('<IIIII', c.b, oid)
    sd = app(struct.pack('<IIIII', app(hashlib.md5(fname.encode()).digest()), wstr(abname), 0, size, com))
    t[5] = app(struct.pack('<II', tid, sd))
    pk = fname.replace('.bundle', '') + '_' + hashlib.md5((fname + 'k').encode()).hexdigest() + '.bundle'
    t[0] = wstr(pk); t[1] = wstr(RT + fname)
    o = wloc(t); new_keys.append((pk, [o])); return o

monos = single('9f49111808a92af1387bee251968e560_monoscripts_f171258d4f23b4d711b4a73fb37c8067.bundle')
shared = single('localization-assets-shared_assets_all_660bf5829c05a8bfb12f728d6209ec77.bundle')
tabfile = 'localization-string-tables-german(de)_assets_all.bundle'
locfile = 'localization-locales-german_assets_all.bundle'
LBt = bundle_loc('localization-string-tables-english(en)_assets_all_196999e1279dfaf1c92a13bb72a89951.bundle', tabfile, info['tables'][0], os.path.getsize(os.path.join(bundledir, tabfile)))
LBl = bundle_loc('localization-locales_assets_all_cfaf568ad8e21b4ab1a98e9fa74b58e5.bundle', locfile, info['locale'][0], os.path.getsize(os.path.join(bundledir, locfile)))

# Locale asset
t = rawloc(single('Japanese (ja)'))
t[0] = wstr('German (de)'); t[1] = wstr('Assets/Localization/Locales/German (de).asset'); t[3] = warr([LBl, monos])
Lloc = wloc(t); new_keys.append(('German (de)', [Lloc]))

# string tables
tdeps = warr([LBt, shared, monos]); tables = []
for name in sorted(n for n in byname if isinstance(n, str) and n.endswith('_ja')):
    base = name[:-3]; t = rawloc(single(name))
    t[0] = wstr(base + '_de'); t[1] = wstr('Assets/Localization/Strings/%s_de.asset' % base); t[3] = tdeps
    o = wloc(t); tables.append(o); new_keys.append((base + '_de', [o]))
new_keys.append(('Locale-de', tables))

# labels: Locale, Preload
repl = {}
repl['Locale'] = warr([x[0] for x in c.arr(byname['Locale'][1], 'I')] + [Lloc])
ja_tables = set(x[0] for x in c.arr(byname['Locale-ja'][1], 'I'))
pre = [x[0] for x in c.arr(byname['Preload'][1], 'I')]
pre_de = [tables[sorted(x[0] for x in c.arr(byname['Locale-ja'][1],'I')).index(p)] for p in pre if p in ja_tables] if False else None
# map ja->de by table name for Preload
ja2de = {}
for (kname, locs) in new_keys:
    if kname.endswith('_de') and kname != 'Locale-de':
        ja2de[single(kname[:-3] + '_ja')] = locs[0]
repl['Preload'] = warr(pre + [ja2de[p] for p in pre if p in ja2de])

kd = []
for k, ls in keys:
    n = c.obj(k); kd.append((k, repl.get(n, ls)))
for n, locs in new_keys:
    kd.append((wkey(n), warr(locs)))
koff = app_pref(b''.join(struct.pack('<II', a, b) for a, b in kd))
struct.pack_into('<I', c.b, 8, koff)
open(dst, 'wb').write(c.b)
print('orig', orig_len, 'new', len(c.b), 'keys', len(keys), '->', len(kd), 'preload+', len(repl) and len([p for p in pre if p in ja2de]))
