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
    static double light; static double h,d,m,comp,cWalk=.42,bias;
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
            if(b.id().equals("pelvis"))kg+=light*2*(1125-500+1150+Drive.extra[3]+Drive.extra[4]-600+1150+Drive.extra[0]+Drive.extra[1]+Drive.extra[2]-900+1300-200);
            if(b.id().endsWith("_arm"))kg+=Drive.extra[5]+Drive.extra[6];
            if(b.id().endsWith("_forearm"))kg+=Drive.extra[7];
            a.add(new Mass(b.id(),kg,b.c().add(delta)));
        }
        double length=0,clear=99,arm=0;V[] joints=new V[10];
        for(int i=0;i<2;i++){
            var l=ik(p.legs[i].proximal().add(delta),feet[i].add(EZ.mul(.5)),LU,LL,EX);
            length=max(length,l.reach());arm=max(arm,p.arms[i].reach());
            a.add(new Mass("foot",1125-625*light,feet[i].add(EZ.mul(.2))));
            a.add(new Mass("shin",(1150+Drive.extra[3]+Drive.extra[4])*(1-light)+600*light,midpoint(l.middle(),l.distal())));
            a.add(new Mass("thigh",(1150+Drive.extra[0]+Drive.extra[1]+Drive.extra[2])*(1-light)+900*light,midpoint(l.middle(),l.proximal())));
            var n=leg(0,i);var s=obj(sawInput.get(i));
            V from=n.middle().sub(n.distal()),to=l.middle().sub(l.distal());
            V center=l.distal().add(rotateBetween(vec(s.get("stowed_center")).sub(n.distal()),from,to));
            V axis=rotateBetween(EY,from,to);
            clear=min(clear,center.z-(val(s,"radius")+.08)*sqrt(max(0,1-axis.z*axis.z)));
            a.add(new Mass("saw",(i==0?1800:800)*(1-light)+200*light,center));
            joints[i*5]=l.middle();joints[i*5+1]=l.proximal();joints[i*5+2]=p.arms[i].proximal().add(delta);
            joints[i*5+3]=p.arms[i].middle().add(delta);joints[i*5+4]=p.arms[i].distal().add(delta);
        }
        if(carry)a.add(new Mass("tree",m,trunk.add(EZ.mul(.38*h))));
        if(abs(totalMass(a)-Drive.machine()-(carry?m:0))>.001)throw new AssertionError();
        return new Frame(a,feet,hip(c).add(delta),trunk,length,arm,clear,joints);
    }
    static V zmp(Frame a,Frame b,Frame c,double rate){
        V F=ZERO,M=ZERO;
        for(int i=0;i<b.masses.size();i++){
            Mass m=b.masses.get(i);
            V f=a.masses.get(i).c().add(c.masses.get(i).c()).sub(m.c().mul(2)).mul(rate*rate).add(EZ.mul(G)).mul(m.m());
            F=F.add(f);M=M.add(m.c().cross(f));
        }
        return new V(-M.y/F.z,M.x/F.z,0);
    }
}
