# SPDX-License-Identifier: MPL-2.0
"""An invented rekordbox-style drive: made-up tracks, generated audio, analysis files and stems.

make_drive.py OUTPUT_DIR
"""
import sys, struct, pathlib, hashlib, tempfile
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from app.stems import stem, package, waveform, analysis
out = pathlib.Path(sys.argv[1])
if (out / "PIONEER").exists():
    sys.exit(f"{out} already holds a drive: choose an empty folder")
RATE = 44100
ARTISTS = ["Nadia Volt", "Orbit Kids", "Marlowe", "Low Tide", "Ines Prado", "Kaito Mori"]
KEYS = ["8A","9A","10A","8B","5A","7A","11B","4A","12A","1A","2B","6A"]
T = [("Glass Harbour","Nadia Volt",124,"8A"),("Night Bus Home","Orbit Kids",126,"9A"),("Paper Suns","Marlowe",122,"8B"),
     ("Concrete Garden","Low Tide",128,"5A"),("Second Summer","Ines Prado",120,"7A"),("Tidal Memory","Kaito Mori",125,"10A"),
     ("Afterglow Radio","Nadia Volt",127,"11B"),("Velvet Static","Orbit Kids",123,"4A"),("North Pier","Marlowe",130,"12A"),
     ("A Very Long Track Title That Has To Scroll Or Clip (Extended Mix)","Low Tide",121,"1A"),("Soft Machines","Ines Prado",129,"2B"),
     ("Lantern Season","Kaito Mori",118,"6A"),("Ultramarine","Nadia Volt",124,"8A"),("Copper Wire","Orbit Kids",126,"9A"),
     ("Fifth Floor","Marlowe",125,"8A"),("Salt And Neon","Low Tide",128,"5A")]
SECS = 60
def anlz_dir(path):
    h=0
    for c in struct.unpack("<%dH"%(len(path.encode("utf-16-le"))//2),path.encode("utf-16-le")): h=((h*0x5bc9+c)*0x93b5+c)&0xffffffff
    h%=0x30d43; b=lambda n:h>>n&1
    return "/PIONEER/USBANLZ/P%03X/%08X"%(b(0)|b(2)<<1|b(6)<<2|b(7)<<3|b(9)<<4|b(13)<<5|b(16)<<6,h)
STEMS = {0,1,3,6,9}
rng = np.random.default_rng(3)
def synth(i, bpm):
    n = SECS*RATE; t = np.arange(n)/RATE; beat = 60/bpm; ph = t % beat; bar = t/(beat*4)
    sec = (t/(beat*16)).astype(int)
    kick = np.where(ph<.25, np.exp(-ph*14)*np.sin(2*np.pi*(50+90*np.exp(-ph*30))*ph), 0)
    hat = np.where((ph>beat/2)&(ph<beat/2+.04), rng.standard_normal(n)*.3, 0)
    drums = (kick*.55+hat*.35)*np.where(sec%4==0,.45,1)*(t>beat*4)
    root = 55*2**((i*5%12)/12)
    bass = .25*np.sin(2*np.pi*root*t)*(ph>beat*.25)*np.where(sec%4==0,0,1)
    pad = sum(.05*np.sin(2*np.pi*root*4*r*t+r) for r in (1,1.2,1.5))*(0.6+.4*np.sin(2*np.pi*bar/4))
    inst = bass+pad
    phrase = ((t/(beat*8)).astype(int)%3!=1)
    vib = 2*np.pi*(root*8*t+ 1.2*np.sin(2*np.pi*5*t))
    voc = .22*np.sin(vib)*np.clip(np.sin(2*np.pi*t/(beat*2)),0,1)*phrase*(t>beat*8)
    return inst, voc, drums
def s16(x): return (np.clip(x,-1,1)*30000).astype("<i2")
def stereo(x): return np.repeat(s16(x)[:,None],2,1)
def dstr(s):
    if all(ord(c)<128 for c in s) and len(s)<127: return bytes([((len(s)+1)<<1)|1])+s.encode()
    b=s.encode("utf-16-le"); return struct.pack("<BHB",0x90,len(b)+4,0)+b
def tag(name, head, body): return name+struct.pack(">II",12+len(head),12+len(head)+len(body))+head+body
def pmai(tags):
    b=b"".join(tags); return b"PMAI"+struct.pack(">II",28,28+len(b))+struct.pack(">IIII",1,0x10000,0x10000,0)+b
def cols(x, hop):
    m=len(x)//hop+ (len(x)%hop>0); y=np.zeros(m*hop); y[:len(x)]=np.abs(x); return y.reshape(m,hop).max(1)
def resample(e, k):
    idx=np.linspace(0,len(e),k+1).astype(int); return np.array([e[a:max(b,a+1)].max() for a,b in zip(idx,idx[1:])])
def pwv5(e, r,g,b):
    h=np.clip((e*31),0,31).astype(int); v=(np.clip(r,0,7)<<13)|(np.clip(g,0,7)<<10)|(np.clip(b,0,7)<<7)|(h<<2)
    return v.astype(">u2").tobytes()
def rgb(inst,voc,dr):
    tot=np.maximum(inst+voc+dr,1e-6); return ((dr/tot*7).astype(int),(voc/tot*7).astype(int),(inst/tot*7).astype(int))
for q in ("PIONEER/rekordbox","Contents","RX3_STEMS"): (out/q).mkdir(parents=True,exist_ok=True)
tracks=[]
for i,(title,artist,bpm,key) in enumerate(T):
    rel=f"/Contents/{artist}/{title[:40]}.wav"; p=out/rel[1:]
    inst,voc,dr=synth(i,bpm); mix=inst+voc+dr; pcm=stereo(mix)
    rel=f"/Contents/{artist}/{title[:40]}.wav"; p=out/rel[1:]; p.parent.mkdir(exist_ok=True)
    d=pcm.tobytes(); p.write_bytes(b"RIFF"+struct.pack("<I",36+len(d))+b"WAVEfmt "+struct.pack("<IHHIIHH",16,1,2,RATE,RATE*4,4,16)+b"data"+struct.pack("<I",len(d))+d)
    hop=294; ei,ev,ed=(cols(x,hop) for x in (inst,voc,dr)); e=np.clip(cols(mix,hop),0,1); n=len(e)
    adir=anlz_dir(rel); a=out/adir[1:]; a.mkdir(parents=True)
    ppth=tag(b"PPTH",struct.pack(">I",len(rel)*2+2),rel.encode("utf-16-be")+b"\0\0")
    beats=[]; k=0
    while k*60/bpm<SECS: beats.append(struct.pack(">HHI",k%4+1,bpm*100,round(k*60000/bpm))); k+=1
    e4=resample(e,400); e1=resample(e,100)
    pw=bytes((min(31,int(v*31)) | (min(7,int(3+4*(1-v)))<<5)) for v in e4)
    pv=bytes(min(15,int(v*15)) for v in e1)
    def pcob(kind,lst):
        body=b"".join(lst); return tag(b"PCOB",struct.pack(">IHHI",kind,0,len(lst),0xffffffff if not lst else 0),body)
    def pcpt(hot,ms):
        h=b"PCPT"+struct.pack(">II",28,56)+struct.pack(">III",hot,4 if not hot else 0,0x10000)+struct.pack(">HH",0xffff,0xffff)
        return h+struct.pack(">BBHII",1,0,1000,ms,0xffffffff)+b"\0"*16
    hot=[pcpt(1,int(4*60000/bpm)),pcpt(2,int(32*60000/bpm)),pcpt(3,int(64*60000/bpm))]
    dat=pmai([ppth,b"PVBR"+struct.pack(">III",16,1620,0)+b"\0"*1604,
        tag(b"PQTZ",struct.pack(">III",0,0x80000,len(beats)),b"".join(beats)),
        tag(b"PWAV",struct.pack(">II",400,0x10000),pw),tag(b"PWV2",struct.pack(">II",100,0x10000),pv),
        pcob(1,hot),pcob(0,[])])
    r,g,b=rgb(ei,ev,ed)
    c3=bytes((min(31,int(v*31))|(3<<5)) for v in e)
    e12=resample(e,1200); ri,gi,bi=(resample(x,1200) for x in (ed,ev,ei))
    w4=np.zeros((1200,6),np.uint8); w4[:,0]=w4[:,1]=np.clip(e12*127,0,127); w4[:,2]=np.clip(e12*127,0,127)
    w4[:,3]=np.clip(ri*180,0,127); w4[:,4]=np.clip(gi*300,0,127); w4[:,5]=np.clip(bi*200,0,127)
    ext=pmai([ppth,tag(b"PWV3",struct.pack(">III",1,n,0x960000),c3),pcob(1,hot),pcob(0,[]),
        tag(b"PWV5",struct.pack(">III",2,n,0x960305),pwv5(e,r,g,b)),
        tag(b"PWV4",struct.pack(">III",6,1200,0),w4.tobytes())])
    (a/"ANLZ0000.DAT").write_bytes(dat); (a/"ANLZ0000.EXT").write_bytes(ext)
    art=out/f"PIONEER/Artwork/00001"; art.mkdir(parents=True,exist_ok=True)
    im=Image.new("RGB",(240,240),tuple(int(c) for c in rng.integers(30,200,3))); dd=ImageDraw.Draw(im)
    dd.ellipse((40,40,200,200),fill=tuple(int(c) for c in rng.integers(60,255,3))); dd.rectangle((100,20,140,220),fill=tuple(int(c) for c in rng.integers(0,255,3)))
    im.resize((80,80)).save(art/f"a{i+1}.jpg",quality=90); im.save(art/f"a{i+1}_m.jpg",quality=90)
    tracks.append(dict(id=i+1,title=title,artist=ARTISTS.index(artist)+1,key=KEYS.index(key)+1,bpm=bpm*100,path=rel,anlz=adir+"/ANLZ0000.DAT",size=len(d)+44,art=i+1,rating=i%6,file=p.name))
    if i in STEMS:
        with tempfile.TemporaryDirectory() as w:
            w=pathlib.Path(w); inp={}
            for role,x in (("vocals",voc),("drums",dr)):
                f=w/role; f.write_bytes(stem.HEADER.pack(stem.MAGIC,44100,2,2,64,len(x),b"\0"*32)+stereo(x).tobytes()); inp[role]=f
            src=hashlib.sha256(p.read_bytes()).hexdigest(); tpl=analysis.parse(dat,ext); assert tpl, "template"
            comb={}
            for m in range(1,8):
                parts=[(ei if m&1 else 0*ei),(ev if m&2 else 0*ev),(ed if m&4 else 0*ed)]
                em=np.clip(parts[0]+parts[1]+parts[2],0,1); rr,gg,bb=rgb(*parts)
                comb[m]=(pwv5(em,rr,gg,bb),"11"*32)
            wf=w/"x.rx3wave"; waveform.write_combinations(wf,tpl,len(voc),src,comb,b"PWV5")
            package.write(out/"RX3_STEMS"/(p.stem+".rx3stem"),inp,wf,dict(title=title,artist=artist,track_id=str(i+1)))
# --- export.pdb
P=4096
def track_row(t):
    r=bytearray(0x88)
    struct.pack_into("<HHIIIIIHHI",r,0,0x24,0,0xc0700,44100,0,t["size"],t["id"]*7919,19048,30967,t["art"])
    struct.pack_into("<I",r,0x20,t["key"]); struct.pack_into("<I",r,0x30,1411); struct.pack_into("<I",r,0x34,t["id"])
    struct.pack_into("<I",r,0x38,t["bpm"]); struct.pack_into("<II",r,0x3c,1,1); struct.pack_into("<II",r,0x44,t["artist"],t["id"])
    struct.pack_into("<HHHHHHBBHH",r,0x4c,1,0,2026,16,SECS,0x29,0,t["rating"],1,3)
    s=[""]*21; s[10]="2026-01-0%d"%(t["id"]%9+1); s[14]=t["anlz"]; s[15]="2026-01-02"; s[7]="ON"; s[17]=t["title"]; s[19]=t["file"]; s[20]=t["path"]
    for k,v in enumerate(s): struct.pack_into("<H",r,0x5e+2*k,len(r)); r+=dstr(v)
    return bytes(r)
def named(sub,i,name): return struct.pack("<HHIBB",sub,(i*0x20)&0xffff,i,3,10)+dstr(name)
def cstr(s): b=("\ufffa"+s+"\ufffb").encode("utf-16-le"); return struct.pack("<BHB",0x90,len(b)+4,0)+b
COL=[(1,128,"GENRE"),(2,129,"ARTIST"),(3,130,"ALBUM"),(4,131,"TRACK"),(5,133,"BPM"),(6,134,"RATING"),(7,135,"YEAR"),(8,136,"REMIXER"),(9,137,"LABEL"),(10,138,"ORIGINAL ARTIST"),(11,139,"KEY"),(12,141,"CUE"),(13,142,"COLOR"),(14,146,"TIME"),(15,147,"BITRATE"),(16,148,"FILE NAME"),(17,132,"PLAYLIST"),(18,152,"HOT CUE BANK"),(19,149,"HISTORY"),(20,145,"SEARCH"),(21,150,"COMMENTS"),(22,140,"DATE ADDED"),(23,151,"DJ PLAY COUNT"),(24,144,"FOLDER"),(25,161,"DEFAULT"),(26,162,"ALPHABET"),(27,170,"MATCHING")]
rows={t:[] for t in range(20)}
rows[0]=[track_row(t) for t in tracks]
rows[1]=[struct.pack("<I",1)+dstr("House")]
rows[2]=[named(0x60,i+1,a) for i,a in enumerate(ARTISTS)]
rows[3]=[struct.pack("<HHIIIIBB",0x80,0x20,0,1,1,0,3,22)+dstr("Test Album")]
rows[5]=[struct.pack("<II",i+1,i+1)+dstr(k) for i,k in enumerate(KEYS)]
rows[6]=[struct.pack("<IBHB",0,i,i,0)+dstr(c) for i,c in enumerate(["Pink","Red","Orange","Yellow","Green","Aqua","Blue","Purple"],1)]
rows[7]=[struct.pack("<IIIII",0,0,0,1,0)+dstr("Warm Up"),struct.pack("<IIIII",0,0,1,2,0)+dstr("Peak Time")]
rows[8]=[struct.pack("<III",n+1,t["id"],1) for n,t in enumerate(tracks[:12])]+[struct.pack("<III",n+1,t["id"],2) for n,t in enumerate(tracks[6:])]
rows[13]=[struct.pack("<I",t["art"])+dstr(f"/PIONEER/Artwork/00001/a{t['art']}.jpg") for t in tracks]
rows[16]=[struct.pack("<HH",a,b)+cstr(c) for a,b,c in COL]
MENU=[(1,1,99,1,0),(5,6,5,1,0),(6,7,99,1,0),(7,8,99,1,0),(8,9,99,1,0),(9,10,99,1,0),(10,11,99,1,0),(13,15,99,1,0),(14,19,4,1,0),(15,20,6,1,0),(16,21,99,1,0),(18,23,99,1,0),(2,2,2,0,1),(3,3,3,0,2),(4,4,1,0,3),(11,12,99,0,4),(17,5,99,0,5),(19,22,99,0,6),(20,18,99,0,7),(22,27,99,0,8),(24,17,99,0,9)]
rows[17]=[struct.pack("<HHBBH",a,b,c,d,e) for a,b,c,d,e in MENU]
rows[18]=[struct.pack("<HHHH",a,b,c,0) for a,b,c in [(1,6,1),(21,7,1),(14,8,1),(8,9,1),(9,10,1),(10,11,1),(15,13,1),(13,15,1),(23,16,1),(22,17,1),(25,0,0x100),(26,1,0x200),(2,2,0x302),(3,3,0x400),(5,4,0x500),(6,5,0x600),(11,12,0x700)]]
rows[19]=[struct.pack("<HHIBBH",0x280,0x20,len(tracks),0,0,0)+dstr("2026-01-10")+b"\x19\x1e"+dstr("1000")+dstr("RX3TEST")]
pages=[]
def page(idx,typ,nx,flags,rs):
    b=bytearray(P); struct.pack_into("<IIII",b,4,idx,typ,nx,1); heap=0; ofs=[]
    for r in rs: ofs.append(heap); b[0x28+heap:0x28+heap+len(r)]=r; heap+=(len(r)+3)&~3
    n=len(rs); b[0x18]=n&255; b[0x19]=((n&7)<<5)|(n>>8&31); b[0x1a]=n>>3&255; b[0x1b]=flags
    g=(n+15)//16; struct.pack_into("<HH",b,0x1c,P-0x28-heap-0x24*g,heap); struct.pack_into("<HHHH",b,0x20,1 if n else 0x1fff,max(n-1,0) if n else 0x1fff,0,0)
    if typ!=0 and n: struct.pack_into("<HH",b,0x20,n,0)
    for k in range(g):
        base=P-k*0x24; m=min(16,n-16*k); struct.pack_into("<HH",b,base-4,(1<<m)-1,(1<<m)-1 if k==g-1 else 0)
        for j in range(m): struct.pack_into("<H",b,base-6-2*j,ofs[16*k+j])
    return bytes(b)
def ipage(idx,typ,nx,first):
    b=bytearray(P); struct.pack_into("<IIII",b,4,idx,typ,nx,1); b[0x1b]=0x64
    struct.pack_into("<HHHHIIQHH",b,0x20,0x1fff,0x1fff,0x3ec,0,idx,first,0x03ffffff,0,0x1fff)
    for o in range(0x3c,P-20,4): struct.pack_into("<I",b,o,0x1ffffff8)
    return bytes(b)
def split(rs):
    outp=[]; cur=[]; sz=0
    for r in rs:
        need=((len(r)+3)&~3)
        if cur and (0x28+sz+need+0x24*((len(cur)+16)//16)>P): outp.append(cur); cur=[]; sz=0
        cur.append(r); sz+=need
    if cur: outp.append(cur)
    return outp
nxt=1; plan=[]
for t in range(20):
    chunks=split(rows[t]); idx=nxt; nxt+=1; dp=list(range(nxt,nxt+len(chunks))); nxt+=len(chunks); plan.append((t,idx,dp,chunks))
ec=nxt; body=b""
hdr=bytearray(P); struct.pack_into("<IIIIIII",hdr,0,0,P,20,ec+20,5,40,0)
for t,idx,dp,chunks in plan:
    e=ec+t; body+=ipage(idx,t,dp[0] if dp else e,dp[0] if dp else 0x3ffffff)
    for k,(d,c) in enumerate(zip(dp,chunks)): body+=page(d,t,dp[k+1] if k+1<len(dp) else e,0x34 if t in(0,8) else 0x24,c)
    struct.pack_into("<IIII",hdr,28+16*t,t,e,idx,dp[-1] if dp else idx)
(out/"PIONEER/rekordbox/export.pdb").write_bytes(bytes(hdr)+body)
from app.stems import pdb
tb=pdb.read_tables((out/"PIONEER/rekordbox/export.pdb").read_bytes())
print([pdb.parse_track(r).title for r in pdb.iter_rows(tb,0)][:4], len(list(pdb.iter_rows(tb,8))), [pdb.parse_playlist_tree_row(r).name for r in pdb.iter_rows(tb,7)])
