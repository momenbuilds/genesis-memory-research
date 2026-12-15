"""Generate editable figures from distributed statistics. No network or model."""
import csv,json,shutil
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from matplotlib.patches import FancyBboxPatch

ink='#132943'
gray='#556777'
teal='#00766E'
rust='#AE4925'
pale='#EBF5F4'
root=Path('results')
out=Path('manuscript/figures')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':ink,'axes.labelcolor':gray,
                     'xtick.color':gray,'ytick.color':ink,'svg.fonttype':'none','svg.hashsalt':'genesis',
                     'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
                     'axes.edgecolor':'#C8D5DB','axes.axisbelow':True,'pdf.fonttype':42})


def save(fig,name):
    fig.savefig(out/(name+'.svg'),bbox_inches='tight',metadata={'Date':None})
    fig.savefig(out/(name+'.pdf'),bbox_inches='tight',metadata={'CreationDate':None})
    fig.savefig(root/'figures'/(name+'.png'),dpi=145,bbox_inches='tight')
    plt.close(fig)


def header(fig,title,sub):
    fig.text(.015,.955,title,fontsize=16,weight='bold')
    fig.text(.015,.875,sub,fontsize=10,color=gray)


def primary():
    data=json.loads((root/'statistics/confirm.json').read_text())
    names=['drift','movies','stable','xor']
    titles=['Rule changes','MovieLens','Stable rule','Missing rule']
    fig,(a,b)=plt.subplots(1,2,figsize=(10,3.9),gridspec_kw={'width_ratios':[1,1.1]})
    fig.subplots_adjust(left=.16,right=.98,top=.72,bottom=.24,wspace=.35)
    header(fig,'A shorter replay preserves the decision, including its mistakes',
           'Exact agreement with full replay in all four settings. The alternative reader varies by task.')
    for i,(key,control) in enumerate(zip(names,['W32','recent','D','B'])):
        d=data[key]
        lo,hi=d['ci']['saving']
        v=d['saving']
        a.plot([0,v],[i,i],lw=5,color='#D7EAE7',solid_capstyle='round')
        a.errorbar(v,i,xerr=[[v-lo],[hi-v]],fmt='o',color=teal,ms=5,capsize=4)
        a.text(v-.055,i-.15,f'{v:.1%}',ha='right',color=teal,fontweight='bold')
        x,y=d['accuracy']['C'],d['accuracy'][control]
        b.plot([x,y],[i,i],lw=2,color=gray)
        b.plot(x,i,'o',color=teal,ms=7)
        b.plot(y,i,'s',mfc='white',mec=rust,ms=6,mew=1.5)
        b.text(.445,i-.21,['32-row filter','8-row majority','Best cumulative rule','Pattern counts'][i],
               fontsize=8.5,color=rust)
    for ax,label in [(a,'Cold records avoided'),(b,'Task accuracy')]:
        ax.set_title(label,loc='left',fontsize=11,weight='bold',pad=9)
        ax.set_ylim(3.5,-.5)
        ax.xaxis.set_major_formatter(PercentFormatter(1,0))
        ax.tick_params(length=0,pad=6)
        ax.grid(axis='x',color='#E0E6EB')
    a.set_yticks(range(4),titles)
    b.set_yticks([])
    a.set_xlim(0,1)
    b.set_xlim(.43,1.01)
    fig.text(.015,.065,'Left   95% cluster bootstrap intervals. A warm filter reads no history at prediction time.',color=gray,fontsize=9)
    fig.text(.015,.005,'Right   Teal circles show certified decisions. Open squares show selected controls. Close results overlap.',color=gray,fontsize=9)
    save(fig,'replay')


def mechanism():
    fig,ax=plt.subplots(figsize=(10,3.4))
    ax.set_xlim(0,10)
    ax.set_ylim(0,3.4)
    ax.axis('off')
    fig.subplots_adjust(left=0,right=1,bottom=0,top=1)
    header(fig,'When can the reader skip an older record?',
           'Start from the current vote. Work backwards through the known transition before fetching the next observation.')
    for x,y,w,title,caption,fc in [
        (.2,1.43,2.05,'Query votes','Set up +1 / −1 scores',pale),
        (2.85,1.43,2.55,'Project scores','Mix under the reset rule',pale),
        (6,1.43,1.6,'Sign test','All agree?',pale),
        (8.27,1.43,1.5,'Stop','Return bit',pale),
        (3.02,.13,4.55,'Read one row','Multiply by likelihoods. At start, sum the scores.','#FAEEE9')]:
        ax.add_patch(FancyBboxPatch((x,y),w,.85,boxstyle='round,pad=.03,rounding_size=.08',fc=fc,ec='none'))
        ax.text(x+w/2,y+.54,title,weight='bold',ha='center',fontsize=11)
        ax.text(x+w/2,y+.22,caption,ha='center',color=gray,fontsize=9)
    def arrow(start,end):
        ax.annotate('',xy=end,xytext=start,arrowprops=dict(arrowstyle='->',color=ink,lw=1.4))
    for a,b in [(2.29,2.82),(5.44,5.97),(7.65,8.24)]:
        arrow((a,1.85),(b,1.85))
    arrow((6.8,1.4),(6.8,1.01))
    arrow((4.1,1.01),(4.1,1.4))
    ax.text(7.95,1.97,'Yes',ha='center',color=teal,fontsize=9)
    ax.text(6.94,1.16,'No',color=rust,fontsize=9)
    ax.text(4.23,1.16,'More rows',fontsize=9)
    save(fig,'mechanism')


def transfer():
    rows=list(csv.DictReader((root/'processed/transfer.csv').open()))
    fig,(a,b)=plt.subplots(1,2,figsize=(10,3.6))
    fig.subplots_adjust(left=.10,right=.98,top=.70,bottom=.23,wspace=.28)
    header(fig,'A larger rule library helps only when it contains the solution',
           'Unseen 10-bit inputs. Each estimate pools 96 streams. Procedure outputs are supplied to the learner.')
    for ax in (a,b):
        ax.set_ylim(.35,1.03)
        ax.yaxis.set_major_formatter(PercentFormatter(1,0))
        ax.grid(axis='y',color='#E0E6EB')
        ax.tick_params(length=0,pad=5)
    for method,col,marker in [('C20',gray,'o'),('C110',teal,'s'),('D110',rust,'^')]:
        data={int(r['family']):r for r in rows if r['method']==method}
        a.plot([1,2,3],[float(data[i]['accuracy']) for i in [1,2,3]],marker=marker,c=col,label=method,lw=1.5)
        b.plot(range(4),[float(data[2][f'b{i}_early']) for i in range(1,5)],marker=marker,c=col,lw=1.5)
    a.set_xticks([1,2,3],['One bit','Two bits','Three bits'])
    b.set_xticks(range(4),['First A','New B','Return A','New C'])
    a.set_title('All steps by target rule',loc='left',fontsize=11,weight='bold')
    b.set_title('Two-bit rules, first 8 steps per block',loc='left',fontsize=11,weight='bold')
    fig.legend(a.get_lines(),['20-rule filter','110-rule filter','Cumulative best of 110'],loc='lower center',ncol=3,frameon=False)
    save(fig,'transfer')


if __name__=='__main__':
    primary()
    mechanism()
    transfer()
    shutil.copyfile('benchmarks/distractors/results/doses.svg',out/'doses.svg')
