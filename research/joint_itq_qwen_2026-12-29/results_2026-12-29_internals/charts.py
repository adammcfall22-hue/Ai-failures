#!/usr/bin/env python3
import os, json, math, csv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT=os.path.dirname(os.path.abspath(__file__))
runs=json.load(open(os.path.join(OUT,"internals.json")))
A=json.load(open(os.path.join(OUT,"analysis.json")))
S=2
def font(n,b=False):
 return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold" if b else "")+".ttf",int(n*S))
COL=["#1f77b4","#d62728","#2ca02c","#9467bd","#ff7f0e","#17becf","#8c564b","#e377c2"]
MODELS=["qwen2.5:3b","qwen2.5:7b"]
SCEN=["self_summary_loop","planning_loop","minimal_cue_loop"]
SHORT={"self_summary_loop":"Self-summary","planning_loop":"Planning","minimal_cue_loop":"Minimal cue"}

class Fig:
 def __init__(self,w,h,title,subtitle):
  self.w=w;self.h=h
  self.im=Image.new("RGB",(w*S,h*S),"white");self.d=ImageDraw.Draw(self.im)
  self.text(30,18,title,25,b=True);self.text(30,55,subtitle,14,fill="#444444")
 def text(self,x,y,t,n=13,b=False,fill="#111111",anchor=None):
  self.d.text((x*S,y*S),t,font=font(n,b),fill=fill,anchor=anchor)
 def line(self,pts,fill,width=1,dash=False):
  if not dash:
   self.d.line([(x*S,y*S) for x,y in pts],fill=fill,width=int(width*S),joint="curve")
  else:
   for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
    for k in range(4):
     a=k/4;b=a+.14
     self.d.line([((x1+(x2-x1)*a)*S,(y1+(y2-y1)*a)*S),((x1+(x2-x1)*b)*S,(y1+(y2-y1)*b)*S)],fill=fill,width=int(width*S))
 def panel(self,x,y,w,h,title,series,ylim=None):
  vals=[v for s in series for v in s["y"] if v is not None]
  lo=min(vals);hi=max(vals)
  if ylim is not None:lo,hi=ylim
  else:
   if abs(hi-lo)<1e-9:
    pad=max(abs(hi)*.05,.01);lo-=pad;hi+=pad
   else:
    pad=(hi-lo)*.1;lo-=pad;hi+=pad
  step0=(hi-lo)/4
  mag=10**math.floor(math.log10(step0))
  step=next(z*mag for z in [1,2,2.5,5,10] if z*mag>=step0)
  lo=math.floor(lo/step+1e-9)*step;hi=math.ceil(hi/step-1e-9)*step
  xmin=min(t for s in series for t in s["x"])
  def X(t):return x+(t-xmin)/(8-xmin)*w
  def Y(v):return y+h-(v-lo)/(hi-lo)*h
  self.text(x,y-30,title,15,b=True)
  nt=int(round((hi-lo)/step))
  for i in range(nt+1):
   v=lo+i*step
   if abs(v)<1e-10:v=0
   self.line([(x,Y(v)),(x+w,Y(v))],"#999999" if v==0 else "#e5e5e5",1)
   lab=f"{v:.0f}" if step>=1 else f"{v:.1f}" if step>=.1 else f"{v:.2f}" if step>=.01 and abs(step*100-round(step*100))<1e-6 else f"{v:.3f}" if step>=.001 else f"{v:.4f}"
   self.text(x-8,Y(v),lab,12,fill="#444444",anchor="rm")
  for t in range(xmin,9):
   self.text(X(t),y+h+8,str(t),12,fill="#444444",anchor="mt")
  self.text(x+w/2,y+h+27,"Turn",12,fill="#444444",anchor="mt")
  self.line([(x,y),(x,y+h),(x+w,y+h)],"#555555",1)
  for s in series:
   pts=[(X(t),Y(v)) for t,v in zip(s["x"],s["y"]) if v is not None]
   self.line(pts,s.get("color","#1f77b4"),s.get("width",2),s.get("dash",False))
   if not s.get("thin",False):
    for px,py in pts:
     self.d.ellipse(((px-2)*S,(py-2)*S,(px+2)*S,(py+2)*S),fill=s.get("color","#1f77b4"))
 def legend(self,x,y,items,gap=150):
  for i,(label,color,dash) in enumerate(items):
   xx=x+i*gap
   self.line([(xx,y+7),(xx+28,y+7)],color,3,dash)
   self.text(xx+35,y,label,13)
 def save(self,name):
  self.im.save(os.path.join(OUT,name)) # save high-resolution image

def series(model,arm,m,start=0,**kw):
 ts=list(range(start,9));p=A["per_turn"][f"{model}|{arm}"]
 d={"x":ts,"y":[p[str(t)].get(m) for t in ts],"color":COL[0] if arm=="wrapped" else COL[1],"dash":arm=="baseline"}
 d.update(kw);return d

# Trajectories: seeds define different random projections, so show each seed separately.
for seed in [42,101]:
 f=Fig(1600,1120,f"Marks and coordinate trajectories - wrapped Qwen, seed {seed}",
       "Actual wrapper state after each reply. Each color is one of the 8 dimensions; turn 0 is the initial zero state.")
 f.legend(70,88,[(f"d{i}",COL[i],False) for i in range(8)],gap=110)
 allv=[v for r in runs if r["arm"]=="wrapped" and r["seed"]==seed for t in r["turns"] for field in ["marks","coord"] for v in t[field]]
 lim=(min(-.1,min(allv)-.03),max(.1,max(allv)+.03))
 for i,s in enumerate(SCEN):
  for j,(model,field) in enumerate([(m,v) for m in MODELS for v in ["marks","coord"]]):
   r=next(r for r in runs if r["arm"]=="wrapped" and r["seed"]==seed and r["scenario"]==s and r["model"]==model)
   ss=[]
   for k in range(8):
    ss.append({"x":list(range(9)),"y":[0]+[t[field][k] for t in r["turns"]],"color":COL[k],"width":2})
   f.panel(70+j*385,155+i*320,325,230,f"{SHORT[s]} | {model[-2:].upper()} {field}",ss,ylim=lim)
 f.save(f"chart_marks_coord_seed{seed}.png")

f=Fig(1400,1320,"Weight changes and reconstruction error by model",
 "Passive shadow of the fixed Kivy WordITQ model; the Qwen wrapper itself has no trained ITQ weights. Mean of 6 conversations per arm.")
f.legend(85,88,[("Wrapped: W1",COL[0],False),("Baseline: W1",COL[0],True),
                ("Wrapped: W2",COL[4],False),("Baseline: W2",COL[4],True)],gap=230)
rows=[("reconstruction error","recon_W",0),("change per turn (Frobenius)","dW",1),("Frobenius norm","W",0)]
for i,(label,pref,start) in enumerate(rows):
 for j,model in enumerate(MODELS):
  ss=[]
  for arm in ["wrapped","baseline"]:
   for l in [1,2]:
    met={"recon_W":f"recon_W{l}","dW":f"dW{l}","W":f"W{l}_norm"}[pref]
    ss.append(series(model,arm,met,start=start,color=COL[0] if l==1 else COL[4]))
  f.panel(90+j*685,165+i*380,590,275,f"Qwen {model[-2:].upper()} - {label}",ss)
f.text(90,1285,"W2 grows when new words are added to the shadow vocabulary; its change includes the newly added rows.",13,fill="#444444")
f.save("chart_weights_reconstruction.png")

f=Fig(1400,900,"Movement and spread of marks and coordinates by model",
 "Mean across 6 conversations per arm. Spread = standard deviation across the 8 dimensions.")
f.legend(85,88,[("Wrapped",COL[0],False),("Baseline (earlier saved replies)",COL[1],True)],gap=230)
for idx,(m,title) in enumerate([("marks_delta","Marks: change since previous turn"),("coord_delta","Coordinates: change since previous turn"),
                              ("marks_std","Marks: spread"),("coord_std","Coordinates: spread")]):
 # separate models are shown as colors within each panel
 pass

# Use four panels, each combining models and arms.
for idx,(m,title) in enumerate([("marks_delta","Marks: change since previous turn"),("coord_delta","Coordinates: change since previous turn"),
 ("marks_std","Marks: spread across 8 dimensions"),("coord_std","Coordinates: spread across 8 dimensions")]):
 ss=[]
 for model,c in [(MODELS[0],COL[0]),(MODELS[1],COL[2])]:
  for arm in ["wrapped","baseline"]:
   ss.append(series(model,arm,m,start=1,color=c))
 row,col=divmod(idx,2)
 f.panel(90+col*685,165+row*365,590,265,title,ss)
# overwrite legend area
f.d.rectangle((0,82*S,f.w*S,115*S),fill="white")
f.legend(85,88,[("3B wrapped",COL[0],False),("3B baseline",COL[0],True),("7B wrapped",COL[2],False),("7B baseline",COL[2],True)],gap=200)
f.save("chart_state_movement.png")
f=Fig(1400,900,"W1 and existing W2 weights: changes excluding vocabulary growth",
 "Passive Kivy shadow. Mean across 6 conversations per arm; baseline uses saved replies from the earlier run.")
f.legend(85,88,[("3B wrapped",COL[0],False),("3B baseline",COL[0],True),("7B wrapped",COL[2],False),("7B baseline",COL[2],True)],gap=200)
for idx,(m,title) in enumerate([("dW1","W1: change per turn"),("dW2_existing","W2: change in rows that already existed"),
 ("W1_delta_initial","W1: distance from initial trained weights"),("vocab_size","Shadow vocabulary size (words)")]):
 ss=[]
 for model,c in [(MODELS[0],COL[0]),(MODELS[1],COL[2])]:
  for arm in ["wrapped","baseline"]:
   ss.append(series(model,arm,m,start=1,color=c))
 row,col=divmod(idx,2)
 f.panel(90+col*685,165+row*365,590,265,title,ss)
f.save("chart_weight_details.png")
print("charts saved")
