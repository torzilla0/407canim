# PSA-RE BVA_ZF tanimlarindan ZfData.java uretir (prototux/PSA-RE, Apache 2.0)
import yaml, glob, sys, os
src = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/prototux/psa-re/diag/AEE2004.full/BVA/BVA_ZF'
out = sys.argv[2] if len(sys.argv) > 2 else 'ZfData.java'
def js(s): return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'
params, enums = [], []
for f in sorted(glob.glob(src + '/lids/*.yml')):
    d = yaml.safe_load(open(f))
    lid = d['lid']
    for name, p in (d.get('params') or {}).items():
        b = str(p.get('bits'))
        if '-' in b: a, c = b.split('-')
        else: a = c = b
        sb, sbit = map(int, a.split('.')); eb, ebit = map(int, c.split('.'))
        t = p.get('type')
        if t is None: continue
        kind = 1 if t in ('bytes', 'bcd') else 0
        fac = float(p.get('factor') or 1.0); off = float(p.get('offset') or 0.0)
        u = p.get('units') or ''
        params.append(f'        {{0x{lid:02X}, {js(name)}, {sb}, {sbit}, {eb}, {ebit}, {kind}, {fac}, {off}, {js(u)}}},')
        for k, v in (p.get('values') or {}).items():
            lab = (v or {}).get('en') if isinstance(v, dict) else v
            if lab is None: continue
            enums.append(f'        {{"{lid:02X}", {js(name)}, "{int(k)}", {js(lab)}}},')
dt = yaml.safe_load(open(src + '/dtcs.yml'))
dtcs = []
for k, v in dt.items():
    if k == 'failure_types' or not isinstance(v, dict): continue
    lab = (v.get('display_name') or {}).get('en')
    if lab: dtcs.append(f'        {{{js(k)}, {js(lab)}}},')
open(out, 'w').write('''package com.obdkayit.app;

/**
 * ZF otomatik sanziman beyni (PSA BVA_ZF) KWP2000 tanimlari.
 * prototux/PSA-RE (Apache License 2.0), diag/AEE2004.full/BVA/BVA_ZF'den araclar/zf_uret.py ile uretildi.
 */
final class ZfData {
    private ZfData() { }

    /** {lid, name, startByte, startBit, endByte, endBit, kind(0=sayi,1=hex), factor, offset, units} */
    static final Object[][] PARAMS = {
''' + '\n'.join(params) + '''
    };

    /** {lid hex, param, deger, anlami} */
    static final String[][] ENUMS = {
''' + '\n'.join(enums) + '''
    };

    static final String[][] DTCS = {
''' + '\n'.join(dtcs) + '''
    };
}
''')
print(len(params), 'param', len(enums), 'enum', len(dtcs), 'dtc')
