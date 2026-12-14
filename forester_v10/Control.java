import java.io.*;
import java.util.*;
import static java.lang.Math.*;
class Control {
 static double sat(double a,double b){return max(-b,min(b,a));}
 static double smooth(double x){x=max(0,min(1,x));return x*x*x*(10+x*(-15+6*x));}
 static PrintWriter log,report;
 // Absolute angles in radians. Passive gravity torque linearized about the pivot.
 static void run(int id,double duration,double delay,double gust,double ff){
    double step=.005,body=0,tree=0,vb=0,vt=0,maxB=0,maxT=0,maxR=0,maxD=0,maxC=0,maxA=0,maxW=0,maxError=0;
    double[][] hist=new double[3201][4];
    boolean lost=false;
    for(int j=0;j<hist.length;j++){
       double t=j*step;
       double bank=toRadians(5)*(smooth((t-2)/duration)-smooth((t-9)/duration));
       double load=23778*sin(PI*t/1.55);
       double wind=gust*(smooth((t-5)/.2)-smooth((t-6)/.2));
       double sway=62*sin(PI*t/1.55);
       hist[j]=new double[]{body,vb,tree,vt};
       double[] q=hist[max(0,j-(int)round(delay/step))];
       double u=sat(-115000*q[2]-32000*q[3]-ff*sway,5000);
       double m=sat(-1360000*q[0]-490000*q[1]-ff*load+u,34200);
       double bv=vb, tv=vt;
       vb+=step*(m-u+load+230000*sin(body))/56000;
       vt+=step*(u+wind+sway+1900*sin(tree))/3600;
       body+=step*vb;tree+=step*vt;
       double rate=j==0?0:(bank-toRadians(5)*(smooth((t-step-2)/duration)-smooth((t-step-9)/duration)))/step;
       double rel=body-bank,grip=2*sin(tree-bank);
       // crown displacement about the mean grip, plus conservative lateral torso shift
       double err=abs(4.576*sin(tree))+abs(3.2*sin(body));
       maxError=max(maxError,err);
       maxB=max(maxB,abs(body)); maxT=max(maxT,abs(tree));maxC=max(maxC,abs(m));
       maxR=max(maxR,abs(bv-rate));maxD=max(maxD,abs(grip));maxA=max(maxA,abs(u));maxW=max(maxW,abs(m*(bv-rate)));
       if(j%4==0)log.printf("%d,%.3f,%.5f,%.5f,%.5f,%.5f,%.3f,%.3f,%.1f,%.1f%n",id,t,toDegrees(bank),toDegrees(body),toDegrees(tree),toDegrees(rel),m/1000,u/1000,1000*grip,1000*err);
       if(abs(body)>.25||abs(tree)>.25){lost=true;break;}
    }
    report.printf("%d,%.2f,%.3f,%.0f,%.2f,%.4f,%.4f,%.4f,%.2f,%.2f,%.2f,%.2f,%.2f,%b%n",id,duration,delay,gust,ff,toDegrees(maxB),toDegrees(maxT),maxC/1000,maxA,1000*maxD,toDegrees(maxR),maxW,1000*maxError,lost);
 }
 public static void main(String[] args)throws Exception{
    Locale.setDefault(Locale.ROOT);
    log=new PrintWriter("results/feedback.csv");report=new PrintWriter("results/control.csv");
    log.println("id,t,bank,body,tree,relative,waist_kNm,arms_kNm,delta_mm,drift_mm");
    report.println("id,ramp_s,delay_s,wind_Nm,feedforward,body_deg,tree_deg,waist_kNm,arms_Nm,grip_mm,rate_deg_s,W,drift_mm,diverged");
    run(1,4,.025,0,0);run(2,4,.025,0,.90);run(3,4,.025,1000,.90);run(4,4,.025,3000,.90);run(5,1,.025,1000,.90);run(6,4,.15,1000,.90);
    log.close();report.close();
    try(PrintWriter foot=new PrintWriter("results/foot.csv")){
      foot.println("lift_m,fold_deg,dx,minimum_m,projected_length_m");
      for(double lift:new double[]{.12,.35,.55})for(int angle:new int[]{0,20,35,45})for(double dx:new double[]{0,.2,.4,.6}){
        double gap=10;
        for(int j=0;j<=20000;j++){
          double t=j/20000.,v=min(t,1-t);
          double alpha=toRadians(angle)*smooth(v/.26);
          double z=lift*(lift==.12?pow(4*t*(1-t),3):smooth(v/.28));
          double x=abs(5*smooth(t)-2.5-dx)-.2;
          if(x<=.85+.70*cos(alpha))gap=min(gap,z+max(0,x-.85)*tan(alpha));
        }
        foot.printf("%.2f,%d,%.2f,%.5f,%.4f%n",lift,angle,dx,gap,1.70+1.40*cos(toRadians(angle)));
      }
    }
 }
}
