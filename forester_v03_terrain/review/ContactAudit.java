import java.util.*;

/** Review harness only: exports production solver outputs for independent integration. */
public final class ContactAudit {
    static String vec(double[] x) { return Arrays.toString(x); }
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in).useLocale(Locale.ROOT);
        while (in.hasNextDouble()) {
            double s=in.nextDouble(),n=in.nextDouble(),x=in.nextDouble(),y=in.nextDouble();
            double fx=in.nextDouble(),fy=in.nextDouble(),mz=in.nextDouble();
            var fs=List.of(new ContactFoundation.Foot("right",s,-1,2.4,1.1),
                           new ContactFoundation.Foot("left",-s,1,2.4,1.1));
            var r=ContactFoundation.solve(fs,n,x,y);
            var t=ContactFoundation.tangential(r,fx,fy,mz,.45);
            StringJoiner feet=new StringJoiner(",","[","]");
            for (var f:r.feet()) feet.add("{\"normal_N\":"+f.normalN()+",\"cop_m\":"+
                vec(new double[]{f.copX(),f.copY()})+",\"area_m2\":"+f.activeAreaM2()+"}");
            StringJoiner forces=new StringJoiner(",","[","]");
            for (var f:t.feet()) forces.add(vec(new double[]{f.forceXN(),f.forceYN()}));
            StringJoiner hull=new StringJoiner(",","[","]");
            for(double[] v:r.hullXY()) hull.add(vec(v));
            System.out.println("{\"converged\":"+r.converged()+",\"status\":\""+r.status()+
                "\",\"coefficients\":"+vec(r.pressureCoefficients())+",\"normal_N\":"+r.normalN()+
                ",\"cop_m\":"+vec(new double[]{r.copX(),r.copY()})+",\"peak_Pa\":"+r.peakPressurePa()+
                ",\"area_m2\":"+r.activeAreaM2()+",\"feet\":"+feet+",\"hull\":"+hull+
                ",\"tangent_valid\":"+t.valid()+",\"tangent_within_mu\":"+t.withinFriction()+
                ",\"tangent_mu\":"+t.maxRequiredMu()+",\"tangent_forces\":"+forces+"}");
        }
    }
}
