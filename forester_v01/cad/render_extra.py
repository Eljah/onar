import json,math
from pathlib import Path
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Rectangle,Arc
from build_cad import OUT,SPEC,save_render

for a in [0,45,90]:
    mesh=json.loads((OUT/f'mesh_{a:02d}.json').read_text())
    if a==0:
        save_render(mesh,OUT/'stage_A_skeleton.png',stage=1)
        save_render(mesh,OUT/'forester_10m_isometric.png',stage=2)
        save_render(mesh,OUT/'forester_10m_front.png',stage=2,view='front')
        save_render(mesh,OUT/'forester_10m_side.png',stage=2,view='side')
    save_render(mesh,OUT/f'pose_{a:02d}.png',tree=True,full_tree=True)

C=SPEC['saw']['center_deployed_m'];T=SPEC['grip_midpoint_m'];offset=T[0]-C[0]
R=SPEC['saw']['blade_diameter_m']/2;rh=SPEC['saw']['hub_radius_m']
D=SPEC['baseline_tree']['dbh_m']*SPEC['tree']['butt_to_dbh_ratio'];Dtarget=SPEC['saw']['cut_diameter_target_m']
fig,ax=plt.subplots(figsize=(10,7),facecolor='#f3f6f7');ax.set_facecolor('#f3f6f7')
ax.add_patch(Circle((0,0),R,facecolor='#c8d2d9',edgecolor='#5c6a73',lw=2))
ax.add_patch(Circle((0,0),rh,facecolor='#263a49',edgecolor='black'))
ax.add_patch(Circle((offset,0),D/2,facecolor='#b88750',edgecolor='#64421c',lw=2,alpha=.9))
ax.add_patch(Circle((offset,0),Dtarget/2,fill=False,linestyle='--',edgecolor='#ae432b',lw=1.5))
ax.plot([0,offset],[0,0],color='#273c4d',marker='+',lw=1)
ax.annotate(f'Centres: {1000*offset:.1f} mm',xy=(offset/2,0),xytext=(.06,.34),arrowprops={'arrowstyle':'->'},fontsize=11)
ax.text(-.53,-.07,f'Blade\nD = {1000*2*R:.0f} mm',fontsize=12,ha='center')
ax.annotate(f'Hub radius\n{1000*rh:.0f} mm',xy=(0,-rh),xytext=(-.25,-.46),arrowprops={'arrowstyle':'->'},fontsize=11,ha='center')
ax.annotate(f'Baseline cut diameter\n{1000*D:.0f} mm',xy=(offset,D/2),xytext=(.54,.47),arrowprops={'arrowstyle':'->'},fontsize=11,ha='center')
outer=(R-offset-Dtarget/2)*1000;inner=(offset-Dtarget/2-rh)*1000
ax.text(-.8,-.87,f'Target diameter {Dtarget*1000:.0f} mm: outer clearance {outer:.1f} mm; hub clearance {inner:.1f} mm.\n2D packaging only: guard, approach sweep, stiffness and tooth loading need further design.',fontsize=11,color='#394852')
ax.set_xlim(-.88,.98);ax.set_ylim(-.95,.83);ax.set_aspect('equal');ax.set_xlabel('X relative to saw axis, m');ax.set_ylabel('Y, m');ax.grid(alpha=.18)
ax.set_title('RIGHT-LEG SAW | TOP VIEW AT CUT PLANE\nDiameters and hub interference from CAD parameters',fontsize=14,fontweight='bold')
fig.savefig(OUT/'saw_layout.png',dpi=170,bbox_inches='tight');plt.close(fig)
