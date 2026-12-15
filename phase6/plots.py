"""Render tag-level observed costs and Wilson intervals."""
from pathlib import Path
import csv,math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
D=Path('phase6')
plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'p6','font.size':10,'text.color':'#19344b','axes.spines.top':False,'axes.spines.right':False})
names=dict(h5='Hybrid 5',h10='Hybrid 10',h20='Hybrid 20',aggregate='Aggregate',adaptive='Adaptive k',hier20='Hierarchical 20',turn20='Turn 20',v4='Genesis v4',unary='Unary')
def wilson(p,n):
    z=1.96
    a=(p+z*z/(2*n))/(1+z*z/n)
    b=z*(p*(1-p)/n+z*z/(4*n*n))**.5/(1+z*z/n)
    return a-b,a+b
def plot():
    data=list(csv.DictReader((D/'summary.csv').open()))
    fig,axes=plt.subplots(1,2,figsize=(11.5,5.6),gridspec_kw={'width_ratios':[1,1]})
    fig.subplots_adjust(left=.16,top=.75,bottom=.16,right=.94,wspace=.22)
    fig.text(.035,.91,'Reader accuracy and context cost',fontsize=19,weight='bold')
    fig.text(.035,.84,'LongMemEval-S  /  48 previously QA-unused questions  /  same reasoning prompt and judge',fontsize=11)
    rows=sorted([r for r in data if r['scope']=='all' and r['tag']=='test'],key=lambda r:float(r['input']))
    a,b=axes
    for k,r in enumerate(rows):
        i=len(rows)-k
        color={'v4':'#b14324','unary':'#157d73','h10':'#1a3555'}.get(r['arm'],'#738899')
        p=float(r['accuracy'])
        lo,hi=wilson(p,int(r['n']))
        a.plot([lo,hi],[i,i],lw=2,color=color)
        a.scatter(p,i,color=color,s=50,zorder=3)
        a.text(1.015,i,r['correct']+'/48',va='center',fontsize=9,color=color)
        v=float(r['input'])
        b.barh(i,v,color=color,height=.5)
        b.text(v+600,i,f'{v:,.0f}',va='center',fontsize=9,color=color)
    a.set_xlim(max(0,min(float(r['accuracy']) for r in rows)-.24),1.15)
    a.set_xticks([x/10 for x in range(11) if x/10>=a.get_xlim()[0]])
    a.set_yticks(list(range(len(rows),0,-1)),[names[r['arm']] for r in rows])
    a.xaxis.set_major_formatter(PercentFormatter(1,0))
    b.set_yticks([])
    b.set_xlim(0,max(float(r['input']) for r in rows)*1.23)
    for ax,title in zip(axes,['Accuracy and correct answers','Mean input tokens per answer']):
        ax.grid(axis='x',alpha=.18)
        ax.set_axisbelow(True)
        ax.set_ylim(.4,len(rows)+.6)
        ax.set_title(title,loc='left',weight='bold',fontsize=11)
    fig.text(.035,.034,'Bars on the left show nominal 95% Wilson intervals. Shared histories limit independence. Costs exclude indexing and judging.',fontsize=9)
    fig.savefig(D/'tradeoff.svg',metadata={'Date':None})
    fig.savefig(D/'tradeoff.png',dpi=130)
if __name__=='__main__':plot()
