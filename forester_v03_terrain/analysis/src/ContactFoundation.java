import java.util.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;

/**
 * Equal-compliance, unilateral normal contact of axis-aligned rectangular feet.
 *
 * <p>The common pressure field is p(x,y)=max(0,a+b*x+c*y), in Pa. It is a
 * selected elastic-foundation distribution, NOT a calibrated soil model.
 * solve() accepts the total positive normal force and the required COP.
 * First moment X means integral(x*p dA); first moment Y means integral(y*p dA).
 * For a ground reaction r x (0,0,p), the physical reaction moments are
 * Mx=firstMomentY and My=-firstMomentX. External load moments have opposite signs.
 *
 * <p>Every rectangle is clipped by the positive-pressure half-plane. Convex
 * polygons are triangulated, and the symmetric three-point triangle rule
 * integrates polynomials through degree TWO exactly. Thus force, first moments,
 * Hessian and elastic energy are exact polygonal integrals, not raster estimates.
 * Newton solves the convex potential 0.5*integral(max(q,0)^2)-target.dot(theta)
 * in normalized coordinates. The moving-boundary term is zero because q=0 there.
 * Hull and contact vertices are counter-clockwise, without a repeated first point.
 *
 * <p>Java 17+, no external dependencies. Run this source file with --self-test
 * [optional JSON output path] for independent analytic and numerical checks.
 */
public final class ContactFoundation {
    private ContactFoundation() {}

    public record Foot(String name, double cx, double cy, double length, double width) {
        public Foot {
            if (name == null || !Double.isFinite(cx) || !Double.isFinite(cy)
                    || !Double.isFinite(length) || !Double.isFinite(width)
                    || length <= 0 || width <= 0) {
                throw new IllegalArgumentException("Foot dimensions must be finite and positive");
            }
        }
    }

    public record FootResult(String name, double normalN, double copX, double copY,
                             double activeAreaM2, double peakPressurePa,
                             double minPressurePa, List<double[]> contactPolygonXY) {}

    public record Result(boolean converged, String status, double[] pressureCoefficients,
                         double normalN, double copX, double copY,
                         double peakPressurePa, double minPressurePa, double activeAreaM2,
                         double forceResidualN, double firstMomentXResidualNm,
                         double firstMomentYResidualNm, double relativeResidual,
                         int iterations, List<double[]> hullXY, List<FootResult> feet) {
        public double pressureAt(double x, double y) {
            return Math.max(0, pressureCoefficients[0] + pressureCoefficients[1]*x
                    + pressureCoefficients[2]*y);
        }
    }

    public record TangentialFootResult(String name, double forceXN, double forceYN,
                                       double requiredMu) {}

    public record TangentialResult(boolean valid, boolean withinFriction, String status,
                                   double maxRequiredMu, double forceResidualXN,
                                   double forceResidualYN, double yawResidualNm,
                                   List<TangentialFootResult> feet) {}

    private static final double RESIDUAL_TOL = 2e-11;
    private static final int MAX_ITER = 100;

    private static final class Geometry {
        final List<Foot> feet;
        final List<List<double[]>> normalizedRectangles = new ArrayList<>();
        final List<double[]> hull;
        final double area, x0, y0, sx, sy, jacobianAreaOverTotal;
        Geometry(List<Foot> input) {
            feet = List.copyOf(input);
            double aa=0,xx=0,yy=0;
            List<double[]> corners = new ArrayList<>();
            for (Foot f : feet) {
                double a=f.length*f.width;aa+=a;xx+=a*f.cx;yy+=a*f.cy;
                corners.addAll(rectangle(f));
            }
            area=aa;x0=xx/aa;y0=yy/aa;
            double xs=0,ys=0;
            for (double[] p : corners) { xs=Math.max(xs,Math.abs(p[0]-x0));ys=Math.max(ys,Math.abs(p[1]-y0)); }
            sx=xs;sy=ys;jacobianAreaOverTotal=sx*sy/area;
            hull=convexHull(corners);
            for (Foot f : feet) {
                List<double[]> poly=new ArrayList<>();
                for(double[] p:rectangle(f))poly.add(new double[]{(p[0]-x0)/sx,(p[1]-y0)/sy});
                normalizedRectangles.add(poly);
            }
        }
    }

    private static final class Patch {
        final List<double[]> polygon;
        final double[] first = new double[3];
        double areaNormalized, peakQ, minQ;
        Patch(List<double[]> polygon) {this.polygon=polygon;}
    }

    private static final class Evaluation {
        final double[] f=new double[3];
        final double[][] j=new double[3][3];
        final List<Patch> patches=new ArrayList<>();
        double halfSquareIntegral;
        double potential(double[] theta,double[] target) {
            return halfSquareIntegral-dot(theta,target);
        }
    }

    /** Solve positive normal-force and COP constraints. Invalid results contain no NaN. */
    public static Result solve(List<Foot> feet, double normalN, double copX, double copY) {
        if(feet==null || feet.isEmpty() || feet.stream().anyMatch(Objects::isNull))
            return invalid("INVALID_FEET",feet==null?List.of():feet,List.of(),normalN,copX,copY,0);
        Geometry g=new Geometry(feet);
        if(!Double.isFinite(normalN) || normalN<=0 || !Double.isFinite(copX) || !Double.isFinite(copY))
            return invalid("INVALID_LOAD",feet,g.hull,normalN,copX,copY,0);
        if(!Double.isFinite(g.area) || !Double.isFinite(g.sx) || !Double.isFinite(g.sy) || g.area<=0 || g.sx<=0 || g.sy<=0)
            return invalid("INVALID_GEOMETRY",feet,g.hull,normalN,copX,copY,0);
        for(int i=0;i<feet.size();i++)for(int k=i+1;k<feet.size();k++) {
            Foot a=feet.get(i),b=feet.get(k);
            double ox=Math.min(a.cx+a.length/2,b.cx+b.length/2)-Math.max(a.cx-a.length/2,b.cx-b.length/2);
            double oy=Math.min(a.cy+a.width/2,b.cy+b.width/2)-Math.max(a.cy-a.width/2,b.cy-b.width/2);
            if(ox>1e-12 && oy>1e-12)return invalid("OVERLAPPING_FEET",feet,g.hull,normalN,copX,copY,0);
        }
        double geometricTolerance=1e-10*Math.max(g.sx,g.sy)+1e-12;
        for(int i=0;i<g.hull.size();i++) {
            double[] a=g.hull.get(i),b=g.hull.get((i+1)%g.hull.size());
            double dx=b[0]-a[0],dy=b[1]-a[1];
            double distance=(dx*(copY-a[1])-dy*(copX-a[0]))/Math.hypot(dx,dy);
            if(distance<=geometricTolerance)
                return invalid(distance< -geometricTolerance?"COP_OUTSIDE_HULL":"COP_ON_NUMERICAL_HULL_BOUNDARY",feet,g.hull,normalN,copX,copY,0);
        }
        double[] target={1,(copX-g.x0)/g.sx,(copY-g.y0)/g.sy};
        Evaluation full=evaluate(g,new double[]{1,0,0});
        double[] theta=linearSolve(full.j,target);
        if(theta==null)return invalid("SINGULAR_FULL_CONTACT",feet,g.hull,normalN,copX,copY,0);
        Evaluation current=evaluate(g,theta);
        for(int iter=0;iter<=MAX_ITER;iter++) {
            double[] residual=subtract(current.f,target);
            double error=maxAbs(residual);
            if(!Double.isFinite(error))return invalid("NONFINITE_ITERATE",feet,g.hull,normalN,copX,copY,iter);
            if(error<=RESIDUAL_TOL)return result(g,theta,current,normalN,copX,copY,error,iter);
            if(iter==MAX_ITER)break;
            double[] step=linearSolve(current.j,negate(residual));
            // A nearly vanishing patch may make the active Hessian ill-conditioned.
            // The full-contact Gram matrix remains positive definite and gives a
            // conservative descent fallback; non-convergence is explicitly invalid.
            if(step==null || !allFinite(step) || dot(residual,step)>=0)
                step=linearSolve(full.j,negate(residual));
            if(step==null || !allFinite(step) || dot(residual,step)>=0)
                return invalid("SINGULAR_ACTIVE_CONTACT",feet,g.hull,normalN,copX,copY,iter);
            double phi=current.potential(theta,target),slope=dot(residual,step);
            boolean accepted=false;
            for(int ls=0;ls<55;ls++) {
                double scale=Math.scalb(1.0,-ls);
                double[] trialTheta={theta[0]+scale*step[0],theta[1]+scale*step[1],theta[2]+scale*step[2]};
                if(!allFinite(trialTheta) || maxAbs(trialTheta)>1e20)continue;
                Evaluation trial=evaluate(g,trialTheta);
                double trialPhi=trial.potential(trialTheta,target);
                double trialError=maxAbs(subtract(trial.f,target));
                double roundoff=2e-14*(1+Math.abs(phi));
                if(Double.isFinite(trialPhi) && Double.isFinite(trialError)
                        && (trialPhi<=phi+1e-4*scale*slope+roundoff
                            || trialError<error*(1-1e-4*scale))) {
                    theta=trialTheta;current=trial;accepted=true;break;
                }
            }
            if(!accepted)return invalid("LINE_SEARCH_FAILED",feet,g.hull,normalN,copX,copY,iter);
        }
        return invalid("ITERATION_LIMIT",feet,g.hull,normalN,copX,copY,MAX_ITER);
    }

    private static Evaluation evaluate(Geometry g,double[] theta) {
        Evaluation e=new Evaluation();
        for(List<double[]> rectangle:g.normalizedRectangles) {
            Patch patch=new Patch(clip(rectangle,theta));e.patches.add(patch);
            patch.minQ=Double.MAX_VALUE;patch.peakQ=0;
            for(double[] p:rectangle) {double q=Math.max(0,value(theta,p));patch.minQ=Math.min(patch.minQ,q);patch.peakQ=Math.max(patch.peakQ,q);}
            if(patch.polygon.size()<3)continue;
            double[] v0=patch.polygon.get(0);
            for(int i=1;i+1<patch.polygon.size();i++) {
                double[] v1=patch.polygon.get(i),v2=patch.polygon.get(i+1);
                double area=.5*((v1[0]-v0[0])*(v2[1]-v0[1])-(v1[1]-v0[1])*(v2[0]-v0[0]));
                if(area<=1e-24)continue;
                patch.areaNormalized+=area;
                double weight=area*g.jacobianAreaOverTotal/3;
                for(int k=0;k<3;k++) {
                    // (2/3,1/6,1/6) and its permutations: exact through degree 2.
                    double a=k==0?2.0/3:1.0/6,b=k==1?2.0/3:1.0/6,c=k==2?2.0/3:1.0/6;
                    double x=a*v0[0]+b*v1[0]+c*v2[0],y=a*v0[1]+b*v1[1]+c*v2[1];
                    double[] basis={1,x,y};
                    double q=Math.max(0,theta[0]+theta[1]*x+theta[2]*y);
                    e.halfSquareIntegral+=.5*weight*q*q;
                    for(int r=0;r<3;r++) {
                        double f=weight*q*basis[r];e.f[r]+=f;patch.first[r]+=f;
                        for(int s=0;s<3;s++)e.j[r][s]+=weight*basis[r]*basis[s];
                    }
                }
            }
        }
        return e;
    }

    private static Result result(Geometry g,double[] theta,Evaluation e,double normalN,
                                 double desiredX,double desiredY,double error,int iter) {
        double p0=normalN/g.area;
        double[] coefficients={p0*(theta[0]-theta[1]*g.x0/g.sx-theta[2]*g.y0/g.sy),p0*theta[1]/g.sx,p0*theta[2]/g.sy};
        if(!allFinite(coefficients))return invalid("NONFINITE_COEFFICIENTS",g.feet,g.hull,normalN,desiredX,desiredY,iter);
        List<FootResult> out=new ArrayList<>();double peak=0,min=Double.MAX_VALUE,area=0;
        for(int i=0;i<g.feet.size();i++) {
            Foot f=g.feet.get(i);Patch p=e.patches.get(i);
            double ni=Math.max(0,normalN*p.first[0]);
            double xx=ni>0?g.x0+g.sx*p.first[1]/p.first[0]:f.cx;
            double yy=ni>0?g.y0+g.sy*p.first[2]/p.first[0]:f.cy;
            double ar=p.areaNormalized*g.sx*g.sy;
            List<double[]> poly=new ArrayList<>();
            for(double[] v:p.polygon)poly.add(new double[]{g.x0+g.sx*v[0],g.y0+g.sy*v[1]});
            double pp=p0*p.peakQ,pm=p0*p.minQ;
            if(!Double.isFinite(ni)||!Double.isFinite(xx)||!Double.isFinite(yy)||!Double.isFinite(pp))
                return invalid("NONFINITE_PATCH",g.feet,g.hull,normalN,desiredX,desiredY,iter);
            out.add(new FootResult(f.name,ni,xx,yy,ar,pp,pm,List.copyOf(poly)));
            peak=Math.max(peak,pp);min=Math.min(min,pm);area+=ar;
        }
        double n=normalN*e.f[0];
        double ix=normalN*(g.x0*e.f[0]+g.sx*e.f[1]),iy=normalN*(g.y0*e.f[0]+g.sy*e.f[2]);
        String status=area>=g.area*(1-1e-10)?"FULL_CONTACT":"PARTIAL_CONTACT";
        return new Result(true,status,coefficients,n,ix/n,iy/n,peak,min,area,n-normalN,
                ix-normalN*desiredX,iy-normalN*desiredY,error,iter,g.hull,List.copyOf(out));
    }

    private static Result invalid(String status,List<Foot> feet,List<double[]> hull,
                                  double normalN,double copX,double copY,int iter) {
        List<FootResult> fs=new ArrayList<>();
        for(Foot f:feet)if(f!=null)fs.add(new FootResult(f.name,0,f.cx,f.cy,0,0,0,List.of()));
        double n=Double.isFinite(normalN)?normalN:0;
        double ix=Double.isFinite(n*copX)?n*copX:0,iy=Double.isFinite(n*copY)?n*copY:0;
        return new Result(false,status,new double[]{0,0,0},0,0,0,0,0,0,-n,-ix,-iy,1,iter,hull,List.copyOf(fs));
    }

    /**
     * A sufficient selected traction law, not friction-cone feasibility optimization.
     * The base force is proportional to Ni. Residual yaw is balanced by the minimum-
     * magnitude equal/opposite pair perpendicular to the COP separation. Local
     * torsional traction inside each footprint is omitted. A failure here does NOT
     * prove that every other tangential distribution is impossible.
     */
    public static TangentialResult tangential(Result normal,double forceXN,double forceYN,
                                              double yawMomentNm,double availableMu) {
        if(normal==null || !normal.converged || normal.feet.isEmpty() || normal.feet.size()>2
                || !allFinite(new double[]{forceXN,forceYN,yawMomentNm,availableMu}) || availableMu<0)
            return new TangentialResult(false,false,"INVALID_NORMAL_OR_INPUT",0,0,0,0,List.of());
        int count=normal.feet.size();double n=normal.feet.stream().mapToDouble(FootResult::normalN).sum();
        if(n<=0)return new TangentialResult(false,false,"NO_POSITIVE_NORMAL_FORCE",0,-forceXN,-forceYN,-yawMomentNm,List.of());
        double[] tx=new double[count],ty=new double[count];double baseYaw=0;
        for(int i=0;i<count;i++) {
            FootResult f=normal.feet.get(i);tx[i]=f.normalN/n*forceXN;ty[i]=f.normalN/n*forceYN;
            baseYaw+=f.copX*ty[i]-f.copY*tx[i];
        }
        double delta=yawMomentNm-baseYaw;
        double tolerance=1e-9*(1+Math.abs(yawMomentNm)+Math.abs(baseYaw));
        String status="PROPORTIONAL_FORCE_PLUS_TRANSVERSE_COUPLE";boolean valid=true;
        boolean twoLoaded=count==2 && normal.feet.get(0).normalN>n*1e-12 && normal.feet.get(1).normalN>n*1e-12;
        if(twoLoaded) {
            FootResult a=normal.feet.get(0),b=normal.feet.get(1);
            double dx=a.copX-b.copX,dy=a.copY-b.copY,d2=dx*dx+dy*dy;
            if(d2<=1e-20) {valid=Math.abs(delta)<=tolerance;status=valid?"COINCIDENT_COP_NO_EXTRA_YAW":"COINCIDENT_COP_CANNOT_BALANCE_YAW";}
            else {double px=-dy*delta/d2,py=dx*delta/d2;tx[0]+=px;ty[0]+=py;tx[1]-=px;ty[1]-=py;}
        } else {
            valid=Math.abs(delta)<=tolerance;
            status=valid?"SINGLE_LOADED_PATCH_NO_EXTRA_YAW":"SINGLE_PATCH_CANNOT_BALANCE_YAW_UNDER_SELECTED_LAW";
        }
        List<TangentialFootResult> fs=new ArrayList<>();double maxMu=0,sumX=0,sumY=0,sumYaw=0;
        for(int i=0;i<count;i++) {
            FootResult f=normal.feet.get(i);double force=Math.hypot(tx[i],ty[i]);
            double mu=f.normalN>0?force/f.normalN:force<1e-12?0:Double.MAX_VALUE;
            if(!Double.isFinite(mu)){mu=Double.MAX_VALUE;valid=false;}
            fs.add(new TangentialFootResult(f.name,tx[i],ty[i],mu));maxMu=Math.max(maxMu,mu);
            sumX+=tx[i];sumY+=ty[i];sumYaw+=f.copX*ty[i]-f.copY*tx[i];
        }
        return new TangentialResult(valid,valid&&maxMu<=availableMu+1e-12,status,maxMu,
                sumX-forceXN,sumY-forceYN,sumYaw-yawMomentNm,List.copyOf(fs));
    }

    public static List<double[]> supportHull(List<Foot> feet) {
        List<double[]> vertices=new ArrayList<>();for(Foot f:feet)vertices.addAll(rectangle(f));return convexHull(vertices);
    }

    private static List<double[]> rectangle(Foot f) {
        return List.of(new double[]{f.cx-f.length/2,f.cy-f.width/2},new double[]{f.cx+f.length/2,f.cy-f.width/2},
                new double[]{f.cx+f.length/2,f.cy+f.width/2},new double[]{f.cx-f.length/2,f.cy+f.width/2});
    }
    private static List<double[]> clip(List<double[]> poly,double[] theta) {
        List<double[]> out=new ArrayList<>();
        if(poly.isEmpty())return out;
        double[] prev=poly.get(poly.size()-1);double vp=value(theta,prev);boolean ip=vp>=0;
        for(double[] cur:poly) {
            double vc=value(theta,cur);boolean ic=vc>=0;
            if(ip!=ic) {
                double t=vp/(vp-vc);t=Math.max(0,Math.min(1,t));
                addDistinct(out,new double[]{prev[0]+t*(cur[0]-prev[0]),prev[1]+t*(cur[1]-prev[1])});
            }
            if(ic)addDistinct(out,new double[]{cur[0],cur[1]});
            prev=cur;vp=vc;ip=ic;
        }
        if(out.size()>1&&distanceSquared(out.get(0),out.get(out.size()-1))<1e-28)out.remove(out.size()-1);
        return out;
    }
    private static void addDistinct(List<double[]> list,double[] p) {
        if(list.isEmpty()||distanceSquared(list.get(list.size()-1),p)>1e-28)list.add(p);
    }
    private static List<double[]> convexHull(List<double[]> input) {
        List<double[]> p=new ArrayList<>();for(double[] v:input)p.add(v.clone());
        p.sort(Comparator.<double[]>comparingDouble(v->v[0]).thenComparingDouble(v->v[1]));
        List<double[]> unique=new ArrayList<>();for(double[] v:p)if(unique.isEmpty()||distanceSquared(v,unique.get(unique.size()-1))>1e-28)unique.add(v);
        if(unique.size()<3)return List.copyOf(unique);
        List<double[]> h=new ArrayList<>();
        for(double[] v:unique){while(h.size()>=2&&cross(h.get(h.size()-2),h.get(h.size()-1),v)<=0)h.remove(h.size()-1);h.add(v);}
        int lower=h.size();
        for(int i=unique.size()-2;i>=0;i--){double[] v=unique.get(i);while(h.size()>lower&&cross(h.get(h.size()-2),h.get(h.size()-1),v)<=0)h.remove(h.size()-1);h.add(v);}
        h.remove(h.size()-1);return List.copyOf(h);
    }
    private static double[] linearSolve(double[][] matrix,double[] rhs) {
        double[][] a=new double[3][4];double max=0;
        for(int i=0;i<3;i++){for(int j=0;j<3;j++){a[i][j]=matrix[i][j];max=Math.max(max,Math.abs(a[i][j]));}a[i][3]=rhs[i];}
        if(!Double.isFinite(max)||max<=0)return null;
        for(int k=0;k<3;k++){
            int pivot=k;for(int i=k+1;i<3;i++)if(Math.abs(a[i][k])>Math.abs(a[pivot][k]))pivot=i;
            if(Math.abs(a[pivot][k])<1e-15*max)return null;
            double[] row=a[k];a[k]=a[pivot];a[pivot]=row;
            for(int i=k+1;i<3;i++){double q=a[i][k]/a[k][k];for(int j=k;j<4;j++)a[i][j]-=q*a[k][j];}
        }
        double[] x=new double[3];
        for(int i=2;i>=0;i--){double v=a[i][3];for(int j=i+1;j<3;j++)v-=a[i][j]*x[j];x[i]=v/a[i][i];}
        return allFinite(x)?x:null;
    }
    private static double value(double[] a,double[] p){return a[0]+a[1]*p[0]+a[2]*p[1];}
    private static double cross(double[] a,double[] b,double[] c){return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);}
    private static double distanceSquared(double[] a,double[] b){double x=a[0]-b[0],y=a[1]-b[1];return x*x+y*y;}
    private static double dot(double[] a,double[] b){double s=0;for(int i=0;i<a.length;i++)s+=a[i]*b[i];return s;}
    private static double maxAbs(double[] a){double m=0;for(double v:a)m=Math.max(m,Math.abs(v));return m;}
    private static boolean allFinite(double[] a){for(double v:a)if(!Double.isFinite(v))return false;return true;}
    private static double[] subtract(double[] a,double[] b){return new double[]{a[0]-b[0],a[1]-b[1],a[2]-b[2]};}
    private static double[] negate(double[] a){return new double[]{-a[0],-a[1],-a[2]};}

    // ------------------- Standalone, independently checkable examples -------------------
    private static List<Foot> standardFeet(double s){return List.of(new Foot("right",s,-1,2.4,1.1),new Foot("left",-s,1,2.4,1.1));}
    private static void require(boolean condition,String message){if(!condition)throw new AssertionError(message);}
    private static void close(double actual,double expected,double tolerance,String name){require(Math.abs(actual-expected)<=tolerance,name+": "+actual+" vs "+expected);}
    private static double[] midpointGrid(List<Foot> feet,Result result,int nx,int ny){
        double[] sums=new double[3];
        for(Foot f:feet){double da=f.length*f.width/(nx*ny);for(int i=0;i<nx;i++)for(int j=0;j<ny;j++){
            double x=f.cx-f.length/2+(i+.5)*f.length/nx,y=f.cy-f.width/2+(j+.5)*f.width/ny;
            double force=result.pressureAt(x,y)*da;sums[0]+=force;sums[1]+=x*force;sums[2]+=y*force;
        }}return sums;
    }
    private static Map<String,Object> summary(Result r){Map<String,Object> m=new LinkedHashMap<>();m.put("converged",r.converged);m.put("status",r.status);m.put("peak_pressure_kPa",r.peakPressurePa/1000);m.put("active_area_m2",r.activeAreaM2);m.put("force_residual_N",r.forceResidualN);m.put("first_moment_x_residual_Nm",r.firstMomentXResidualNm);m.put("first_moment_y_residual_Nm",r.firstMomentYResidualNm);m.put("iterations",r.iterations);return m;}
    public static Map<String,Object> selfChecks(){
        Map<String,Object> report=new LinkedHashMap<>();double n=20000*9.81;List<Foot> feet=standardFeet(0);
        Result centered=solve(feet,n,0,0);require(centered.converged,"Centered converges");
        close(centered.peakPressurePa,n/5.28,1e-6,"Centered uniform pressure");close(centered.activeAreaM2,5.28,1e-12,"Full area");
        close(centered.feet.get(0).normalN,n/2,1e-6,"Centered foot reaction");report.put("centered_20000kg",summary(centered));
        Result triangular=solve(feet,n,.8,0);require(triangular.converged,"Triangular converges");
        close(triangular.peakPressurePa,n/(1.1*1.2),2e-4,"Analytic triangular pressure");
        close(triangular.activeAreaM2,2*1.1*1.2,1e-7,"Analytic triangular contact length");
        close(triangular.copX,.8,1e-10,"Analytic triangular COP");report.put("analytic_partial_longitudinal",summary(triangular));
        List<Foot> stagger=standardFeet(.4);Result diagonal=solve(stagger,n,.6,.45);require(diagonal.converged,"Diagonal partial converges");
        require(diagonal.activeAreaM2<5.28,"Diagonal contact is partial");
        double[] grid=midpointGrid(stagger,diagonal,800,440);
        double gridForceError=Math.abs(grid[0]-n)/n,gridMomentError=Math.max(Math.abs(grid[1]-n*.6),Math.abs(grid[2]-n*.45))/n;
        require(gridForceError<2e-5&&gridMomentError<2e-5,"Independent midpoint integration agrees");
        Map<String,Object> dm=summary(diagonal);dm.put("independent_grid_force_relative_error",gridForceError);dm.put("independent_grid_moment_error_per_N_m",gridMomentError);report.put("diagonal_partial_grid_crosscheck",dm);
        for(String axis:List.of("X","Y")){
            List<Foot> reflected=new ArrayList<>();for(Foot f:stagger)reflected.add(new Foot(f.name,axis.equals("X")?-f.cx:f.cx,axis.equals("Y")?-f.cy:f.cy,f.length,f.width));
            Result mirror=solve(reflected,n,axis.equals("X")?-.6:.6,axis.equals("Y")?-.45:.45);require(mirror.converged,"Reflection converges");
            close(mirror.peakPressurePa,diagonal.peakPressurePa,2e-4,"Reflection pressure "+axis);close(mirror.activeAreaM2,diagonal.activeAreaM2,1e-8,"Reflection area "+axis);
            for(int i=0;i<2;i++)close(mirror.feet.get(i).normalN,diagonal.feet.get(i).normalN,2e-4,"Reflection normal "+axis);
        }
        report.put("reflection_X_Y",Map.of("passed",true));
        Result outside=solve(feet,n,1.21,0),boundary=solve(feet,n,1.2,0);
        require(!outside.converged&&!boundary.converged,"Out-of-hull and boundary must reject");
        report.put("outside_and_boundary",Map.of("outside_status",outside.status,"boundary_status",boundary.status,"no_nan",allFinite(outside.pressureCoefficients)&&allFinite(boundary.pressureCoefficients)));
        Result full=solve(feet,n,.1,.2);require(full.converged,"2D full contact converges");
        double oldOneDimensional=n/5.28*(1+.2)*(1+6*.1/2.4);
        report.put("comparison_with_previous_1D_assumption",Map.of("same_N_cop",List.of(n,.1,.2),"foundation_peak_kPa",full.peakPressurePa/1000,"previous_1D_peak_kPa",oldOneDimensional/1000,"interpretation","Different pressure assumptions; disagreement is not evidence of field accuracy"));
        Result tractionNormal=solve(standardFeet(.3),n,.25,.2);
        TangentialResult tr=tangential(tractionNormal,25000,-12000,30000,.45);require(tr.valid,"Traction balance valid");
        close(tr.forceResidualXN,0,1e-8,"Tangential force X");close(tr.forceResidualYN,0,1e-8,"Tangential force Y");close(tr.yawResidualNm,0,1e-7,"Yaw balance");
        report.put("tangential_force_and_yaw",Map.of("valid",tr.valid,"within_mu_045",tr.withinFriction,"selected_law_required_mu",tr.maxRequiredMu,"yaw_residual_Nm",tr.yawResidualNm,"force_residuals_N",List.of(tr.forceResidualXN,tr.forceResidualYN)));
        Result single=solve(List.of(new Foot("single",0,0,2.4,1.1)),n,.1,.1);
        TangentialResult noExtra=tangential(single,1000,500,-50,.45),extra=tangential(single,1000,500,1000,.45);
        require(noExtra.valid&&!extra.valid,"Single patch must distinguish residual yaw");
        report.put("single_contact_yaw",Map.of("balanced_status",noExtra.status,"unbalanced_status",extra.status));
        double worstForce=0,worstMoment=0;int count=0;
        for(double s:new double[]{-.6,0,.6})for(double x:new double[]{-.8,-.4,0,.4,.8})for(double y:new double[]{-.8,-.4,0,.4,.8}){
            Result r=solve(standardFeet(s),n,x,y);if(!r.converged)continue;
            double force=r.feet.stream().mapToDouble(FootResult::normalN).sum(),ix=0,iy=0;
            for(FootResult f:r.feet){require(f.normalN>=0&&f.activeAreaM2>=0,"No negative contact");ix+=f.normalN*f.copX;iy+=f.normalN*f.copY;}
            worstForce=Math.max(worstForce,Math.abs(force-n));worstMoment=Math.max(worstMoment,Math.max(Math.abs(ix-n*x),Math.abs(iy-n*y)));count++;
        }
        require(count>=65,"Conservation sweep has adequate interior cases");require(worstForce<1e-3&&worstMoment<1e-3,"Force and first moment equilibrium");
        report.put("equilibrium_sweep",Map.of("converged_cases",count,"maximum_force_residual_N",worstForce,"maximum_first_moment_residual_Nm",worstMoment));
        report.put("all_checks_passed",true);report.put("model_limit","Equal linear normal compliance, unilateral contact, rigid coplanar feet; no soil yield, terrain microgeometry, calibrated stiffness or local torsional friction.");return report;
    }
    private static String json(Object value){
        if(value==null)return "null";
        if(value instanceof String s)return "\""+s.replace("\\","\\\\").replace("\"","\\\"").replace("\n","\\n")+"\"";
        if(value instanceof Number||value instanceof Boolean)return value.toString();
        if(value instanceof Map<?,?> m){StringJoiner j=new StringJoiner(",","{","}");for(var e:m.entrySet())j.add(json(e.getKey().toString())+":"+json(e.getValue()));return j.toString();}
        if(value instanceof Iterable<?> it){StringJoiner j=new StringJoiner(",","[","]");for(Object v:it)j.add(json(v));return j.toString();}
        throw new IllegalArgumentException("Unsupported JSON value "+value.getClass());
    }
    public static void main(String[] args) throws Exception {
        if(args.length==0||!args[0].equals("--self-test")){System.out.println("Use ContactFoundation.solve(feet,normalN,copX,copY), or run --self-test [output.json]");return;}
        String out=json(selfChecks());if(args.length>1){Path p=Path.of(args[1]);if(p.getParent()!=null)Files.createDirectories(p.getParent());Files.writeString(p,out+"\n",StandardCharsets.UTF_8);}System.out.println(out);
    }
}
