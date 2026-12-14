import java.io.*;
import java.nio.file.*;
import java.util.*;
import static java.lang.Math.*;

public class Motion extends ForesterAnalysis {
    static PrintWriter csv(String name,String header)throws Exception{
        var w=new PrintWriter("results/"+name+".csv","UTF-8");w.println(header);return w;
    }
    record Frame(List<Mass> masses,V[] feet,V hip,V tree,double leg,double arm,double clearance,V[] joints){}
    static double ease(double f){return f*f*f*(10+f*(-15+6*f));}
    static double h,d,m,comp,cWalk=.42,bias;
    static Frame frame(V[] feet,double x,double y,double c,boolean carry){
        V delta=new V(x,y,0),trunk=new V(x+2.6,y*(1-comp)+bias,.72);
        var g=grips(h,d);
        Pose p=new Pose("transport","","",h,d,0,new V(2.6,-comp*y+bias,.72+g.mean()),c,-1);
        if(!carry)for(int i=0;i<2;i++)p.arms[i]=ik(shoulder(c,i),new V(1.1,i==0?-1.3:1.3,4.5),L1,L2,EX);
        List<Mass> a=new ArrayList<>();
        for(Mass b:masses(p,"C")){
            if(b.id().matches(".*(foot|shin|thigh)|large_right|small_left"))continue;
            double kg=b.m();
            if(b.id().equals("hydraulic_reserve"))kg=Drive.aux;
            if(b.id().endsWith("_arm"))kg+=Drive.extra[5]+Drive.extra[6];
            if(b.id().endsWith("_forearm"))kg+=Drive.extra[7];
            a.add(new Mass(b.id(),kg,b.c().add(delta)));
        }
        double length=0,clear=99,arm=0;V[] joints=new V[10];
        for(int i=0;i<2;i++){
            var l=ik(p.legs[i].proximal().add(delta),feet[i].add(EZ.mul(.5)),LU,LL,EX);
            length=max(length,l.reach());arm=max(arm,p.arms[i].reach());
            a.add(new Mass("foot",1125,feet[i].add(EZ.mul(.2))));
            a.add(new Mass("shin",1150+Drive.extra[3]+Drive.extra[4],midpoint(l.middle(),l.distal())));
            a.add(new Mass("thigh",1150+Drive.extra[0]+Drive.extra[1]+Drive.extra[2],midpoint(l.middle(),l.proximal())));
            var n=leg(0,i);var s=obj(sawInput.get(i));
            V from=n.middle().sub(n.distal()),to=l.middle().sub(l.distal());
            V center=l.distal().add(rotateBetween(vec(s.get("stowed_center")).sub(n.distal()),from,to));
            V axis=rotateBetween(EY,from,to);
            clear=min(clear,center.z-(val(s,"radius")+.08)*sqrt(max(0,1-axis.z*axis.z)));
            a.add(new Mass("saw",i==0?1800:800,center));
            joints[i*5]=l.middle();joints[i*5+1]=l.proximal();joints[i*5+2]=p.arms[i].proximal().add(delta);
            joints[i*5+3]=p.arms[i].middle().add(delta);joints[i*5+4]=p.arms[i].distal().add(delta);
        }
        if(carry)a.add(new Mass("tree",m,trunk.add(EZ.mul(.38*h))));
        if(abs(totalMass(a)-Drive.machine()-(carry?m:0))>.001)throw new AssertionError();
        return new Frame(a,feet,hip(c).add(delta),trunk,length,arm,clear,joints);
    }
    // Solve the horizontal pelvis offset for a specified projection of the system COM.
    static Frame solve(V[] feet,V target,boolean carry){
        double x=target.x,y=target.y;
        for(int j=0;j<16;j++){
            Frame f=frame(feet,x,y,carry?cWalk:.25,carry);V error=target.sub(cg(f.masses));
            if(hypot(error.x,error.y)<1e-8)return f;
            x+=1.35*error.x;y+=1.35*error.y;
        }
        return frame(feet,x,y,carry?cWalk:.25,carry);
    }
    static V foot(int i,double x,double z){return new V(x,2*i-1,z);}
    static Frame sample(int k,double u,double step,double lift,boolean carry){
        double q=ease(u),z=lift*pow(4*u*(1-u),3);
        V r=foot(0,k<=1?0:k==2?q*step:step,k==2?z:0);
        V l=foot(1,k==0?0:k==1?q*step:step,k==1?z:0);
        V target=switch(k){case 0->r.mul(q);case 1->r;case 2->l;default->midpoint(r,l);};
        if(k==2)target=l;
        return solve(new V[]{r,l},target,carry);
    }
    static Frame pose(int k,double u,double step, double lift,boolean carry){
        if(k==2){
            V r=foot(0,0,0),l=foot(1,step,0);
            return solve(new V[]{r,l},r.mul(1-ease(u)).add(l.mul(ease(u))),carry);
        }
        if(k==4){
            V r=foot(0,step,0),l=foot(1,step,0);
            return solve(new V[]{r,l},new V(step,1-ease(u),0),carry);
        }
        return sample(k==3?2:k,u,step,lift,carry);
    }
    // Filter the residual of the point-mass ZMP equation with an implicit
    // inverted pendulum operator. Endpoints are kept at rest using mirrored ghosts.
    static V zmp(Frame a,Frame b,Frame c,double rate){
        V F=ZERO,M=ZERO;
        for(int i=0;i<b.masses.size();i++){
            Mass m=b.masses.get(i);
            V f=a.masses.get(i).c().add(c.masses.get(i).c()).sub(m.c().mul(2)).mul(rate*rate).add(EZ.mul(G)).mul(m.m());
            F=F.add(f);M=M.add(m.c().cross(f));
        }
        return new V(-M.y/F.z,M.x/F.z,0);
    }
    static void controlled(int N,double T,PrintWriter w,boolean save,boolean carry)throws Exception{
        int n=5*N;Frame[] a=new Frame[n+1];V[] goal=new V[n+1],r=new V[n+1],x=new V[n+1];
        double b=4/G*pow(N/T,2),q[]=new double[n+1];
        for(int i=0;i<=n;i++){
            int k=min(4,i/N);a[i]=pose(k,(i-k*N)/(double)N,carry?-.8:.8,.25,carry);
            V v=cg(a[i].masses);goal[i]=x[i]=new V(v.x,v.y,0);
        }
        for(int iter=0;iter<6;iter++){
            for(int i=0;i<=n;i++){
                V err=goal[i].sub(zmp(a[i==0?0:i-1],a[i],a[i==n?n:i+1],N/T));
                double diag=1+(i==0||i==n?b:2*b)-(i==0?0:b*q[i-1]);
                q[i]=b/diag;r[i]=err.add(i==0?ZERO:r[i-1].mul(b)).mul(1/diag);
            }
            for(int i=n;i>=0;i--){
                if(i<n)r[i]=r[i].add(r[i+1].mul(q[i]));
                x[i]=x[i].add(r[i].mul(.88));a[i]=solve(a[i].feet,x[i],carry);
            }
        }
        double[] moments=new double[3];double peak=0,leg=0,arm=0,err=0,mu=0,clear=99,travel=0;
        var frames=new ArrayList<Object>();
        for(int i=0;i<=n;i++){
            Frame f=a[i],prev=a[max(0,i-1)],next=a[min(n,i+1)];
            V z=zmp(prev,f,next,N/T),e=z.sub(goal[i]);
            V acc=cg(prev.masses).add(cg(next.masses)).sub(cg(f.masses).mul(2)).mul(pow(N/T,2));
            double g=G+acc.z,share=(1+abs(goal[i].y))/2;
            double pressure=totalMass(f.masses)*g*share/1000/((footL-2*abs(e.x))*(footW-2*abs(e.y)));
            for(int side=0;side<2;side++){
                double fraction=max(0,min(1,(1+(side*2-1)*goal[i].y)/2));
                V contact=f.feet[side].add(e);
                V reaction=acc.add(EZ.mul(G)).mul(totalMass(f.masses)*fraction);
                for(int joint=0;joint<3;joint++){
                    V origin=joint==0?f.feet[side].add(EZ.mul(.5)):f.joints[5*side+joint-1];
                    V torque=contact.sub(origin).cross(reaction);
                    int start=f.masses.size()-(carry?9:8)+4*side;
                    for(int j=start;j<start+4;j++){
                        if(j-start>joint&&!(j-start==3&&joint>=1)) continue;
                        Mass part=f.masses.get(j);
                        V ai=prev.masses.get(j).c().add(next.masses.get(j).c()).sub(part.c().mul(2)).mul(pow(N/T,2));
                        torque=torque.sub(part.c().sub(origin).cross(ai.add(EZ.mul(G)).mul(part.m())));
                    }
                    Drive.legs[side][joint]=torque.mul(-.001);
                    moments[joint]=max(moments[joint],torque.norm()/1000);
                }
            }
            Drive.recordFrame(i,prev,f,next,N/T,carry);
            peak=max(peak,pressure);err=max(err,e.norm());mu=max(mu,hypot(acc.x,acc.y)/g);
            arm=max(arm,f.arm);leg=max(leg,f.leg);clear=min(clear,f.clearance);
            travel=max(travel,abs(f.hip.y));
            if(save&&i%2==0){
                List<Object> row=new ArrayList<>(List.of(min(4,i/N),i*T/N,pressure,f.hip.out(),z.out(),f.tree.out(),f.feet[0].out(),f.feet[1].out()));
                for(V v:f.joints)row.add(v.out());frames.add(row);
            }
        }
        w.printf("%.1f,%d,%.5f,%.6f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.2f,%.2f,%.2f,%.2f,%b,%.2f,%.2f%n",T,N,peak,err,arm,leg,mu,clear,travel,a[n].tree.x-a[0].tree.x,moments[0],moments[1],moments[2],comp,carry,cWalk,bias);
        if(save)Files.writeString(Path.of("results/"+(carry?(comp==1?"control":"partial"):"forward")+".json"),Json.write(frames,0));
    }
    static void gait(PrintWriter out,String id,boolean carry,double step,double lift,double T,int N,boolean save)throws Exception{
        double rangeLo=99,rangeHi=-99,peak=0,dx=0,dy=0,maxLeg=0,maxArm=0,clear=99,side=0,friction=0,minMargin=99;
        var frames=new ArrayList<Object>();
        for(int k=0;k<5;k++){
            Frame[] f=new Frame[N+1];
            for(int j=0;j<=N;j++)f[j]=pose(k,j/(double)N,step,lift,carry);
            for(int j=0;j<=N;j++){
                Frame b=f[j];V force=ZERO,moment=ZERO;
                for(int i=0;i<b.masses.size();i++){
                    Mass a=b.masses.get(i);
                    V acc=j==0||j==N?ZERO:f[j+1].masses.get(i).c().add(f[j-1].masses.get(i).c()).sub(a.c().mul(2)).mul(N*N/(T*T));
                    V load=acc.add(EZ.mul(G)).mul(a.m());force=force.add(load);moment=moment.add(a.c().cross(load));
                }
                V cop=new V(-moment.y/force.z,moment.x/force.z,0);
                double lower=force.z/(2*footL*footW*1000);
                // For |y| >= 1 even a fully saturated outer strip cannot carry more
                // force than its area times the allowed peak. Exact lateral bound.
                double cy=abs(cop.y);
                if(cy>=1) lower=cy>=1.55?Double.POSITIVE_INFINITY:lower*footW/(1.55-cy);
                else {
                    double v=cy+.45;
                    double t=(sqrt(v*v+2.2*(1-cy))-v)/1.1;
                    lower*=2/(1+t);
                }
                if(k==1||k==3) lower=force.z/(2*footL*footW*1000);
                if(k==1||k==3){
                    V e=cop.sub(b.feet[k==1?0:1]);dx=max(dx,abs(e.x));dy=max(dy,abs(e.y));
                    double margin=min(footL/2-abs(e.x),footW/2-abs(e.y));minMargin=min(minMargin,margin);
                    lower=margin<=0?Double.POSITIVE_INFINITY:2*lower/(1-max(2*abs(e.x)/footL,2*abs(e.y)/footW));
                }
                rangeLo=min(rangeLo,b.tree.y);rangeHi=max(rangeHi,b.tree.y);peak=max(peak,lower);side=max(side,abs(b.hip.y));maxLeg=max(maxLeg,b.leg);maxArm=max(maxArm,b.arm);
                friction=max(friction,hypot(force.x,force.y)/force.z);clear=min(clear,b.clearance);
                if(save&&j%4==0){
                    List<Object> row=new ArrayList<>(List.of(k,(k+j/(double)N)*T,lower,b.hip.out(),cop.out(),b.tree.out(),b.feet[0].out(),b.feet[1].out()));
                    for(V v:b.joints)row.add(v.out());frames.add(row);
                }
            }
        }
        out.printf("%s,%.2f,%.2f,%.1f,%d,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f%n",id,step,lift,T,N,peak,dx,dy,minMargin,side,maxLeg,maxArm,clear,friction,rangeHi-rangeLo);
        if(save)Files.writeString(Path.of("results/"+id+".json"),Json.write(frames,0));
    }
    static void fall()throws Exception{
        try(var w=csv("fall","length_m,initial_deg,angle_deg,elapsed_s,tip_horizontal_m")){
            for(double length:new double[]{30,35})for(double a:new double[]{1,5,10}){
                double t=0,omega=0,u=toRadians(a),dt=.0002;
                for(int angle:new int[]{15,30,45,60,90}){
                    while(u<toRadians(angle)){
                        omega+=dt*1.5*G*sin(u)/length;
                        u+=dt*omega;t+=dt;
                    }
                    w.printf("%.0f,%.0f,%d,%.4f,%.3f%n",length,a,angle,t,length*sin(u));
                }
            }
        }
    }
    static void terrain()throws Exception{
        try(var w=csv("terrain","step_m,raised_ground_m,crouch,leg_m,min_guard_z_over_higher_plane_m")){
            for(double step:new double[]{.8,1.6,2.9,3.2})for(double z:new double[]{-.4,-.2,0,.2,.42,.6})for(double c:new double[]{.25,.42,.6,.8}){
                V[] feet={foot(0,0,0),foot(1,step,z)};
                double l=0,guard=99;
                for(int j=0;j<=20;j++){
                    V target=feet[0].mul(1-j*.05).add(feet[1].mul(j*.05));
                    double x=target.x,y=target.y;
                    Frame b=null;
                    for(int t=0;t<12;t++){
                        b=frame(feet,x,y,c,false);
                        V e=target.sub(cg(b.masses));x+=1.35*e.x;y+=1.35*e.y;
                    }
                    l=max(l,b.leg);guard=min(guard,b.clearance-max(z,0));
                }
                w.printf("%.2f,%.2f,%.2f,%.4f,%.4f%n",step,z,c,l,guard);
            }
        }
    }
    static void trees()throws Exception{
        try(var w=csv("trees","height_m,dbh_m,nom_kg,upper_kg,cut_m,saw,lower_m,upper_m,crown_start_m,max_knife_s_m,crouch,axial_clamp_kN,feed_clamp_kN,lever_at_40kNm_m,clean_stem_min_block_m,half_span_on_ground_m,nominal_single_kPa")){
            for(Object input:treeInput){
                var a=obj(input);double H=val(a,"height"),D=val(a,"dbh"),M=nominalMass(H,D),U=massBound(H,D,1);
                var g=grips(H,D);double best=-1,cBest=-1;
                for(int i=0;i<=1000;i++){
                    double c=i*.001;V s=shoulder(c,1);
                    if(arm(c,0,new V(2.6,0,.72+g.lower())).reach()>(L1+L2)*reachMargin)continue;
                    double z=s.z+sqrt(pow((L1+L2)*reachMargin,2)-pow(s.x-2.6,2)-s.y*s.y)-.72;
                    if(z>=g.upper()&&z>best){best=z;cBest=c;}
                }
                double R=.6*D;
                double half=sqrt(max(0,pow((L1+L2)*reachMargin,2)-pow(shoulder(1,0).x-2.6,2)-pow(shoulder(1,0).z-max(.45,R),2)));
                w.printf("%.2f,%.3f,%.3f,%.3f,%.4f,%d,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.2f,%.3f,%.3f,%.3f%n",H,D,M,U,1.2*D,cutSaw(D),g.lower(),g.upper(),.58*H,best,cBest,1.3*G*U/350,(16000+1.3*G*U)/350,40./16,.45-R,half,(20000+M)*G/2640);
            }
        }
    }
    public static void main(String[] args)throws Exception{
        Locale.setDefault(Locale.ROOT);load(Path.of("base_machine_spec.json"));Files.createDirectories(Path.of("results"));trees();fall();h=16.4;d=.158;terrain();
        try(var w=csv("gait","case,advance_m,lift_m,phase_s,samples_per_phase,pressure_lower_bound_kPa,max_abs_ex_m,max_abs_ey_m,min_single_edge_m,max_abs_pelvis_y_m,leg_m,arm_m,min_disk_guard_z_m,mu_required,trunk_or_reference_sway_m")){
            for(double H:new double[]{0,8.8,16.4,20}){
                h=H==0?16.4:H;d=H==8.8?.094:H==20?.25:.158;m=nominalMass(h,d);
                String id=H==0?"approach":"back"+(int)(10*H);
                for(double T:new double[]{2,4,6,8,12,16,20})gait(w,id,H>0,H==0?.8:-.8,.25,T,80,T==16);
                gait(w,id,H>0,H==0?.8:-.8,.25,4,160,false);
                if(H==16.4){
                    for(double f:new double[]{.5,.8,1}){
                        comp=f;for(double T:new double[]{4,8,12,16,20})gait(w,"steady"+(int)(100*f),true,-.8,.25,T,80,T==16);
                    }
                    comp=1;
                    try(var ctl=csv("control","phase_s,N,constructed_peak_kPa,max_zmp_error_m,arm_m,leg_m,mu,min_guard_z_m,pelvis_abs_y_m,trunk_advance_m,ankle_kNm,knee_kNm,hip_kNm,compensation,carry,crouch_input_loaded,y_bias_m")){
                        for(double T:new double[]{2,3,4,6,8})controlled(80,T,ctl,T==4,true);
                        controlled(160,4,ctl,false,true);
                        comp=.5;controlled(80,4,ctl,true,true);
                        comp=0;controlled(80,4,ctl,true,false);
                        comp=1;
                        for(double c:new double[]{.30,.36,.42,.48})for(double dy:new double[]{0,.12,.24}){
                            cWalk=c;bias=dy;controlled(80,4,ctl,false,true);
                        }
                        cWalk=.42;bias=0;
                    }
                    comp=0;
                }
                if(H==0)for(double step:new double[]{1.6,2.9,3.2})gait(w,"stump",false,step,.60,6,80,false);
            }
        }
    }
}
