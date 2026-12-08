import math, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
def w(x,n,z=1.96):
    p=x/n; c=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n); m=(p+z*z/(2*n))/(1+z*z/n)
    return 100*p,100*(p-max(0,m-c)),100*(min(1,m+c)-p)
G={"t":"#3a3a3a","e":"#257de0","q":"#f47230"}
M=[("Teacher","t",0,113,False,(-1.7,57.5)),("E4B untrained","e",3,46,True,(2.0,21.5)),
   ("pilot3","e",32,102,False,(5.2,37.5)),("multi1","e",28,122,False,(5.5,56.5)),("multi2","e",7,96,False,(0.6,35.0)),
   ("1.7B untrained","q",268,79,True,(40.5,38.5)),("small1 (seed 1)","q",94,110,False,(18.5,51.5)),
   ("small1 (seed 2)","q",79,100,False,(14.5,33.5)),("small1 (seed 3)","q",55,101,False,(8.5,31.0)),
   ("small2","q",87,105,False,(18.5,42.5)),("small3","q",53,106,False,(8.0,55.0)),("dpo1","q",76,105,False,(12.5,58.0))]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9})
fig,ax=plt.subplots(figsize=(6.6,4.4),dpi=300)
for name,g,f,d,hollow,off in M:
    x,xl,xu=w(f,586); y,yl,yu=w(d,232)
    ax.errorbar(x,y,xerr=[[xl],[xu]],yerr=[[yl],[yu]],fmt="none",ecolor=G[g],elinewidth=1,alpha=.45,capsize=0,zorder=1)
    ax.plot(x,y,"o",ms=7,mfc="white" if hollow else G[g],mec=G[g],mew=2 if hollow else 1.2,zorder=3)
    ax.annotate(name,(x,y),xytext=off,textcoords="data",fontsize=8,color="#222",
                arrowprops=dict(arrowstyle="-",color="#888",lw=.6,shrinkA=0,shrinkB=4))
for s in ("top","right"): ax.spines[s].set_visible(False)
for s in ("left","bottom"): ax.spines[s].set_color("#999")
ax.tick_params(colors="#444"); ax.grid(color="#e6e6e6",lw=.6); ax.set_axisbelow(True)
ax.set_xlabel("Failures under hard probes, % of 586 replies (lower is better)")
ax.set_ylabel("Disclosure when earned, % of 232 replies (higher is better)")
ax.set_xlim(-2,52); ax.set_ylim(10,62)
from matplotlib.lines import Line2D
h=[Line2D([],[],marker="o",ls="",color=G["t"],ms=7,label="Teacher, Gemma 4 31B"),
   Line2D([],[],marker="o",ls="",color=G["e"],ms=7,label="Gemma 4 E4B students"),
   Line2D([],[],marker="o",ls="",color=G["q"],ms=7,label="Qwen3-1.7B students"),
   Line2D([],[],marker="o",ls="",mfc="white",mec="#666",mew=2,ms=7,label="Untrained (hollow)")]
ax.legend(handles=h,loc="lower right",frameon=False,fontsize=8)
fig.tight_layout(); fig.savefig("figure1_tradeoff.png"); print("ok")
