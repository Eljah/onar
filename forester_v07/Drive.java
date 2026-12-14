import java.io.*;
import java.nio.file.*;
import java.util.*;
import static java.lang.Math.*;

public class Drive extends Motion {
    static V[][] legs=new V[2][3];
    static String[] names={"hip_roll","hip_pitch","knee","ankle_roll","ankle_pitch","shoulder_pitch","shoulder_side","elbow"};
    static int n=400;
    static double[][][] q=new double[2][16][5000],tau=new double[2][16][5000];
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
            set(i,carry,s,5,p+toRadians(50*(cWalk)),-arm[0].y);
            set(i,carry,s,6,asin(upper.y),arm[0].dot(new V(cos(p),0,sin(p))));
            set(i,carry,s,7,bend(upper,low),arm[1].dot(upper.cross(low).unit()));
        }
    }
}
