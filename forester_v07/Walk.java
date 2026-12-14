import static java.lang.Math.*;
import java.util.*;
import java.nio.file.*;
import java.io.*;

public class Walk extends Drive {
    static PrintWriter trip,report,trace,axes,engine;static int steps=8;
    static double clamp(double u){return min(1,max(0,u));}
    static double ramp(double u){return ease(clamp(u));}
    static void test(boolean carry,double speed,double stride,double transfer,double lift,int N,boolean save){
        int pad=4*N, end=2*pad+(steps+1)*N;
        int k=carry?1:0;
        double advance=carry?-stride:stride;
        dt=stride/speed/N;
        Frame[] f=new Frame[end+1]; V[] z=new V[end+1],x=new V[end+1],rhs=new V[end+1];
        double[] coeff=new double[end+1];double b=3.8/G/dt/dt;
        for(int i=0;i<=end;i++){
            double t=(i-pad)/(double)N;
            int j=max(0,min(steps,(int)floor(t)));
            double u=t-j;
            int move=j%2;double sign=move==0?1:-1;
            double w=ramp((u-transfer)/(1-transfer));
            double from=max(j-1,0),to=min(j+1,steps);
            double y=sign*(j==0?ramp((u+.9)/(transfer+.9)):(2*ramp(u/transfer)-1));
            if(t>steps+1)y=1-ramp(t-steps-1);
            V[] feet=new V[2];
            feet[1-move]=new V(j*advance,sign,0);
            double v=clamp((u-transfer)/(1-transfer));
            feet[move]=new V(advance*(from+(to-from)*w),-sign,lift*pow(4*v*(1-v),3));
            z[i]=feet[0].mul(.5-.5*y).add(feet[1].mul(.5+.5*y));
            x[i]=new V(advance*max(0,min(steps,t-.5))-.35,0,0);
            f[i]=frame(feet,x[i].x,0,cWalk,carry);
        }
        for(int iter=0;iter<18;iter++){
            for(int i=0;i<=end;i++){
                V diff=z[i].sub(zmp(f[max(i-1,0)],f[i],f[min(i+1,end)],1/dt));
                double diag=1+((i==0||i==end)?b:2*b)-(i==0?0:b*coeff[i-1]);
                coeff[i]=b/diag;rhs[i]=diff.add(i==0?ZERO:rhs[i-1].mul(b)).mul(1/diag);
            }
            for(int i=end;i>=0;i--){
                if(i<end)rhs[i]=rhs[i].add(rhs[i+1].mul(coeff[i]));
                x[i]=x[i].add(rhs[i].mul(.88));
                f[i]=frame(f[i].feet(),x[i].x,x[i].y,cWalk,carry);
            }
        }
        double torsion=0,err=0,leg=0,arm=0,peak=0,rate=0,mu=0,guard=99,normal=1e6,hip=0,knee=0,ankle=0,yaw=0,maxVel=0,treeGap=99;
        double[] p=new double[16],rpm=new double[16],rms=new double[16],work=new double[16],pairs=new double[16];
        for(int i=0;i<=end;i++){
            Frame a=f[max(0,i-1)],c=f[min(end,i+1)],r=f[i];
            V Z=zmp(a,r,c,1/dt),e=Z.sub(z[i]),F=ZERO,M=ZERO;
            V[] forces=new V[r.masses().size()];
            for(int l=0;l<forces.length;l++){
                Mass part=r.masses().get(l);
                V force=a.masses().get(l).c().add(c.masses().get(l).c()).sub(part.c().mul(2)).mul(1/dt/dt).add(EZ.mul(G)).mul(part.m());
                forces[l]=force; F=F.add(force); M=M.add(part.c().cross(force));
            }
            double pressure=F.z*(1+abs(z[i].y))*.5/(footL-2*abs(e.x))/(footW-2*abs(e.y))/1000;
            double yawArm=(M.z-Z.cross(F).z)/F.z;
            if(abs(z[i].y)>.999999)yaw=max(yaw,abs(yawArm));
            // Uniform pressure. Split sole into four quadrants with constant traction
            // tangential to the centroid of each quadrant plus translation.
            double hx=(footL-2*abs(e.x))/4,hy=(footW-2*abs(e.y))/4;
            torsion=max(torsion,hypot(abs(F.x/F.z)+abs(yawArm)*hy/(hx*hx+hy*hy),abs(F.y/F.z)+abs(yawArm)*hx/(hx*hx+hy*hy)));
            normal=min(normal,F.z);err=max(err,e.norm());peak=max(pressure,peak);leg=max(leg,r.leg());arm=max(arm,r.arm());guard=min(guard,r.clearance());
            mu=max(mu,hypot(F.x,F.y)/F.z);
            double vel=(c.hip().x-a.hip().x)/(2*dt);maxVel=max(maxVel,abs(vel));
            for(int s=0;s<2;s++){
                V contact=r.feet()[s].add(e);
                V reaction=F.mul(.5+.5*(s*2-1)*z[i].y);
                for(int j=0;j<3;j++){
                    V o=j==0?r.feet()[s].add(EZ.mul(.5)):r.joints()[5*s+j-1];
                    V t=contact.sub(o).cross(reaction).add(EZ.mul(yawArm*reaction.z));
                    int start=forces.length-(carry?9:8)+4*s;
                    for(int l=start;l<start+4;l++)if(l-start<=j||(l-start==3&&j>=1))
                        t=t.sub(r.masses().get(l).c().sub(o).cross(forces[l]));
                    if(j==2)for(int l=start-4*s-5+3*s;l<start-4*s-3+3*s;l++){
                        Mass drive=r.masses().get(l);if(!drive.id().equals("pitch"))throw new AssertionError();
                        t=t.sub(EX.mul(drive.c().sub(o).cross(forces[l]).x));
                    }
                    legs[s][j]=t.mul(-.001);
                }
                hip=max(hip,legs[s][2].norm());knee=max(knee,legs[s][1].norm());ankle=max(ankle,legs[s][0].norm());
                treeGap=min(treeGap,hypot(r.tree().x-r.joints()[s*5].x,r.tree().y-r.joints()[s*5].y)-.095-.33);
            }
            recordFrame(i,a,r,c,1/dt,carry);
            if(save) export(i,k,(i-pad)*dt,r);
            if(save)trace.printf("%d,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f%n",k,(i-pad)*dt,r.hip().x,r.hip().y,vel,r.feet()[0].x,r.feet()[0].z,r.feet()[1].x,r.feet()[1].z,Z.x,Z.y,pressure,F.z/1000,yawArm,r.tree().x);
        }
        double motorCount=0;
        for(int i=pad;i<=end-pad;i++){
            double positive=0;
            for(int l=0;l<16;l++){
                double v=(q[k][l][i+1]-q[k][l][i-1])/(2*dt);
                double T=tau[k][l][i],kw=T*v;
                p[l]=max(p[l],abs(T));rpm[l]=max(rpm[l],abs(v)*30/PI);rms[l]+=T*T;
                work[l]=max(work[l],abs(kw));positive+=max(0,kw);
            }
            rate=max(rate,positive);
        }
        for(int l=0;l<16;l++){
            double tr=sqrt(rms[l]/(end-2*pad+1));
            double ratio=min(200,3000/max(.001,rpm[l]));
            double count=ceil(max(max(p[l]/(3*.9*ratio),tr/(1.6*.9*ratio)),work[l]/324));
            motorCount+=count;
        }
        motors(k,1,end-1,N);
        int start=0,stop=end;
        double distance=abs(f[end].hip().x-f[0].hip().x);
        while(start<end&&abs(f[start].hip().x-f[0].hip().x)<.01*distance)start++;
        while(stop>0&&abs(f[stop].hip().x-f[end].hip().x)<.01*distance)stop--;
        int first=1,last=end-1;while(first<last&&abs(f[first+1].hip().x-f[first-1].hip().x)<.1*dt)first++;while(last>first&&abs(f[last+1].hip().x-f[last-1].hip().x)<.1*dt)last--;double dx=abs(f[last].hip().x-f[first].hip().x);trip.printf("%d,%d,%.5f,%.5f,%.5f%n",design,k,dx,(last-first)*dt,dx/((last-first)*dt));
        double actual=steps<6?0:abs(f[pad+6*N].hip().x-f[pad+2*N].hip().x)/(4*N*dt);
        report.printf("%.1f,%.0f,%.0f,%d,",kgRobot(),hardware,toolMass,design);report.printf("%d,%.2f,%.2f,%.2f,%.2f,%d,%.5f,%.5f,%.6f,%.4f,%.4f,%.2f,%.3f,%.4f,%.1f,%.1f,%.1f,%.1f,%.3f,%.3f,%.2f,%.0f,%.3f,%.2f,%.4f,%.3f,%d,%.4f,%.4f%n",k,speed,stride,transfer,lift,N,actual,maxVel,err,leg,arm,peak,mu,guard,hip,knee,ankle,rate,yaw,treeGap,normal/1000,motorCount,abs(f[end].hip().x-f[0].hip().x),light,torsion,cWalk,steps,(stop-start)*dt,.98*distance/((stop-start)*dt));report.flush();
    }
    static int design;
    static PrintWriter coords;
    static void export(int i,int k,double t,Frame r){
        coords.printf("%d,%d,%.6f",k,i,t);
        List<V> v=new ArrayList<>(List.of(r.hip(),r.tree(),r.feet()[0],r.feet()[1]));
        v.addAll(Arrays.asList(r.joints()));
        for(int l=0;l<2;l++){
            V u=r.joints()[l*5].sub(r.joints()[l*5+1]).unit();
            V b=r.feet()[l].add(EZ.mul(.5)).sub(r.joints()[l*5]).unit();
            v.add(crank(u,b));v.add(r.masses().get(r.masses().size()-(k==1?9:8)+4*l+3).c());
        }
        for(V x:v)coords.printf(",%.6f,%.6f,%.6f",x.x,x.y,x.z);
        coords.println();
    }
    static double angle(int k,int a,int i){
        return a%8==2?q[k][a-1][i]-q[k][a][i]:q[k][a][i];
    }
    static void motors(int k,int start,int stop,int N){
        double low=0,high=10;
        for(int iteration=0;iteration<27;iteration++){double inertia=iteration<3?new double[]{.5,1,2}[iteration]:(low+high)/2;boolean valid=true;
            double overall=0,brake=0;
            double[] total=new double[stop+1];
            for(int a=0;a<16;a++)if(a%8<3){
                double maxIn=0,maxRpm=0,maxW=0,sq=0,maxJoint=0,maxOut=0,rod=0,minlever=9;
                double stage=a%8==1?2.05:(a%8==2?1.82:1.75); double ratio=97.7*stage;
                for(int i=start;i<=stop;i++){
                    double t=tau[k][a][i];
                    if(a%8==1)t+=tau[k][a+1][i];
                    if(a%8==2){
                        t=-t;
                        double lever=.50*abs(sin(q[k][a][i]+toRadians(35)));
                        minlever=min(minlever,lever);rod=max(rod,abs(t)*1.25/lever);
                    }
                    double w=ratio*(angle(k,a,i+1)-angle(k,a,i-1))/(2*dt);
                    double acc=ratio*(angle(k,a,i+1)-2*angle(k,a,i)+angle(k,a,i-1))/(dt*dt);
                    double f=1250*t/ratio;
                    f*=f*w>=0?1/.87:.87;
                    double M=f+inertia*acc;
                    maxJoint=max(maxJoint,1.25*abs(t));maxOut=max(maxOut,1.25*abs(t)/(stage*.97));
                    maxIn=max(maxIn,abs(M));maxRpm=max(maxRpm,abs(w)*30/PI);if(i>=6*N&&i<10*N)sq+=M*M;
                    double kw=M*w/1000;maxW=max(maxW,abs(kw));total[i]+=kw>0?kw/.92:kw*.92;
                }
                double rms=sqrt(sq/(4*N));
                valid &= maxOut<=220&&maxIn<=3000&&rms<=1600&&maxRpm<=3000&&maxW<=360; if(iteration<3)axes.printf("%d,%d,%d,%s,%.2f,%.3f,%.3f,%.2f,%.2f,%.2f,%.2f,%.3f,%.2f,%b%n",design,k,a/8,names[a%8],inertia,maxJoint,maxOut,maxIn,rms,maxRpm,maxW,a%8==2?minlever:0,rod,maxOut<=220&&maxIn<=3000&&rms<=1600&&maxRpm<=3000&&maxW<=360);
            }
            for(double t:total){overall=max(overall,t);brake=max(brake,-t);}
            if(iteration>=3){if(valid)low=inertia;else high=inertia;}else engine.printf("%d,%d,%.2f,%.3f,%.3f%n",design,k,inertia,overall,brake);
            if(iteration==26)System.out.printf("id=%d carry=%d Jmax=%.5f%n",design,k,low);
        }
    }
    static void scenario(int id,double c,double stride,double speed,int N,double tool,double reserve,boolean save){
        design=id;cWalk=c;toolMass=tool;hardware=reserve;
        for(boolean carry:new boolean[]{false,true})test(carry,speed,stride,id>=9?.07:.10,.12,N,save);
    }
    public static void main(String[] args)throws Exception{
        Locale.setDefault(Locale.ROOT);load(Path.of("base_machine_spec.json"));Files.createDirectories(Path.of("results"));
        aux=700;extra=new double[]{401.75,311.30,951.70,44,76.40,94.60,45.60,56.80};
        footW=1.4;footArea=2*footL*footW;h=16.4;d=.158;m=nominalMass(h,d);comp=.5;light=1;
        trip=csv("trip","id,carry,distance_m,time_s,mean_m_s");
        report=csv("scan","kg,reserve,tool,id,carry,target,step,transfer,lift,N,actual,maxV,error,leg,arm,kPa,mu,guard,hip,knee,ankle,peak_positive_kW,yaw_arm,knee_gap,minF_kN,legacy_count,distance,light,traction,crouch,steps,t_1_99,v_1_99");
        axes=csv("axle","id,carry,side,axis,J,output_design_kNm,GFT_peak_kNm,peak_Nm,rms_Nm,rpm,peak_kW,min_lever,rod_kN,filter");
        engine=csv("bus","id,carry,J,peak_kW,brake_kW");
        trace=csv("trace","carry,t,hipX,hipY,speed,rx,rz,lx,lz,zmpX,zmpY,kPa,Fz_kN,yaw_arm,treeX");
        String head="carry,i,t";
        for(String s:"hip tree footR footL kneeR hipR shoulderR elbowR wristR kneeL hipL shoulderL elbowL wristL crankR toolR crankL toolL".split(" "))for(String d:new String[]{"x","y","z"})head+=","+s+"_"+d;
        coords=csv("poses",head);
        scenario(1,.135,2.2,1.42,80,250,2500,true);
        scenario(2,.135,2.5,1.60,60,250,2500,false);
        scenario(3,.135,2.2,1.42,40,350,2500,false);
        scenario(4,.135,2.2,1.42,40,250,3500,false);
        scenario(5,.135,2.2,1.42,40,250,2500,false);
        scenario(6,.135,2.2,1.42,160,250,2500,false);
        scenario(7,.135,2.5,1.60,160,250,2500,false);
        scenario(8,.135,2.45,1.59,160,250,2500,false);
        coords.close();trace.close();coords=csv("poses9",head);trace=csv("trace9","carry,t,hipX,hipY,speed,rx,rz,lx,lz,zmpX,zmpY,kPa,Fz_kN,yaw_arm,treeX");
        scenario(9,.135,2.5,1.59,160,250,2500,true);
        steps=20;scenario(10,.135,2.5,1.59,160,250,2500,false);trip.close();
        report.close();coords.close();trace.close();axes.close();engine.close();
    }
}
