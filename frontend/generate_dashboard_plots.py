import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap
import seaborn as sns
import numpy as np
import os

# ─── مسارات المشروع ────────────────────────────────────
OUTPUT_DIR = r'D:\project\frontend\assets'
DATA_PATH  = r'D:\project\data\processed\cleaned_telco_churn.csv'
os.makedirs(OUTPUT_DIR, exist_ok=True)

df = pd.read_csv(DATA_PATH)

# ─── لوحة الألوان ──────────────────────────────────────
BG_DEEP  = "#060b14";  BG_CARD  = "#0c1523";  BG_SUBTLE = "#101e33"
GRID     = "#162035";  BORDER   = "#1d2e47"
GREEN    = "#2dd4bf";  RED      = "#f97316";  ACCENT = "#818cf8"
TEXT_HI  = "#f1f5f9";  TEXT_LO  = "#475569";  TEXT_MID = "#94a3b8"

# ─── دوال مساعدة ───────────────────────────────────────
def base(fig, ax):
    fig.patch.set_facecolor(BG_DEEP); ax.set_facecolor(BG_CARD)
    for s in ['top','right']: ax.spines[s].set_visible(False)
    for s in ['bottom','left']: ax.spines[s].set_color(BORDER); ax.spines[s].set_linewidth(0.8)
    ax.tick_params(colors=TEXT_LO, labelsize=9.5)
    ax.xaxis.label.set_color(TEXT_MID); ax.yaxis.label.set_color(TEXT_MID)
    ax.set_axisbelow(True)
    ax.grid(axis='y', color=GRID, linewidth=0.6, linestyle='--', alpha=0.9)
    ax.grid(axis='x', visible=False)

def title(ax, t, sub=None):
    ax.set_title(t, color=TEXT_HI, fontsize=13, fontweight='bold', pad=16, loc='left')
    if sub: ax.annotate(sub, xy=(0,1.03), xycoords='axes fraction', color=TEXT_LO, fontsize=8.5, va='bottom')

def wm(ax):
    ax.annotate('CHURN ANALYTICS', xy=(.98,.03), xycoords='axes fraction',
                ha='right', va='bottom', color=BORDER, fontsize=7.5, fontweight='bold', alpha=0.7, style='italic')

def legend(ax, colors, labels):
    ax.legend(handles=[mpatches.Patch(color=c,label=l) for c,l in zip(colors,labels)],
            frameon=True, framealpha=0.12, edgecolor=BORDER,
            facecolor=BG_CARD, labelcolor=TEXT_HI, fontsize=9.5)

def save(name):
    plt.savefig(os.path.join(OUTPUT_DIR, name), transparent=True, bbox_inches='tight', dpi=150)
    plt.close(); print(f"✅ {name}")

# ══════════════════════════════════════════════════════════
# 1. Donut — Overall Churn Distribution
# ══════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(6,6)); fig.patch.set_facecolor(BG_DEEP)
counts = df['Churn Value'].value_counts().sort_index()
sizes  = counts.values; pcts = sizes/sizes.sum()*100
ax.pie(sizes, colors=[GREEN,RED], startangle=90, counterclock=False,
    wedgeprops={'width':0.52,'linewidth':3,'edgecolor':BG_DEEP}, explode=[0,0.07])
ax.add_patch(plt.Circle((0,0),0.47,fc=BG_DEEP))
ax.text(0, 0.13, f"{pcts[1]:.1f}%", ha='center', color=RED,     fontsize=28, fontweight='bold')
ax.text(0,-0.14, "Churn Rate",       ha='center', color=TEXT_MID, fontsize=11)
ax.legend(handles=[mpatches.Patch(color=GREEN,label=f"Retained  {pcts[0]:.1f}%"),
                mpatches.Patch(color=RED,  label=f"Churned   {pcts[1]:.1f}%")],
        loc='lower center', bbox_to_anchor=(.5,-.07), ncol=2,
        frameon=False, labelcolor=TEXT_HI, fontsize=10)
ax.set_title("Overall Churn Distribution", color=TEXT_HI, fontsize=14, fontweight='bold', pad=20)
save('churn_pie.png')

# ══════════════════════════════════════════════════════════
# 2. KDE — Tenure by Churn Status
# ══════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(9,5)); base(fig,ax)
for v,c in [(0,GREEN),(1,RED)]:
    s = df[df['Churn Value']==v]['Tenure Months']
    sns.kdeplot(data=s, ax=ax, color=c, linewidth=2.5, fill=True, alpha=0.13, bw_adjust=1.2)
    sns.kdeplot(data=s, ax=ax, color=c, linewidth=2, alpha=0.9)
    med = s.median()
    ax.axvline(med, color=c, linewidth=1.2, linestyle='--', alpha=0.65)
    ax.text(med+.03, ax.get_ylim()[1]*.82, f'med={med:.2f}', color=c, fontsize=8, va='top')
title(ax,"Tenure Distribution by Churn Status","Subscription length patterns — dashed = median")
ax.set_xlabel("Tenure Months (Scaled)", labelpad=10); ax.set_ylabel("Density", labelpad=10)
legend(ax,[GREEN,RED],['Retained','Churned']); wm(ax)
plt.tight_layout(); save('tenure_kde.png')

# ══════════════════════════════════════════════════════════
# 3. Histogram — Monthly Charges
# ══════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(9,5)); base(fig,ax)
for v,c,l in [(0,GREEN,'Retained'),(1,RED,'Churned')]:
    s = df[df['Churn Value']==v]['Monthly Charges']
    ax.hist(s, bins=35, color=c, alpha=0.72, label=l, edgecolor=BG_DEEP, linewidth=0.4, rwidth=0.88)
    mean_v = s.mean()
    ax.axvline(mean_v, color=c, linewidth=1.5, linestyle=':', alpha=0.9)
    ax.text(mean_v+.02, ax.get_ylim()[1]*.92, f'μ={mean_v:.2f}', color=c, fontsize=8.5, va='top')
title(ax,"Monthly Charges Distribution by Churn","Dotted lines = group means")
ax.set_xlabel("Monthly Charges (Scaled)", labelpad=10); ax.set_ylabel("Count", labelpad=10)
legend(ax,[GREEN,RED],['Retained','Churned']); wm(ax)
plt.tight_layout(); save('monthly_charges_hist.png')

# ══════════════════════════════════════════════════════════
# 4. Correlation Heatmap
# ══════════════════════════════════════════════════════════
churn_corr = df.corr()[['Churn Value']].sort_values('Churn Value', ascending=False)
n = len(churn_corr)
fig, ax = plt.subplots(figsize=(5, n*0.44+1.5)); base(fig,ax); ax.grid(visible=False)
cmap = LinearSegmentedColormap.from_list('cc',[GREEN,BG_SUBTLE,RED],N=256)
im = ax.imshow(churn_corr.values, cmap=cmap, aspect='auto', vmin=-1, vmax=1)
for i,(idx,row) in enumerate(churn_corr.iterrows()):
    v = row['Churn Value']
    ax.text(0,i,f"{v:+.2f}", ha='center', va='center', fontsize=10, fontweight='bold',
            color=TEXT_HI if abs(v)>0.2 else TEXT_LO)
ax.set_yticks(range(n)); ax.set_yticklabels(churn_corr.index, fontsize=8.8, color=TEXT_HI)
ax.set_xticks([])
zero_pos = list(churn_corr.index).index((churn_corr['Churn Value'].abs()).idxmin())
ax.axhline(zero_pos+.5, color=BORDER, linewidth=1.1, linestyle='--', alpha=0.7)
title(ax,"Feature Correlation with Churn")
cbar = fig.colorbar(im, ax=ax, orientation='horizontal', pad=0.04, shrink=0.7, aspect=28)
cbar.set_label('Correlation', color=TEXT_MID, fontsize=8); cbar.ax.tick_params(colors=TEXT_LO, labelsize=7.5)
wm(ax); plt.tight_layout(); save('correlation_heatmap.png')

# ══════════════════════════════════════════════════════════
# 5. Grouped Bar — Contract Type vs Churn
# ══════════════════════════════════════════════════════════
def contract_type(row):
    if row['Contract_Two year']==1: return 'Two Year'
    if row['Contract_One year']==1: return 'One Year'
    return 'Month-to-Month'
df['Contract'] = df.apply(contract_type, axis=1)
ct = df.groupby('Contract')['Churn Value'].agg(['sum','count']).reset_index()
ct['Churn Rate']  = ct['sum']/ct['count']*100
ct['Retain Rate'] = 100-ct['Churn Rate']
ct = ct.set_index('Contract').reindex(['Month-to-Month','One Year','Two Year']).reset_index()
fig, ax = plt.subplots(figsize=(9,5)); base(fig,ax)
x = np.arange(len(ct)); w = 0.38
ax.bar(x-w/2, ct['Retain Rate'], w, color=GREEN, alpha=0.85, edgecolor=BG_DEEP, linewidth=0.5, label='Retained %')
bars_c = ax.bar(x+w/2, ct['Churn Rate'], w, color=RED, alpha=0.85, edgecolor=BG_DEEP, linewidth=0.5, label='Churned %')
for bar in bars_c:
    h = bar.get_height()
    ax.text(bar.get_x()+bar.get_width()/2, h+0.8, f'{h:.1f}%', ha='center', color=RED, fontsize=10, fontweight='bold')
ax.set_xticks(x); ax.set_xticklabels(ct['Contract'], color=TEXT_HI, fontsize=10.5)
ax.set_ylabel("Percentage (%)", labelpad=10); ax.set_ylim(0,115)
title(ax,"Churn Rate by Contract Type","Month-to-Month customers are highest risk")
legend(ax,[GREEN,RED],['Retained %','Churned %']); wm(ax)
plt.tight_layout(); save('contract_churn.png')

# ══════════════════════════════════════════════════════════
# 6. Horizontal Bar — Internet Service vs Churn
# ══════════════════════════════════════════════════════════
def internet(row):
    if row['Internet Service_No']==1: return 'No Internet'
    if row['Internet Service_Fiber optic']==1: return 'Fiber Optic'
    return 'DSL'
df['Internet'] = df.apply(internet, axis=1)
it = df.groupby('Internet')['Churn Value'].agg(['sum','count']).reset_index()
it['Churn Rate'] = it['sum']/it['count']*100
it = it.sort_values('Churn Rate')
fig, ax = plt.subplots(figsize=(8,4.5)); base(fig,ax)
ax.grid(axis='y',visible=False); ax.grid(axis='x',color=GRID,linewidth=0.6,linestyle='--',alpha=0.8)
bars = ax.barh(it['Internet'], it['Churn Rate'],
            color=[RED if r>30 else ACCENT if r>10 else GREEN for r in it['Churn Rate']],
            alpha=0.85, edgecolor=BG_DEEP, linewidth=0.5, height=0.55)
for bar,val in zip(bars,it['Churn Rate']):
    ax.text(val+0.5, bar.get_y()+bar.get_height()/2, f'{val:.1f}%',
            va='center', color=TEXT_HI, fontsize=11, fontweight='bold')
ax.set_xlabel("Churn Rate (%)", labelpad=10); ax.tick_params(axis='y', labelsize=11, colors=TEXT_HI)
title(ax,"Churn Rate by Internet Service Type","Fiber optic users show significantly higher churn")
wm(ax); plt.tight_layout(); save('internet_churn.png')

# ══════════════════════════════════════════════════════════
# 7. Horizontal Bar — Payment Method vs Churn
# ══════════════════════════════════════════════════════════
def payment(row):
    if row['Payment Method_Credit card (automatic)']==1: return 'Credit Card (Auto)'
    if row['Payment Method_Electronic check']==1: return 'Electronic Check'
    if row['Payment Method_Mailed check']==1: return 'Mailed Check'
    return 'Bank Transfer (Auto)'
df['Payment'] = df.apply(payment, axis=1)
pm = df.groupby('Payment')['Churn Value'].agg(['sum','count']).reset_index()
pm['Churn Rate'] = pm['sum']/pm['count']*100
pm = pm.sort_values('Churn Rate')
fig, ax = plt.subplots(figsize=(9,4.5)); base(fig,ax)
ax.grid(axis='y',visible=False); ax.grid(axis='x',color=GRID,linewidth=0.6,linestyle='--',alpha=0.8)
bars = ax.barh(pm['Payment'], pm['Churn Rate'],
            color=[RED if r>30 else ACCENT if r>15 else GREEN for r in pm['Churn Rate']],
            alpha=0.85, edgecolor=BG_DEEP, linewidth=0.5, height=0.5)
for bar,val in zip(bars,pm['Churn Rate']):
    ax.text(val+0.5, bar.get_y()+bar.get_height()/2, f'{val:.1f}%',
            va='center', color=TEXT_HI, fontsize=11, fontweight='bold')
ax.set_xlabel("Churn Rate (%)", labelpad=10); ax.tick_params(axis='y', labelsize=10.5, colors=TEXT_HI)
title(ax,"Churn Rate by Payment Method","Electronic check users have the highest churn")
wm(ax); plt.tight_layout(); save('payment_churn.png')

# ══════════════════════════════════════════════════════════
# 8. Double Donut — Senior Citizen vs Churn
# ══════════════════════════════════════════════════════════
fig, axes = plt.subplots(1,2, figsize=(10,5)); fig.patch.set_facecolor(BG_DEEP)
for ax,val,label in zip(axes,[0,1],['Non-Senior','Senior Citizen']):
    sub  = df[df['Senior Citizen']==val]['Churn Value'].value_counts().sort_index()
    s    = sub.values; p = s/s.sum()*100
    ax.pie(s, colors=[GREEN,RED], startangle=90, counterclock=False,
        wedgeprops={'width':0.5,'linewidth':3,'edgecolor':BG_DEEP}, explode=[0,0.07])
    ax.add_patch(plt.Circle((0,0),0.49,fc=BG_DEEP))
    ax.text(0, 0.12, f"{p[1]:.1f}%", ha='center', color=RED,     fontsize=22, fontweight='bold')
    ax.text(0,-0.13, "Churn",         ha='center', color=TEXT_MID, fontsize=10)
    ax.set_title(label, color=TEXT_HI, fontsize=13, fontweight='bold', pad=14)
fig.suptitle("Churn Rate: Senior vs Non-Senior Customers",
            color=TEXT_HI, fontsize=14, fontweight='bold', y=1.02)
fig.legend(handles=[mpatches.Patch(color=GREEN,label='Retained'),
                    mpatches.Patch(color=RED,  label='Churned')],
        loc='lower center', ncol=2, frameon=False,
        labelcolor=TEXT_HI, fontsize=10, bbox_to_anchor=(0.5,-0.04))
plt.tight_layout(); save('senior_churn.png')

# ══════════════════════════════════════════════════════════
# 9. Scatter — Total Charges vs Tenure
# ══════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(9,5.5)); base(fig,ax)
for v,c,a in [(0,GREEN,0.18),(1,RED,0.45)]:
    sub = df[df['Churn Value']==v]
    ax.scatter(sub['Tenure Months'], sub['Total Charges'],
            color=c, alpha=a, s=12, linewidths=0)
    z  = np.polyfit(sub['Tenure Months'], sub['Total Charges'], 1)
    xr = np.linspace(sub['Tenure Months'].min(), sub['Tenure Months'].max(), 200)
    ax.plot(xr, np.poly1d(z)(xr), color=c, linewidth=2, alpha=0.85, linestyle='--')
title(ax,"Total Charges vs Tenure Months","Dashed lines = linear trend per group")
ax.set_xlabel("Tenure Months (Scaled)", labelpad=10)
ax.set_ylabel("Total Charges (Scaled)", labelpad=10)
legend(ax,[GREEN,RED],['Retained','Churned']); wm(ax)
plt.tight_layout(); save('scatter_tenure_charges.png')

# ══════════════════════════════════════════════════════════
# 10. Stacked Bar — High Risk Customer Breakdown
# ══════════════════════════════════════════════════════════
hr = df.groupby(['High_Risk_Customer','Churn Value']).size().unstack(fill_value=0)
hr.columns = ['Retained','Churned']; hr['Total'] = hr.sum(axis=1)
hr['Churn Rate'] = hr['Churned']/hr['Total']*100
hr.index = ['Normal Risk','High Risk']
fig, ax = plt.subplots(figsize=(7,5)); base(fig,ax)
x = np.arange(len(hr)); w = 0.5
ax.bar(x, hr['Retained'], w, color=GREEN, alpha=0.82, edgecolor=BG_DEEP, linewidth=0.5, label='Retained')
ax.bar(x, hr['Churned'],  w, color=RED,   alpha=0.82, edgecolor=BG_DEEP, linewidth=0.5, label='Churned', bottom=hr['Retained'])
for i,(idx,row) in enumerate(hr.iterrows()):
    ax.text(i, row['Total']+30, f"Churn: {row['Churn Rate']:.1f}%",
            ha='center', color=RED, fontsize=11, fontweight='bold')
    ax.text(i, row['Retained']/2, f"{int(row['Retained']):,}",
            ha='center', color=BG_DEEP, fontsize=9.5, fontweight='bold')
    ax.text(i, row['Retained']+row['Churned']/2, f"{int(row['Churned']):,}",
            ha='center', color=BG_DEEP, fontsize=9.5, fontweight='bold')
ax.set_xticks(x); ax.set_xticklabels(hr.index, color=TEXT_HI, fontsize=12)
ax.set_ylabel("Number of Customers", labelpad=10)
title(ax,"High Risk Customer Breakdown","Stacked count with churn rate labels")
legend(ax,[GREEN,RED],['Retained','Churned']); wm(ax)
plt.tight_layout(); save('high_risk_breakdown.png')

print("\n🎉 كل الـ 10 رسومات اتحفظت في:", OUTPUT_DIR)
