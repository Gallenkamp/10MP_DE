import struct, sys, json
MAX=0xFFFFFFFF; UNI=0x80000000; DYN=0x40000000; MASK=0x3fffffff
class Cat:
    def __init__(s, data): s.b=bytearray(data)
    def u32(s,o): return struct.unpack_from('<I',s.b,o)[0]
    def i32(s,o): return struct.unpack_from('<i',s.b,o)[0]
    def arr(s,o,fmt):
        if o==MAX: return None
        size=s.u32(o-4); n=struct.calcsize('<'+fmt)
        return [struct.unpack_from('<'+fmt,s.b,o+i*n) for i in range(size//n)]
    def auto(s,i):
        if i==MAX: return None
        if i&UNI:
            o=i&MASK; l=s.u32(o-4); return s.b[o:o+l].decode('utf-16-le')
        l=s.u32(i-4); return s.b[i:i+l].decode('ascii')
    def dstr(s,i,sep):
        if i==MAX: return None
        if sep and (i&DYN):
            parts=[]
            while i!=MAX:
                sid,nxt=struct.unpack_from('<II',s.b,i&MASK); parts.append(s.auto(sid)); i=nxt
            return sep.join(reversed(parts))
        return s.auto(i)
    def typ(s,o):
        if o==MAX: return None
        a,c=struct.unpack_from('<II',s.b,o); return (s.dstr(a,'.'), s.dstr(c,'.'))
    def obj(s,o):
        if o==MAX: return None
        tid,oid=struct.unpack_from('<II',s.b,o); t=s.typ(tid); cn=t[1]
        if oid==MAX: return (cn,None)
        if cn=='System.String':
            sid,sep=struct.unpack_from('<IH',s.b,oid); return s.dstr(sid,chr(sep) if sep else '')
        if cn=='System.Int32': return ('int',s.i32(oid))
        if cn.endswith('AssetBundleRequestOptions'):
            h,bn,crc,size,com=struct.unpack_from('<IIIII',s.b,oid)
            return {'hash':s.b[h:h+16].hex(),'bundleName':s.dstr(bn,'_'),'crc':crc,'size':size,'common':s.b[com:com+8].hex(),'_off':oid}
        return (cn,oid)
    def header(s): return dict(zip('magic version keys ids instProv sceneProv initObjs buildHash'.split(), struct.unpack_from('<iiIIIIII',s.b,0)))
    def loc(s,o):
        pk,iid,prov,dep,dh,extra,tid=struct.unpack_from('<IIIIiII',s.b,o)
        return {'off':o,'primaryKey':s.dstr(pk,'/'),'internalId':s.dstr(iid,'/'),'provider':s.dstr(prov,'.'),
                'deps':[d[0] for d in (s.arr(dep,'I') or [])],'depOff':dep,'type':s.typ(tid),'data':s.obj(extra)}
    def keys(s):
        h=s.header(); return [(s.obj(k), ls) for k,ls in s.arr(h['keys'],'II')]
if __name__=='__main__':
    c=Cat(open(sys.argv[1],'rb').read())
    print(c.header())
    for k,ls in c.keys():
        locs=[x[0] for x in c.arr(ls,'I')]
        print('KEY',repr(k),'->',locs)
    seen=set()
    for k,ls in c.keys():
        for (o,) in c.arr(ls,'I'):
            if o in seen: continue
            seen.add(o); print('LOC',json.dumps(c.loc(o),ensure_ascii=False))
