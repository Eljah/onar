import java.io.*;
import java.nio.file.*;
import java.util.*;
import static java.lang.Math.*;

public class Drive extends Motion {
    static V[][] legs=new V[2][3];
    static String[] names={"hip_roll","hip_pitch","knee","ankle_roll","ankle_pitch","shoulder_pitch","shoulder_side","elbow"};
    static int n=400;
    static double[][][] q=new double[2][16][700],tau=new double[2][16][700];
    static double dt=.05;
    static double[] extra=new double[8];static double aux=1220;
    static double machine(){return 19230+aux+2*Arrays.stream(extra).sum();}
    static double phase=4;
    static String prefix="";
    static PrintWriter csv(String name,String header)throws Exception{return Motion.csv(prefix+name,header);}
    static void set(int i,boolean carry,int side,int j,double angle,double torque){
        int k=carry?1:0; q[k][side*8+j][i]=angle;tau[k][side*8+j][i]=torque;
    }
    static double bend(V a,V b){return atan2(a.cross(b).norm(),a.dot(b));}
    static void recordFrame(int i,Frame prev,Frame f,Frame next,double rate,boolean carry){
        for(int s=0;s<2;s++){
            V A=f.feet()[s].add(EZ.mul(.5)),K=f.joints()[5*s],H=f.joints()[5*s+1];
            V U=K.sub(H).unit(),B=A.sub(K).unit(),dir=A.sub(H);
            double roll=atan2(dir.y,-dir.z);
            V pitch=new V(0,-cos(roll),-sin(roll));
            set(i,carry,s,0,roll,legs[s][2].x);
            set(i,carry,s,1,asin(U.x),legs[s][2].dot(pitch));
            set(i,carry,s,2,bend(U,B),legs[s][1].dot(U.cross(B).unit()));
            set(i,carry,s,3,-roll,legs[s][0].x);
            set(i,carry,s,4,-asin(B.x),legs[s][0].dot(pitch));
            V S=f.joints()[5*s+2],E=f.joints()[5*s+3],W=f.joints()[5*s+4];
            V upper=E.sub(S).unit(),low=W.sub(E).unit();
            V[] arm={ZERO,ZERO};
            for(int j=0;j<f.masses().size();j++){
                Mass part=f.masses().get(j);
                boolean tree=part.id().equals("tree");
                if(!tree&&!(j>=5*s&&j<5*s+5))continue;
                V ai=prev.masses().get(j).c().add(next.masses().get(j).c()).sub(part.c().mul(2)).mul(rate*rate);
                V force=ai.add(EZ.mul(G)).mul(.001*part.m()*(tree?.5:1));
                V at=tree?W:part.c();
                arm[0]=arm[0].add(at.sub(S).cross(force));
                if(tree||j==5*s+1||j==5*s+4)arm[1]=arm[1].add(at.sub(E).cross(force));
            }
            double p=atan2(upper.x,-upper.z);
            set(i,carry,s,5,p+toRadians(50*(carry?cWalk:.25)),-arm[0].y);
            set(i,carry,s,6,asin(upper.y),arm[0].dot(new V(cos(p),0,sin(p))));
            set(i,carry,s,7,bend(upper,low),arm[1].dot(upper.cross(low).unit()));
        }
    }
    static void run()throws Exception{
        Locale.setDefault(Locale.ROOT);load(Path.of("base_machine_spec.json"));footW=1.40;footArea=2*footL*footW;massInput.put("feet_pair",2250);
        Files.createDirectories(Path.of("results"));h=16.4;d=.158;m=nominalMass(h,d);
        try(var w=csv("validation","phase_s,N,peak_kPa,zmp_error,arm,leg,mu,guard,pelvis,advance,ankle,knee,hip,comp,carry,c,bias")){
            comp=0;controlled(80,phase,w,false,false);comp=.5;controlled(80,phase,w,false,true);
        }
    }
    // CDH2 MP5 comparison envelope and CGKD rod end (not a supplier drawing).
    record Size(int D,int rod,int OD,int XO,int CH,double body,double per100,double eye,double Fadm){
        double A(){return PI*D*D/4e6;}
        double B(){return A()-PI*rod*rod/4e6;}
    }
    static Size[] catalog={
        new Size(80,50,145,395,120,32,3.2,4,114.4),
        new Size(100,63,170,442,140,51,5.2,7.2,158.7),
        new Size(125,80,206,520,180,95,8.2,15,256.5),
        new Size(140,90,226,580,195,131,10.7,19,276.8),
        new Size(160,100,265,617,210,185,12.6,25.5,391.1),
        new Size(180,110,292,690,235,255,14.7,36.5,442.8),
        new Size(200,125,306,756,260,349,19,52.5,527.7),
        new Size(250,160,395,903,310,673,32.7,82.5,811.8)};
    record Pick(Size size,double a,double b,double offset,int sign,double stroke,double mass,double peakP,double peakF,double v,double qin,double qout,double lmin,double lmax,double minLever){
        double length(double x){return sqrt(a*a+b*b-2*a*b*cos(offset+sign*x));}
        double lever(double x){return sign*a*b*sin(offset+sign*x)/length(x);}
    }
    static double signQ(int j,int s){return (j==0||j==3||j==6)?(s==0?-1:1):1;}
    static double pressure(Size z,double F){
        return (abs(F)/.92/1000+1*(F>0?z.B():z.A()))/(F>0?z.A():z.B());
    }
    static int last;
    static void poses()throws Exception{
        massInput.put("hydraulic_reserve",aux);
        massInput.put("shins_pair",2300+2*(extra[3]+extra[4]));
        massInput.put("thighs_pair",2300+2*(extra[0]+extra[1]+extra[2]));
        massInput.put("upper_arm_each",400+extra[5]+extra[6]);
        massInput.put("forearm_each",350+extra[7]);
        Env flat=new Env("flat",0,"X",ZERO,ZERO);
        last=n;
        try(var w=csv("poses","i,key,side,axis,deg,kNm,crouch,pressure_kPa")){
            for(Pose p:cycleRaw(h,d,.80)){
                int i=++last;
                var r=evaluate(p,massBound(h,d,1),.38,flat,0);
                for(int s=0;s<2;s++){
                    var l=p.legs[s];V A=l.distal(),K=l.middle(),H=l.proximal();
                    V U=K.sub(H).unit(),B=A.sub(K).unit(),dir=A.sub(H);
                    double roll=atan2(dir.y,-dir.z);
                    V pitch=new V(0,-cos(roll),-sin(roll));
                    var leg=obj(arr(r.get("legs")).get(s));var arm=obj(arr(r.get("arms")).get(s));
                    V hip=vec(leg.get("hip_moment_vector_Nm")).mul(-.001),knee=vec(leg.get("knee_moment_vector_Nm")).mul(-.001),ankle=vec(leg.get("ankle_moment_vector_Nm")).mul(-.001);
                    var a=p.arms[s];V upper=a.middle().sub(a.proximal()).unit(),low=a.distal().sub(a.middle()).unit();
                    double yaw=atan2(upper.x,-upper.z);
                    V sh=vec(arm.get("shoulder_moment_vector_Nm")).mul(-.001),el=vec(arm.get("elbow_moment_vector_Nm")).mul(-.001);
                    double[] x={roll,asin(U.x),bend(U,B),-roll,-asin(B.x),yaw+toRadians(p.c*50),asin(upper.y),bend(upper,low)};
                    double[] t={hip.x,hip.dot(pitch),knee.dot(U.cross(B).unit()),ankle.x,ankle.dot(pitch),-sh.y,sh.dot(new V(cos(yaw),0,sin(yaw))),el.dot(upper.cross(low).unit())};
                    for(int j=0;j<8;j++){
                        set(i,true,s,j,x[j],t[j]);
                        w.printf("%d,%s,%d,%s,%.4f,%.4f,%.4f,%.3f%n",i,p.key,s,names[j],toDegrees(x[j]),t[j],p.c,val(obj(r.get("design_ground_contact")),"peak_pressure_kPa"));
                    }
                }
            }
        }
    }
    static Pick choose(int j)throws Exception{
        double lo=10,hi=-10;
        for(int k=0;k<2;k++)for(int s=0;s<2;s++)for(int ii=0;ii<=(k==0?n:last);ii++){double angle=q[k][j+8*s][ii];
            double u=angle*signQ(j,s);lo=min(lo,u);hi=max(hi,u);
        }
        Pick best=null;double score=1e9;
        for(Size z:catalog)for(int dir:new int[]{-1,1})for(double b=.20;b<=(j<=2?.851:.501);b+=.05)
        for(int Phi=45;Phi<=120;Phi+=5){
            double mid=toRadians(Phi),half=(hi-lo)/2,offset=mid-dir*(lo+hi)/2;
            if(mid-half<.35||mid+half>2.8)continue;
            for(double a=1.;a<=2.201;a+=.05){
                if(a<b+.3)continue;
                double lmin=sqrt(a*a+b*b-2*a*b*cos(mid-half)),lmax=sqrt(a*a+b*b-2*a*b*cos(mid+half));
                double stroke=ceil((lmax-lmin+.06)*20)/20;
                if(lmin<stroke+(z.XO+z.CH)/1000.+.03||lmin>stroke+(z.XO+z.CH)/1000.+.08)continue;
                // Fixed pin distance must fit within both end stops.
                if(lmax>2*stroke+(z.XO+z.CH)/1000.-.03)continue;
                double mass=z.body+z.per100*10*stroke+z.eye;
                double cost=mass+30*b+5*a;
                if(cost>=score)continue;
                double P=0,F=0,V=0,Q=0,R=0,L=99;
                boolean ok=true;
                outer:for(int k=0;k<2;k++)for(int s=0;s<2;s++){
                    double prev=0,mirror=signQ(j,s);
                    for(int i=0;i<=(k==0?n:last);i++){
                        double phi=offset+dir*q[k][8*s+j][i]*mirror;
                        double len=sqrt(a*a+b*b-2*a*b*cos(phi)),lever=a*b*sin(phi)/len;
                        double f=1.25*tau[k][8*s+j][i]*mirror*dir/lever;
                        double p=pressure(z,f);
                        if(abs(f)>.93*z.Fadm||p>22.0){ok=false;break outer;}
                        double v=i==0||i>n?0:(len-prev)/dt;prev=len;
                        V=max(V,abs(v));L=min(L,lever);
                        Q=max(Q,60000*abs(v)*(v>0?z.A():z.B()));
                        R=max(R,60000*abs(v)*(v>0?z.B():z.A()));
                        F=max(F,abs(f));P=max(P,p);
                    }
                }
                if(ok&&V<=.5){best=new Pick(z,a,b,offset,dir,stroke,mass,P,F,V,Q,R,lmin,lmax,L);score=cost;}
            }
        }
        if(best==null)throw new Exception(names[j]);return best;
    }
    static Pick[] frozen;
    static boolean test;
    static void size()throws Exception{
        Pick[] p=new Pick[8];double weight=0;
        try(var w=csv("actuators","axis,bore_mm,rod_mm,stroke_mm,flange_mm,a_m,b_m,offset_deg,sign,pin_min_m,pin_max_m,min_arm_m,mass_each_kg,design_p_MPa,design_F_kN,speed_m_s,in_lpm,out_lpm")){
            for(int j=0;j<8;j++){
                Pick b=p[j]=test?frozen[j]:choose(j);weight+=2*b.mass;
                w.printf("%s,%d,%d,%.0f,%d,%.3f,%.3f,%.3f,%d,%.4f,%.4f,%.4f,%.2f,%.3f,%.3f,%.4f,%.2f,%.2f%n",names[j],b.size.D,b.size.rod,b.stroke*1000,b.size.OD,b.a,b.b,toDegrees(b.offset),b.sign,b.lmin,b.lmax,b.minLever,b.mass,b.peakP,b.peakF,b.v,b.qin,b.qout);
                w.flush();
            }
        }
        System.out.println(prefix+" robot "+machine()+" cylinders "+weight);
        if(!test){
            frozen=p;
            for(int j=0;j<8;j++)extra[j]=p[j].mass;
        }
        try(var w=csv("duty","case,t_s,supply_lpm,return_lpm,pump_MPa,shaft_kW,right_lpm,left_lpm");var ww=csv("axis","case,t_s,side,axis,deg,required_kNm,length_m,lever_m,force_kN,v_m_s,Qin_lpm,Qout_lpm,p_MPa")){
            for(int k=0;k<2;k++){
                double flowPeak=0,powerPeak=0,bankPeak=0,energy=0,vol=0;
                for(int i=0;i<=n;i++){
                    double P=0,Q=0,R=0;double[] bank=new double[2];
                    for(int s=0;s<2;s++)for(int j=0;j<8;j++){
                        Pick b=p[j];int a=8*s+j;double mir=signQ(j,s),x=q[k][a][i]*mir;
                        double f=1.25*tau[k][a][i]*mir/b.lever(x);
                        double v=i==0?0:(b.length(x)-b.length(mir*q[k][a][i-1]))/dt;
                        double qi=60000*abs(v)*(v>0?b.size.A():b.size.B()),ro=60000*abs(v)*(v>0?b.size.B():b.size.A());
                        double pr=pressure(b.size,f);
                        if(qi>.01)P=max(P,pr+2.5);
                        Q+=qi;R+=ro;bank[s]+=qi;
                        ww.printf("%d,%.2f,%d,%s,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.3f,%.3f,%.3f%n",k,i*dt,s,names[j],toDegrees(x*mir),tau[k][a][i],b.length(x),b.lever(x)*mir,f,v,qi,ro,pr);
                    }
                    double power=P*Q/60/.87;
                    w.printf("%d,%.2f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f%n",k,i*dt,Q,R,P,power,bank[0],bank[1]);
                    flowPeak=max(Q,flowPeak);bankPeak=max(bankPeak,max(bank[0],bank[1]));powerPeak=max(powerPeak,power);energy+=power*dt;vol+=Q*dt/60;
                }
                System.out.printf("case %d Q %.1f bank %.1f power %.1f avg %.1f volume %.1f%n",k,flowPeak,bankPeak,powerPeak,energy/(phase*5),vol);
            }
        }
    }
    public static void main(String[] args)throws Exception{
        for(int j=0;j<9;j++){
            prefix="pass"+j+"_";test=j>=5;phase=switch(j){case 0,5->4;case 6->8;case 7->10;case 8->15;default->12;};dt=phase/80;
            if(j>0)aux=700;
            run();poses();size();
        }
    }
}
