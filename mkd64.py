import sys
# Escriu una imatge .d64 (35 pistes) amb fitxers PRG seqüencials.
SPT=lambda t: 21 if t<=17 else 19 if t<=24 else 18 if t<=30 else 17
def off(t,s): return sum(SPT(i) for i in range(1,t))*256+s*256
def build(out, name, files):
    img=bytearray(683*256)
    free={t:set(range(SPT(t))) for t in range(1,36)}
    free[18]=set()
    def alloc():
        for t in range(1,36):
            for s in sorted(free[t]):
                free[t].discard(s); return t,s
        raise SystemExit('disc ple')
    dir_entries=[]
    for fname,data in files:
        chunks=[data[i:i+254] for i in range(0,len(data),254)] or [b'']
        secs=[alloc() for _ in chunks]
        for k,(t,s) in enumerate(secs):
            o=off(t,s); blk=bytearray(256)
            if k+1<len(secs):
                nt,ns=secs[k+1]; blk[0]=nt; blk[1]=ns
            else:
                blk[0]=0; blk[1]=len(chunks[k])+1
            blk[2:2+len(chunks[k])]=chunks[k]
            img[o:o+256]=blk
        dir_entries.append((fname,secs[0],len(secs)))
    # BAM i directori
    bam=bytearray(256)
    bam[0]=18; bam[1]=1; bam[2]=0x41
    for t in range(1,36):
        base=4+(t-1)*4
        if t==18: bam[base]=0; continue
        bam[base]=len(free[t])
        bits=[0,0,0]
        for s in range(SPT(t)):
            if s in free[t]: bits[s//8]|=1<<(s%8)
        bam[base+1:base+4]=bytes(bits)
    lab=name.ljust(16,'\xa0')
    bam[0x90:0x90+16]=lab.encode('latin1')
    bam[0xa2:0xa4]=b'01'; bam[0xa5:0xa7]=b'2A'
    img[off(18,0):off(18,0)+256]=bam
    dsec=bytearray(256); dsec[0]=0; dsec[1]=0xff
    for i,(fname,(t,s),n) in enumerate(dir_entries):
        o=2+i*32
        if o+32>256: break
        e=bytearray(32); e[0]=0x82; e[1]=t; e[2]=s
        e[3:19]=fname.ljust(16,'\xa0').encode('latin1')
        e[28]=n&0xff; e[29]=n>>8
        dsec[o:o+32]=e
    img[off(18,1):off(18,1)+256]=dsec
    open(out,'wb').write(img)
if __name__=='__main__':
    out=sys.argv[1]; name=sys.argv[2]
    files=[]
    for a in sys.argv[3:]:
        p,fn=a.split('=',1)
        files.append((fn,open(p,'rb').read()))
    build(out,name,files)
    print('ok',out)
