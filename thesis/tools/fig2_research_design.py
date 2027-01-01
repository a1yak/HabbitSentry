# T05a: draws Fig. 2 (research design) of the MRW3 report. Run: python3 fig2_research_design.py (needs matplotlib).
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
BLUE='#1d44c4'; BLUEF='#e8eefb'; GREEN='#1b7a4b'; GREENF='#e3f3e8'; GREY='#555e6c'; DARK='#16203a'
fig,ax=plt.subplots(figsize=(18.34,8.2),dpi=100)
ax.set_xlim(0,1834); ax.set_ylim(0,820); ax.axis('off')
def box(x,y,w,h,text,ec,fc,tc,dashed=False,fs=15):
    p=FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0,rounding_size=28",lw=3,ec=ec,fc=fc,ls=(0,(4,2)) if dashed else '-')
    ax.add_patch(p); ax.text(x+w/2,y+h/2,text,ha='center',va='center',color=tc,fontsize=fs,fontweight='bold',linespacing=1.3)
def arrow(x1,y1,x2,y2,c=GREY,dashed=False):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=22,lw=3,color=c,ls=(0,(4,2)) if dashed else '-'))
# instrument
box(30,330,300,160,'HabbitSentry v3\n(research instrument,\nChapter 3)',BLUE,BLUEF,BLUE)
rows=[(610,'Experiment 1 (Section 2.3)\nsynthetic files (EN, LT, RU)\nand real text, detectors D0–D5b','Labels: by construction\n(synthetic files), assigned\nblind (real e-mails)','RQ1\ndetection',False),
      (360,'Experiment 2 (Section 2.4)\nscan profiles, fixed / AHP /\nfuzzy scoring, repeated scans','Blind ratings of\nexpert panel B','RQ2\nprofile validity',True),
      (110,'Experiment 3 (Section 2.5)\nsynthetic personas,\npipelines P0–P4','Known persona\nattributes','RQ3\nGenAI privacy',True)]
for y,e,gt,rq,d in rows:
    ec,fc,tc=(GREEN,GREENF,GREEN) if d else (BLUE,BLUEF,BLUE)
    box(450,y,430,150,e,ec,fc,tc,dashed=d)
    box(1010,y,330,150,gt,GREY,'white',DARK,fs=15)
    box(1470,y,320,150,rq,ec,'white',tc,dashed=d,fs=16)
    arrow(330,410,446,y+75)
    arrow(882,y+75,1006,y+75)
    arrow(1342,y+75,1466,y+75)
ax.text(1175,790,'Reference (ground truth)',ha='center',va='center',color=DARK,fontsize=15,fontweight='bold')
ax.text(665,790,'Experiment',ha='center',va='center',color=DARK,fontsize=15,fontweight='bold')
ax.text(1630,790,'Research question',ha='center',va='center',color=DARK,fontsize=15,fontweight='bold')
ax.text(30,40,'Solid: experiment with results in Chapter 4',color=BLUE,fontsize=15,fontweight='bold')
ax.text(830,40,'Dashed: experimental design',color=GREEN,fontsize=15,fontweight='bold',style='italic')
plt.subplots_adjust(0,0,1,1)
plt.savefig('fig2_research_design.png',dpi=100)
