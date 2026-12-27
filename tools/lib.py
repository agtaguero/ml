"""架构图的画图工具。用法见 tools/glm-5.4.py（一张完整的图）。

生成：python3 tools/<模型>.py <输出目录>
检查：node tools/check.js <输出目录>   （报告文字重叠、超框、线穿字，并在输出目录里生成 2 倍截图）
依赖：Pillow、Noto Sans CJK 字体（apt 包 fonts-noto-cjk）、Playwright。
"""
import os,sys
from html import escape
from PIL import ImageFont
_f={b:ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc"%("Bold" if b else "Regular"),100,index=2) for b in(0,1)}
def tw(s,size,b=0): return _f[1 if b else 0].getlength(s)*size/100
C=dict(data=("#e3f0ff","#3b82f6"),norm=("#e4f7ea","#2f9e58"),attn=("#ffe8d1","#f07f13"),ffn=("#ffe1ec","#e0427c"),
       proj=("#eee9ff","#7c5cdb"),out=("#fff6cf","#c99a06"),note=("#f7f8fa","#9aa4b2"),key=("#fff0f0","#e03131"),off=("#f1f3f5","#ced4da"))
INK="#1b2550"; SUB="#48527a"
class D:
    def __init__(s,title,sub,W=1400):
        s.W=W; s.o=[]; s.t=[]; s.warn=[]; s.H=0; s.title=title
        s.text(28,46,title,30,1,anchor="start",c="#14206b"); s.text(28,76,sub,16,anchor="start",c=SUB)
    def text(s,x,y,t,size=14,b=0,anchor="middle",c=INK,maxw=None):
        w=tw(t,size,b)
        if maxw and w>maxw: s.warn.append(f"{s.title}: 「{t}」 {w:.0f}>{maxw:.0f}")
        lo=x-(w/2 if anchor=="middle" else w if anchor=="end" else 0)
        if lo<0 or lo+w>s.W: s.warn.append(f"{s.title}: 出界「{t}」")
        s.t.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}"{" font-weight=\"700\"" if b else ""} text-anchor="{anchor}" fill="{c}">{escape(t)}</text>')
    def rect(s,x,y,w,h,fill,stroke,r=8,sw=1.5,dash=0):
        s.o.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{" stroke-dasharray=\"6 4\"" if dash else ""}/>')
        s.H=max(s.H,y+h)
    def panel(s,x,y,w,h,title,c="#3b5bdb",bg="#fbfcff"):
        s.rect(x,y,w,h,bg,c,12,1.6); s.text(x+18,y+30,title,18,1,anchor="start",c=c,maxw=w-30)
    def box(s,x,y,w,h,t,sub=None,k="data",size=15,dash=0):
        """x 为中心"""
        f,st=C[k]; s.rect(x-w/2,y,w,h,f,st,dash=dash)
        subs=[] if sub is None else [sub] if isinstance(sub,str) else sub
        n=1+len(subs); lh=18; y0=y+h/2-(n-1)*lh/2+5.5
        s.text(x,y0,t,size,1,maxw=w-10)
        for i,u in enumerate(subs): s.text(x,y0+(i+1)*lh,u,13,c=SUB,maxw=w-8)
        return dict(x=x,y=y,w=w,h=h,l=x-w/2,r=x+w/2,b=y+h,cy=y+h/2)
    def op(s,x,y,t="+",r=13):
        s.o.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="1.8"/>'); s.text(x,y+6,t,18,1)
        return dict(x=x,y=y-r,w=2*r,h=2*r,l=x-r,r=x+r,b=y+r,cy=y)
    def arrow(s,*p,c=INK,dash=0,head=1,w=1.8):
        d="M"+" L".join(f"{a:g} {b:g}" for a,b in p); m={"#e8590c":"o","#1c6ff0":"b"}.get(c,"k")
        s.o.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"{" stroke-dasharray=\"6 4\"" if dash else ""}{f" marker-end=\"url(#{m})\"" if head else ""}/>')
    def dot(s,x,y,c=INK): s.o.append(f'<circle cx="{x:g}" cy="{y:g}" r="4" fill="{c}"/>')
    def down(s,a,b,**k): s.arrow((a["x"],a["b"]),(b["x"],b["y"]),**k)
    def right(s,a,b,**k): s.arrow((a["r"],a["cy"]),(b["l"],b["cy"]),**k)
    def res(s,a,plus,dx):
        """残差：从 a 左侧引出，绕到 ⊕"""
        c="#1c6ff0"; X=a["l"]-dx; s.dot(a["l"],a["cy"],c); s.arrow((a["l"],a["cy"]),(X,a["cy"]),(X,plus["cy"]),(plus["l"],plus["cy"]),c=c,w=2.2)
    def col(s,x,y,w,items,gap=17):
        """纵向堆叠；item=(文字,副标题,类型) 或 '+'"""
        r=[]
        for it in items:
            if it=="+": b=s.op(x,y+13)
            else:
                t,sub,k=it; n=0 if sub is None else 1 if isinstance(sub,str) else len(sub); b=s.box(x,y,w,32+18*n-(4 if n else 0),t,sub,k)
            if r: s.down(r[-1],b)
            r.append(b); y=b["b"]+gap
        return r
    def table(s,x,y,widths,rows,head=1,lh=27,size=13.5):
        W=sum(widths)
        for i,row in enumerate(rows):
            yy=y+i*lh
            s.o.append(f'<rect x="{x}" y="{yy:g}" width="{W}" height="{lh}" fill="{"#dfe7ff" if head and i==0 else "#ffffff" if i%2 else "#f4f6fd"}" stroke="#d5dcf0" stroke-width="1"/>')
            xx=x
            for j,(w,t) in enumerate(zip(widths,row)):
                s.text(xx+9,yy+lh/2+5,t,size,1 if (head and i==0) or j==0 else 0,anchor="start",maxw=w-12); xx+=w
        s.H=max(s.H,y+len(rows)*lh); return y+len(rows)*lh
    def lines(s,x,y,ls,maxw,size=14,lh=23,c=INK):
        for i,l in enumerate(ls):
            b=l.startswith("*"); s.text(x,y+i*lh,l.lstrip("*"),size,b,anchor="start",c=c,maxw=maxw)
        return y+len(ls)*lh
    def grid(s,x,y,n,fn,cell=22,on="#f7a35c",off="#edf0f5"):
        for i in range(n):
            for j in range(n): s.o.append(f'<rect x="{x+j*cell}" y="{y+i*cell}" width="{cell-2}" height="{cell-2}" rx="3" fill="{on if fn(i,j) else off}"/>')
    def save(s,path):
        H=s.H+24
        mk="".join(f'<marker id="{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for i,c in(("k",INK),("o","#e8590c"),("b","#1c6ff0")))
        open(path,"w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.W} {H:g}" width="{s.W}" height="{H:g}" font-family="\'PingFang SC\',\'Microsoft YaHei\',\'Noto Sans CJK SC\',\'Noto Sans SC\',\'WenQuanYi Zen Hei\',sans-serif">\n<title>{escape(s.title)}</title>\n<defs>{mk}</defs>\n<rect width="{s.W}" height="{H:g}" fill="#ffffff"/>\n'+"\n".join(s.o+s.t)+"\n</svg>\n")
        for w in s.warn: print("WARN",w)

# ---------- 常用配色与小部件
def save(d,n):
    """写到 <命令行第 1 个参数>/<模型目录>/架构图.svg"""
    R=sys.argv[1]; os.makedirs(f"{R}/{n}",exist_ok=True); d.save(f"{R}/{n}/架构图.svg")
OR="#e8590c"; BL="#1c6ff0"; PU="#7c3aed"; GR="#2b8a57"
def strip(d,x,y,w,cols,h=30):
    n=len(cols); s=w/n
    for i,c in enumerate(cols): d.o.append(f'<rect x="{x+i*s:.2f}" y="{y}" width="{s-1.4:.2f}" height="{h}" rx="1.5" fill="{c}"/>')
def leg(d,x,y,c,t): d.o.append(f'<rect x="{x}" y="{y-11}" width="13" height="13" rx="3" fill="{c}"/>'); d.text(x+18,y,t,12.5,anchor="start")
def frame(d,x,y,w,h,t): d.rect(x,y,w,h,"#f3f7ff","#3b82f6",10,1.5,1); d.text(x+14,y+24,t,15,1,anchor="start",c="#1d4ed8")
