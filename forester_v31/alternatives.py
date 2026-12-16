from checks import *
from scipy.optimize import linprog
# Static necessary conditions at v30 waypoints after seat release.
# Other hand is just losing contact. No transverse COM displacement.
roll=250*G*(.5314-.525)
def single(r,side):
    rows=[];b=[]
    def upper(x,y,c):
        rows.append([x,y]);b.append(c)
    def bound(x,y,c,m):
        upper(x,y,m-c);upper(-x,-y,m+c)
    D=2*W*(r['cg']-r['d'])
    s=r['span']
    upper(1.27+1.095,0,2*W*1.095+side*roll)
    for sign in [-1,1]:
        upper(-.35,sign,0);upper(.35,sign,.35*2*W)
        upper(sign*s+1.55,0,2*W*1.55-sign*D)
    bound(-s,.5,-D+G*250*1.67,2*111.666)
    bound(r['dx'],r['sz'],-G*(r['arm']-1807*r['sx']),68.937)
    bound(r['wx']-r['ex'],r['ez'],-G*803.5*(r['wx']-r['ex']),49.851)
    return int(linprog([0,0],A_ub=rows,b_ub=b,bounds=[(0,2*W),(None,None)]).success)
out=[]
for t in range(71):
    r=pose(t,.02)
    # One roller opposed; keep the commanded vertical reaction and path.
    loads=[]
    for ratio in [.02,.04,.10,.20]:
        T=r['Ts']+(.02-ratio)*r['F']*r['sz']
        loads.append(abs(T))
    out.append([t,single(r,1),single(r,-1),*loads])
z=np.array(out)
save('alternatives',z,'t left_possible right_possible shoulder02 shoulder04 shoulder10 shoulder20')
print(np.where(z[:,1])[0],np.where(z[:,2])[0],z[:,3:].max(0))
