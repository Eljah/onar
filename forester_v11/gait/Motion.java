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
    static double light;
    static double packX=-.97,toolMass=250,oneDrive=1020,hardware=2500;
    static double kgRobot(){return 16634.0+6*oneDrive+hardware+2*(toolMass-200);}
    static V crank(V upper,V lower){
        V axis=upper.cross(lower).unit();double a=toRadians(0);
        return lower.mul(cos(a)).add(axis.cross(lower).mul(sin(a))).mul(.50);
    } static double h,d,m,comp,cWalk=.42,bias;
    static double cross,grade,lean,tilt;
    static double butt=.72;
    static V gravity,axisTree;
    static V rotate(V r){return new V(r.x,r.y*cos(lean)+r.z*sin(lean),r.z*cos(lean)-r.y*sin(lean));}
    static V tiltPoint(V r,V origin){return origin.add(rotate(r.sub(origin)));}
    static Frame frame(V[] feet,double x,double y,double c,boolean carry){
        V delta=new V(x,y,0),trunk=new V(x+2.85,y*(1-comp)+bias,.72);
        var g=grips(h,d);
        V pivot=hip(c),P=pivot.add(delta);
        double worldY=P.y*cos(cross)-P.z*sin(cross);
        trunk=new V(x+2.85-g.mean()*axisTree.x,((1-comp)*worldY+butt*sin(cross))/cos(cross),butt);
        Pose p=new Pose("transport","","",h,d,0,new V(2.85,-comp*y+bias,.72+g.mean()),c,-1);
        for(int i=0;i<2;i++){V S=tiltPoint(shoulder(c,i),pivot),W=carry?trunk.sub(delta).add(axisTree.mul(i==0?g.lower():g.upper())):tiltPoint(new V(2.2,i==0?-.55:.55,4.65),pivot);
            double ey=(i==0?-1:1)* .65+2*sin(lean)-(Walk.design>=34&&i==0&&carry?.08:0); V E=ik(new V(S.x,ey,S.z),new V(W.x,ey,W.z),sqrt(L1*L1-pow(S.y-ey,2)),sqrt(L2*L2-pow(W.y-ey,2)),carry&&i==0?EZ.mul(-1):EZ).middle();
            
            p.arms[i]=new IK(S,E,W,S.sub(W).norm(),true);}
        List<Mass> a=new ArrayList<>();
        for(Mass b:masses(p,"C")){
            if(b.id().matches(".*(foot|shin|thigh)|large_right|small_left"))continue;
            double kg=b.m();
            if(b.id().equals("hydraulic_reserve"))kg=Drive.aux;
            if(b.id().equals("powerpack")){a.add(new Mass("powerpack",kg,P.add(rotate(new V(packX,0,3.03)))));continue;}
            if(b.id().endsWith("_gripper"))kg+=420;
            if(b.id().endsWith("_arm"))kg+=Drive.extra[5]+Drive.extra[6];
            if(b.id().endsWith("_forearm"))kg+=Drive.extra[7];
            a.add(new Mass(b.id(),kg,(Set.of("torso","sensor_head","operator_cab").contains(b.id())?tiltPoint(b.c(),pivot):b.c()).add(delta)));
        }
        V pelvis=hip(c).add(delta);
        a.add(new Mass("carrier",hardware+400,pelvis));
        for(int side:new int[]{-1,1}){
            a.add(new Mass("roll",oneDrive,pelvis.add(new V(-1.18,side*.41,0))));

            for(int t=1;t<=2;t++)a.add(new Mass("pitch",oneDrive,pelvis.add(new V(-1.18,side*.41,t*.79))));
        }
        double length=0,clear=99,arm=0;V[] joints=new V[10];
        for(int i=0;i<2;i++){
            var l=ik(p.legs[i].proximal().add(delta),feet[i].add(EZ.mul(.5)),LU,LL,EX);
            length=max(length,l.reach());arm=max(arm,p.arms[i].reach());
            a.add(new Mass("foot",1125-565*light,feet[i].add(EZ.mul(.2))));
            a.add(new Mass("shin",(1150+Drive.extra[3]+Drive.extra[4])*(1-light)+600*light,midpoint(l.middle(),l.distal())));
            a.add(new Mass("thigh",(1150+Drive.extra[0]+Drive.extra[1]+Drive.extra[2])*(1-light)+900*light,midpoint(l.middle(),l.proximal())));
            var n=leg(0,i);var s=obj(sawInput.get(i));
            V from=n.middle().sub(n.distal()),to=l.middle().sub(l.distal());
            V up=l.proximal().sub(l.distal()); V axis=new V(0,up.y,up.z).unit().cross(EX);
            V center=l.distal().add(to.mul(.44)).add(axis.mul((i==0?-1:1)*.385));
            clear=min(clear,center.z-.115*abs(axis.z)-(.5+.08)*sqrt(max(0,1-axis.z*axis.z)));
            a.add(new Mass("saw",(i==0?1800:800)*(1-light)+toolMass*light,center));
            joints[i*5]=l.middle();joints[i*5+1]=l.proximal();joints[i*5+2]=p.arms[i].proximal().add(delta);
            joints[i*5+3]=p.arms[i].middle().add(delta);joints[i*5+4]=p.arms[i].distal().add(delta);
        }
        if(carry)a.add(new Mass("tree",m,trunk.add(axisTree.mul(.38*h))));
        if(abs(totalMass(a)-kgRobot()-(carry?m:0))>.001)throw new AssertionError(totalMass(a)+" vs "+kgRobot());
        return new Frame(a,feet,hip(c).add(delta),trunk,length,arm,clear,joints);
    }
    static V zmp(Frame a,Frame b,Frame c,double rate){
        V F=ZERO,M=ZERO;
        for(int i=0;i<b.masses.size();i++){
            Mass m=b.masses.get(i);
            V f=a.masses.get(i).c().add(c.masses.get(i).c()).sub(m.c().mul(2)).mul(rate*rate).add(gravity).mul(m.m());
            F=F.add(f);M=M.add(m.c().cross(f));
        }
        return new V(-M.y/F.z,M.x/F.z,0);
    }
}
