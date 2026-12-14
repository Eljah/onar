import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.io.*;

/**
 * v03 terrain continuation of the frozen v02 machine model.
 * The inherited class is copied, not modified, from v02. This class replaces
 * stance, physical tree orientation, saw mounting reference and contact model.
 * All coordinates below are in the terrain frame; ground is Z=0.
 */
public class TerrainAnalysis extends ForesterAnalysis {
    record Posture(double floor,double shift,double stagger) {
        String id(){return String.format(Locale.ROOT,"c%.3f_x%+.2f_s%+.2f",floor,shift,stagger);}
    }
    record Scenario(String id,double height,double dbh,double mass,double slope,String slopeAxis,boolean physicalVertical) {}
    record Wp(String key,String label,String phase,V mid,V axis,double handShare,double fraction,double retract) {}
    record TP(Pose pose,double fraction,boolean idealUnload) {}
    static Map<String,Object> terrain,search,massSearch;
    static String terrainHash;
    static Scenario active;
    static Posture currentPosture;
    static V initialHip;
    static V[] initialAnkles=new V[2],initialFeet=new V[2],initialShinDirections=new V[2];
    static final double CUTTER_HALF_THICKNESS=.018; // v02 CAD steel-disc envelope
    static double maxNewContactForceResidual,maxNewContactMomentResidual,maxHeadShiftResidual,maxCaptureCGMomentDifference,maxCaptureCGPressureDifference;
    static long contactSolves,evaluatedLoads,evaluatedCandidates;
    static List<Object> candidateLog=new ArrayList<>();
    static Path outputDirectory;

    static V up(){return active.physicalVertical?gravity(environment("gravity",ZERO,ZERO)).mul(-1/G):EZ;}
    static Env environment(String name,V force,V point){return new Env(name,active.slope,active.slopeAxis,force,point);}
    static V terrainHeadCenter(double c){return body(vec(geom.get("neck_base_offset")),c).add(up().mul(val(geom,"head_center_above_neck")));}
    static V slerp(V a,V b,double fraction){
        double angle=Math.acos(Math.max(-1,Math.min(1,a.dot(b))));
        if(angle<1e-12)return a;
        return a.mul(Math.sin((1-fraction)*angle)/Math.sin(angle)).add(b.mul(Math.sin(fraction*angle)/Math.sin(angle))).unit();
    }
    static void setPosture(Posture p){
        currentPosture=p;
        geom.put("hip_neutral",initialHip.add(new V(p.shift,0,0)).out());
        geom.put("ankles",List.of(initialAnkles[0].add(new V(p.stagger,0,0)).out(),initialAnkles[1].add(new V(-p.stagger,0,0)).out()));
        geom.put("feet_centers",List.of(initialFeet[0].add(new V(p.stagger,0,0)).out(),initialFeet[1].add(new V(-p.stagger,0,0)).out()));
    }
    static List<ContactFoundation.Foot> feet(){
        List<ContactFoundation.Foot>r=new ArrayList<>();
        for(int i=0;i<2;i++){V f=vec(arr(geom.get("feet_centers")).get(i));r.add(new ContactFoundation.Foot(i==0?"right":"left",f.x,f.y,footL,footW));}
        return r;
    }
    static List<Saw> physicalSaws(Pose p,int deployed){
        List<Saw>r=new ArrayList<>();V normal=up(),e=EX.sub(normal.mul(EX.dot(normal))).unit();
        V butt=vec(obj(terrain.get("slopes")).get("initial_butt_m"));
        for(int i=0;i<sawInput.size();i++){
            Map<String,Object>s=obj(sawInput.get(i));int side=((String)s.get("side")).equals("right")?0:1;V center,axis;
            if(i==deployed){double q=(val(s,"radius")+val(s,"hub_radius"))/2;center=butt.sub(e.mul(q));axis=normal;}
            else {IK l=p.legs[side];V to=l.middle().sub(l.distal());V offset=vec(s.get("stowed_center")).sub(initialAnkles[side]);center=l.distal().add(rotateBetween(offset,initialShinDirections[side],to));axis=rotateBetween(vec(s.get("stowed_axis")),initialShinDirections[side],to).unit();}
            r.add(new Saw((String)s.get("name"),(String)s.get("side"),center,axis,i==deployed,val(s,"radius"),val(s,"hub_radius"),val(massInput,(String)s.get("mass_key"))));
        }return r;
    }
    static List<Mass> terrainMasses(Pose p){
        List<Mass>m=new ArrayList<>();
        for(Mass b:masses(p,"C"))m.add(b.id().equals("sensor_head")?new Mass(b.id(),b.m(),terrainHeadCenter(p.c)):b);
        return m;
    }
    static boolean reachAt(double c,V mid,V u,double spacing){
        for(int i=0;i<2;i++){
            V w=mid.add(u.mul((i==0?-1:1)*spacing/2));IK a=arm(c,i,w),l=leg(c,i);
            if(!a.reachable()||a.reach()>(L1+L2)*reachMargin+1e-10||!l.reachable())return false;
        }return true;
    }
    static double minimumCrouch(V mid,V u,double spacing,double floor){
        if(reachAt(floor,mid,u,spacing))return floor;
        double prev=floor;
        for(double c=floor+.001;c<=1.000001;c+=.001){double hi=Math.min(1,c);if(reachAt(hi,mid,u,spacing)){double lo=prev;for(int j=0;j<30;j++){double a=(lo+hi)/2;if(reachAt(a,mid,u,spacing))hi=a;else lo=a;}return hi;}prev=hi;}
        return 1;
    }
    static List<TP> trajectory(Posture posture,boolean full){
        setPosture(posture);GripPlan gp=grips(active.height,active.dbh);V upward=up(),butt=vec(obj(terrain.get("slopes")).get("initial_butt_m"));
        V middle=butt.add(upward.mul(gp.mean()));double gamma=Math.toDegrees(Math.acos(Math.max(-1,Math.min(1,upward.dot(EY)))));
        List<Wp>w=new ArrayList<>();TreeSet<Double>fractions=new TreeSet<>(List.of(0.0,.5,1.0));
        if(full){int count=(int)Math.ceil(gamma/3);for(int j=0;j<=count;j++)fractions.add(j/(double)count);}
        for(double f:fractions){String key=f==0?"capture":f==.5?"tilt45":f==1?"horizontal":"rotate_"+String.format(Locale.ROOT,"%.5f",f);
            w.add(new Wp(key,f==.5?"Середина поворота от вертикали":"Поворот дерева","rotation",middle,slerp(upward,EY,f),1,f,-1));
            if(f==0&&full)for(int j=1;j<=5;j++)w.add(new Wp("retract_"+j,"Уборка пилы","saw_retraction",middle,upward,1,0,j/5.0));
        }
        double rc=val(geom,"crown_radius_fraction")*active.height,sa=val(geom,"crown_base_fraction")*active.height,rb=.5*val(tm,"cut_to_dbh_ratio")*active.dbh;
        int lowerCount=full?Math.max(1,(int)Math.ceil((middle.z-rc)/.1)):1;
        for(int j=1;j<=lowerCount;j++){double z=middle.z+(rc-middle.z)*j/lowerCount;w.add(new Wp(j==lowerCount?"crown_contact":"lower_"+j,"Снижение до кроны","lowering",new V(middle.x,middle.y,z),EY,1,1,-1));}
        double target=Math.atan2(sa,rc-rb),yc=middle.y+sa-gp.mean();int turns=full?12:1;
        for(int j=1;j<=turns;j++){double angle=Math.PI/2+(target-Math.PI/2)*j/turns;V mid=new V(middle.x,yc-(sa-gp.mean())*Math.sin(angle)-rc*Math.cos(angle),rc*Math.sin(angle)+(gp.mean()-sa)*Math.cos(angle));V u=new V(0,Math.sin(angle),Math.cos(angle));w.add(new Wp(j==turns?"placement":"contact_tilt_"+j,"Касание комля при сохранённой кроне","contact_geometry",mid,u,1,1,-1));}
        Wp last=w.get(w.size()-1);
        // This only illustrates an unloaded machine; tree release on a slope is not solved.
        w.add(new Wp("release","Идеальная разгрузка машины: отпускание дерева не подтверждено","ideal_unload",last.mid,last.axis,0,1,-1));
        List<TP>r=new ArrayList<>();double c=posture.floor;
        for(Wp a:w){
            c=minimumCrouch(a.mid,a.axis,gp.spacing(),c);double theta=Math.toDegrees(Math.acos(Math.max(-1,Math.min(1,a.axis.z))));
            int selected=a.key.equals("capture")?cutSaw(active.dbh):-1;
            Pose p=new Pose(a.key,a.label,a.phase,active.height,active.dbh,theta,a.mid,c,selected);
            p.u=a.axis;
            p.butt=p.mid.sub(p.u.mul(p.mean));p.handShare=a.handShare;p.held=a.handShare>0;
            for(int i=0;i<2;i++)p.arms[i]=arm(c,i,p.mid.add(p.u.mul((i==0?p.s1:p.s2)-p.mean)));
            p.saws=physicalSaws(p,selected);
            if(a.retract>=0){int index=cutSaw(active.dbh);if(index>=0){List<Saw>dep=physicalSaws(p,index),stow=physicalSaws(p,-1),mix=new ArrayList<>(stow);Saw b=dep.get(index),d=stow.get(index);double t=a.retract;mix.set(index,new Saw(b.name(),b.side(),b.center().mul(1-t).add(d.center().mul(t)),b.axis().mul(1-t).add(d.axis().mul(t)).unit(),t<1,b.radius(),b.hub(),b.mass()));p.saws=mix;}}
            r.add(new TP(p,a.fraction,a.handShare==0));
        }return r;
    }
    static List<Object> points(List<double[]>p){List<Object>r=new ArrayList<>();for(double[]v:p)r.add(List.of(v[0],v[1]));return r;}
    static Map<String,Object> foundationContact(List<Force>loads){
        V force=ZERO,moment=ZERO;for(Force f:loads){force=force.add(f.f());moment=moment.add(f.p().cross(f.f()));}
        double n=-force.z,x=moment.y/n,y=-moment.x/n;ContactFoundation.Result result=ContactFoundation.solve(feet(),n,x,y);contactSolves++;
        List<Object>detail=new ArrayList<>();double maximumMu=0,minimumNormal=Double.POSITIVE_INFINITY;V reactionSum=ZERO,reactionMoment=ZERO;
        boolean valid=result.converged()&&result.feet().size()==2;double[] tx=new double[2],ty=new double[2];
        if(valid){
            var r=result.feet().get(0);var l=result.feet().get(1);double hr=-force.x,hy=-force.y,w=r.normalN()/n;
            tx[0]=hr*w;tx[1]=hr*(1-w);ty[0]=hy*w;ty[1]=hy*(1-w);
            double yaw=r.copX()*ty[0]-r.copY()*tx[0]+l.copX()*ty[1]-l.copY()*tx[1];
            double dx=r.copX()-l.copX(),dy=r.copY()-l.copY(),den=dx*dx+dy*dy;
            if(den<=1e-12)valid=false;else {double correction=(-moment.z-yaw)/den;tx[0]-=dy*correction;tx[1]+=dy*correction;ty[0]+=dx*correction;ty[1]-=dx*correction;}
        }
        for(int i=0;i<result.feet().size();i++){
            var f=result.feet().get(i);V rf=new V(tx[i],ty[i],f.normalN()),cp=new V(f.copX(),f.copY(),0);
            double mu=f.normalN()>1e-8?Math.hypot(tx[i],ty[i])/f.normalN():Double.POSITIVE_INFINITY;
            minimumNormal=Math.min(minimumNormal,f.normalN());maximumMu=Math.max(maximumMu,mu);reactionSum=reactionSum.add(rf);reactionMoment=reactionMoment.add(cp.cross(rf));
            detail.add(map("side",f.name(),"normal_N",f.normalN(),"reaction_N",rf.out(),"cop_m",cp.out(),"active_area_m2",f.activeAreaM2(),"peak_pressure_kPa",f.peakPressurePa()/1000,"minimum_pressure_kPa",f.minPressurePa()/1000,"required_friction",mu,"contact_polygon_xy_m",points(f.contactPolygonXY())));
        }
        valid&=minimumNormal>1e-8;
        double fr=reactionSum.add(force).norm(),mr=reactionMoment.add(moment).norm();
        if(result.converged()){maxNewContactForceResidual=Math.max(maxNewContactForceResidual,fr);maxNewContactMomentResidual=Math.max(maxNewContactMomentResidual,mr);}
        return map("converged",result.converged(),"solver_status",result.status(),"contact_model_valid",valid,"ground_normal_N",n,"cop_xy_m",List.of(x,y),"peak_pressure_kPa",result.converged()?result.peakPressurePa()/1000:Double.POSITIVE_INFINITY,"minimum_pressure_kPa",result.minPressurePa()/1000,"average_pressure_kPa",n/footArea/1000,"active_area_m2",result.activeAreaM2(),"pressure_coefficients_Pa",List.of(result.pressureCoefficients()[0],result.pressureCoefficients()[1],result.pressureCoefficients()[2]),"hull_xy_m",points(result.hullXY()),"feet",detail,"maximum_required_friction",maximumMu,"friction_pass",valid&&maximumMu<=val(budget,"friction_coefficient"),"minimum_foot_normal_N",minimumNormal,"force_residual_N",fr,"moment_residual_Nm",mr,"normal_solver_relative_residual",result.relativeResidual(),"normal_solver_iterations",result.iterations(),"model","p=max(0,a+b*x+c*y), equal normal compliance on actual rectangular patches; no calibrated soil law");
    }
    static Map<String,Object> hullStability(List<Force>loads,Map<String,Object>contact){
        List<Object>poly=arr(contact.get("hull_xy_m")),edges=new ArrayList<>();double minimum=Double.POSITIVE_INFINITY;int weak=-1;
        for(int i=0;i<poly.size();i++){
            List<Object>a=arr(poly.get(i)),b=arr(poly.get((i+1)%poly.size()));double ax=num(a.get(0)),ay=num(a.get(1)),dx=num(b.get(0))-ax,dy=num(b.get(1))-ay,len=Math.hypot(dx,dy),nx=dy/len,ny=-dx/len,offset=nx*ax+ny*ay,rest=0,over=0;
            for(Force f:loads){double m=(nx*f.p().x+ny*f.p().y-offset)*(-f.f().z)+f.p().z*(nx*f.f().x+ny*f.f().y);if(m>0)over+=m;else rest-=m;}
            double k=over>1e-10?rest/over:Double.POSITIVE_INFINITY;if(k<minimum){minimum=k;weak=i;}
            edges.add(map("edge",i,"outward_normal_xy",List.of(nx,ny),"offset_m",offset,"restoring_Nm",rest,"overturning_Nm",over,"ratio",k));
        }
        return map("minimum_ratio",minimum,"weakest_edge",weak,"pass",minimum>=val(budget,"tip_factor_min"),"edges",edges);
    }
    static List<double[]> hull2d(List<double[]>v){
        if(v.size()<3)return v;v.sort((a,b)->{int c=Double.compare(a[0],b[0]);return c!=0?c:Double.compare(a[1],b[1]);});List<double[]>h=new ArrayList<>();
        for(double[]p:v){while(h.size()>1&&cross2(h.get(h.size()-2),h.get(h.size()-1),p)<=1e-12)h.remove(h.size()-1);h.add(p);}int low=h.size();
        for(int i=v.size()-2;i>=0;i--){double[]p=v.get(i);while(h.size()>low&&cross2(h.get(h.size()-2),h.get(h.size()-1),p)<=1e-12)h.remove(h.size()-1);h.add(p);}h.remove(h.size()-1);return h;
    }
    static double cross2(double[]a,double[]b,double[]c){return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);}
    static boolean cutterFootOverlap(Saw saw,V foot){
        V axis=saw.axis().unit(),e=EX.sub(axis.mul(EX.dot(axis))).unit(),f=axis.cross(e);V[]vertices=new V[8];List<V>clipped=new ArrayList<>();
        double height=vec(geom.get("foot_dimensions")).z;
        for(int i=0;i<8;i++){V p=foot.add(new V((i&1)==0?-footL/2:footL/2,(i&2)==0?-footW/2:footW/2,(i&4)==0?-height/2:height/2));vertices[i]=p;double z=p.sub(saw.center()).dot(axis);if(Math.abs(z)<=CUTTER_HALF_THICKNESS+1e-10)clipped.add(p);}
        for(int i=0;i<8;i++)for(int bit:new int[]{1,2,4}){int j=i^bit;if(j<i)continue;V a=vertices[i],b=vertices[j];double aa=a.sub(saw.center()).dot(axis),bb=b.sub(saw.center()).dot(axis);if(Math.abs(bb-aa)<1e-14)continue;for(double plane:new double[]{-CUTTER_HALF_THICKNESS,CUTTER_HALF_THICKNESS}){double t=(plane-aa)/(bb-aa);if(t>=0&&t<=1)clipped.add(a.add(b.sub(a).mul(t)));}}
        if(clipped.isEmpty())return false;List<double[]>xy=new ArrayList<>();for(V p:clipped){V q=p.sub(saw.center());xy.add(new double[]{q.dot(e),q.dot(f)});}List<double[]>h=hull2d(xy);boolean inside=h.size()>=3;double distance=Double.POSITIVE_INFINITY;
        for(int i=0;i<h.size();i++){double[]a=h.get(i),b=h.get((i+1)%h.size());if(cross2(a,b,new double[]{0,0})< -1e-10)inside=false;double dx=b[0]-a[0],dy=b[1]-a[1],dd=dx*dx+dy*dy,t=dd>0?Math.max(0,Math.min(1,-(a[0]*dx+a[1]*dy)/dd)):0;distance=Math.min(distance,Math.hypot(a[0]+t*dx,a[1]+t*dy));}
        return inside||distance<=saw.radius()+1e-9;
    }
    static double headTrunkGap(Pose p){
        V z=up(),x=EX.sub(z.mul(EX.dot(z))).unit(),y=z.cross(x),center=terrainHeadCenter(p.c).add(x.mul(.02375));double[]half={.46625,.48,.6};V[]basis={x,y,z};
        double lo=0,hi=p.h;
        for(int i=0;i<35;i++){double a=(2*lo+hi)/3,b=(lo+2*hi)/3;if(boxDistanceSquared(p.butt.add(p.u.mul(a)).sub(center),basis,half)<boxDistanceSquared(p.butt.add(p.u.mul(b)).sub(center),basis,half))hi=b;else lo=a;}
        return Math.sqrt(boxDistanceSquared(p.butt.add(p.u.mul((lo+hi)/2)).sub(center),basis,half))-.5*val(tm,"cut_to_dbh_ratio")*p.d;
    }
    static double boxDistanceSquared(V q,V[]basis,double[]half){double s=0;for(int i=0;i<3;i++){double d=Math.max(0,Math.abs(q.dot(basis[i]))-half[i]);s+=d*d;}return s;}
    static Map<String,Object> evaluateTerrain(TP tp,double cgFraction,double feed,V extraForce,String loadName){
        Pose p=tp.pose;Env e=environment(loadName,extraForce,vec(obj(terrain.get("slopes")).get("initial_butt_m")));List<Mass>ms=terrainMasses(p);List<Force>loads=robotForces(ms,e);V grav=gravity(e);
        if(p.handShare>0)loads.add(new Force("tree_weight_factored",grav.mul(active.mass*kdyn*p.handShare),p.treeCG(cgFraction)));
        if(extraForce.norm()>0)loads.add(new Force("cut_reaction",extraForce,e.extraPoint()));
        Map<String,Object>co=foundationContact(loads),st=hullStability(loads,co);V[]r=handReactions(p,active.mass,cgFraction,e,feed);List<Object>arms=new ArrayList<>();double au=0,lu=0;
        for(int i=0;i<2;i++){Map<String,Object>a=armDemand(p,i,r[i],e);arms.add(a);au=Math.max(au,val(a,"max_utilization"));}
        List<Object>legs=legDemands(p,ms,e,co);for(Object l:legs)lu=Math.max(lu,val(obj(l),"max_utilization"));
        boolean cutterClear=true;if(p.key.equals("capture"))for(Saw s:p.saws)if(s.deployed())for(Object f:arr(geom.get("feet_centers")))cutterClear&=!cutterFootOverlap(s,vec(f));
        boolean reach=p.reachable(),tool=p.lowestTool()>=val(geom,"grip_ground_clearance_target")-1e-8,contact=(boolean)co.get("contact_model_valid"),friction=(boolean)co.get("friction_pass");
        boolean other=reach&&tool&&contact&&friction&&au<=1&&lu<=1&&(boolean)st.get("pass")&&cutSaw(p.d)>=0&&cutterClear;
        double headGap=headTrunkGap(p);evaluatedLoads++;
        return map("key",p.key,"phase",p.phase,"crouch",p.c,"rotation_fraction",tp.fraction,"theta_to_ground_normal_deg",p.theta,"tree_axis",p.u.out(),"tree_midpoint_m",p.mid.out(),"tree_butt_m",p.butt.out(),"tree_cg_m",p.treeCG(cgFraction).out(),"tree_mass_kg",active.mass,"cg_fraction_H",cgFraction,"feed_force_N",feed,"external_force_N",extraForce.out(),"load_case",loadName,"hand_load_fraction",p.handShare,"ideal_unload_only",tp.idealUnload,"ground_release_validated",false,"robot_mass_kg",totalMass(ms),"robot_cg_m",cg(ms).out(),"head_center_m",terrainHeadCenter(p.c).out(),"head_axis",up().out(),"arms",arms,"legs",legs,"max_arm_utilization",au,"max_leg_utilization",lu,"contact",co,"stability",st,"kinematics_pass",reach,"tool_ground_clearance_m",p.lowestTool(),"tool_ground_clearance_pass",tool,"cutter_foot_envelope_clear",cutterClear,"head_trunk_bbox_clearance_proxy_m",headGap,"possible_head_trunk_overlap",headGap<0,"other_constraints_pass_excluding_full_collision",other,"pressure_pass_80kPa",val(co,"peak_pressure_kPa")<=val(budget,"soil_pressure_limit_kpa"),"cad_collision_validation_included",false);
    }
    static List<Map<String,Object>> loadCases(TP p){
        List<Map<String,Object>>cases=new ArrayList<>();
        if(p.idealUnload){cases.add(evaluateTerrain(p,val(tm,"cg_height_fraction"),0,ZERO,"ideal_unload"));return cases;}
        for(int c=0;c<2;c++)for(int sign:new int[]{-1,1})cases.add(evaluateTerrain(p,range(tm,"cg_height_fraction_range",c),sign*val(budget,"feed_force"),ZERO,"cg_"+c+"_feed_"+sign));
        if(p.pose.key.equals("capture"))for(String axis:List.of("X","Y"))for(int sign:new int[]{-1,1})cases.add(evaluateTerrain(p,range(tm,"cg_height_fraction_range",1),0,(axis.equals("X")?EX:EY).mul(sign*val(budget,"cut_reaction_force")),"capture_cut_"+axis+"_"+sign));
        if(p.pose.key.equals("capture")&&active.physicalVertical){
            V force=gravity(environment("capture_invariant",ZERO,ZERO)).mul(active.mass*kdyn);
            V momentDifference=p.pose.treeCG(range(tm,"cg_height_fraction_range",1)).sub(p.pose.treeCG(range(tm,"cg_height_fraction_range",0))).cross(force);
            maxCaptureCGMomentDifference=Math.max(maxCaptureCGMomentDifference,momentDifference.norm());
            double pa=val(obj(cases.get(0).get("contact")),"peak_pressure_kPa"),pb=val(obj(cases.get(2).get("contact")),"peak_pressure_kPa");
            if(Double.isFinite(pa)&&Double.isFinite(pb))maxCaptureCGPressureDifference=Math.max(maxCaptureCGPressureDifference,Math.abs(pa-pb));
        }
        return cases;
    }
    static final class Score {
        Posture posture;boolean pass=true,complete=true,full;double peak=0,arm=0,leg=0,mu=0,minK=Double.POSITIVE_INFINITY,minClear=Double.POSITIVE_INFINITY,minHead=Double.POSITIVE_INFINITY,minNormal=Double.POSITIVE_INFINITY,captureC,maxC;String worstPose="",worstLoad="",failure="";
        Map<String,Object>worstContact;List<Object>poseResults=new ArrayList<>();int count;
        Map<String,Object>out(){return map("posture_id",posture.id(),"crouch_floor",posture.floor,"capture_crouch",captureC,"maximum_crouch",maxC,"hip_x_shift_m",posture.shift,"foot_half_stagger_m",posture.stagger,"full_trajectory",full,"complete_evaluation",complete,"other_constraints_pass",pass,"max_peak_pressure_kPa",peak,"pressure_pass_80kPa",pass&&peak<=val(budget,"soil_pressure_limit_kpa"),"pressure_margin_to_80_fraction",1-peak/val(budget,"soil_pressure_limit_kpa"),"max_arm_utilization",arm,"max_leg_utilization",leg,"maximum_required_friction",mu,"min_stability_ratio",minK,"minimum_tool_ground_clearance_m",minClear,"minimum_head_trunk_bbox_gap_m",minHead,"possible_head_trunk_overlap",minHead<0,"minimum_foot_normal_N",minNormal,"worst_pressure_pose",worstPose,"worst_pressure_load",worstLoad,"evaluated_load_cases",count,"failure",failure,"worst_contact",worstContact,"cad_collision_validation_included",false,"ground_release_validated",false);}
    }
    static Score score(Posture p,boolean full,boolean keepDetails){
        Score s=new Score();s.posture=p;s.full=full;evaluatedCandidates++;List<TP>path=trajectory(p,full);s.captureC=path.get(0).pose.c;
        for(TP tp:path){
            s.maxC=Math.max(s.maxC,tp.pose.c);
            List<Map<String,Object>>lc=loadCases(tp);double peak=-1;Map<String,Object>worst=null;double arm=0,leg=0,k=Double.POSITIVE_INFINITY,mu=0;boolean pass=true;
            for(Map<String,Object>r:lc){
                Map<String,Object>co=obj(r.get("contact"));double pressure=val(co,"peak_pressure_kPa");if(pressure>peak){peak=pressure;worst=r;}
                arm=Math.max(arm,val(r,"max_arm_utilization"));leg=Math.max(leg,val(r,"max_leg_utilization"));k=Math.min(k,val(obj(r.get("stability")),"minimum_ratio"));mu=Math.max(mu,val(co,"maximum_required_friction"));pass&=(boolean)r.get("other_constraints_pass_excluding_full_collision");
                if(tp.idealUnload)continue;
                s.count++;s.arm=Math.max(s.arm,val(r,"max_arm_utilization"));s.leg=Math.max(s.leg,val(r,"max_leg_utilization"));s.minK=Math.min(s.minK,val(obj(r.get("stability")),"minimum_ratio"));s.mu=Math.max(s.mu,val(co,"maximum_required_friction"));s.minClear=Math.min(s.minClear,val(r,"tool_ground_clearance_m"));s.minHead=Math.min(s.minHead,val(r,"head_trunk_bbox_clearance_proxy_m"));s.minNormal=Math.min(s.minNormal,val(co,"minimum_foot_normal_N"));
                if(pressure>s.peak){s.peak=pressure;s.worstPose=tp.pose.key;s.worstLoad=(String)r.get("load_case");s.worstContact=co;}
                if(!(boolean)r.get("other_constraints_pass_excluding_full_collision")){s.pass=false;if(s.failure.isEmpty())s.failure=tp.pose.key+":"+(!(boolean)r.get("kinematics_pass")?"kinematics":!(boolean)r.get("cutter_foot_envelope_clear")?"cutter_foot_overlap":!(boolean)co.get("contact_model_valid")?"contact":!(boolean)co.get("friction_pass")?"friction":arm>1?"arm":leg>1?"leg":k<val(budget,"tip_factor_min")?"stability":"tool_clearance");}
            }
            if(keepDetails){Map<String,Object>row=map("key",tp.pose.key,"phase",tp.pose.phase,"crouch",tp.pose.c,"ideal_unload_only",tp.idealUnload,"peak_pressure_kPa",peak,"max_arm_utilization",arm,"max_leg_utilization",leg,"minimum_stability_ratio",k,"maximum_required_friction",mu,"other_constraints_pass",pass,"worst_pressure_load",worst,"load_cases",lc);s.poseResults.add(row);}
            // Early rejection only for coarse invalid candidates; selected complete paths remain fully recorded.
            if(!s.pass&&!full){s.complete=false;break;}
        }return s;
    }
    static List<Posture> grid(){
        List<Posture>r=new ArrayList<>();double first=val(search,"crouch_min"),last=val(search,"crouch_max"),step=val(search,"crouch_step");
        for(int j=0;j<=Math.round((last-first)/step);j++)for(Object x:arr(search.get("hip_x_shift_m")))for(Object st:arr(search.get("foot_half_stagger_m")))r.add(new Posture(first+j*step,num(x),num(st)));return r;
    }
    static Map<String,Object> cadTerrain(TP tp){
        Pose p=tp.pose;Map<String,Object>r=cadPose(p);List<Mass>ms=terrainMasses(p);List<Object>m=new ArrayList<>();for(Mass b:ms)m.add(map("id",b.id(),"mass_kg",b.m(),"center_m",b.c().out()));
        r.put("mass_points",m);r.put("robot_cg_m",cg(ms).out());r.put("head_center_m",terrainHeadCenter(p.c).out());r.put("head_axis",up().out());r.put("foot_centers_m",geom.get("feet_centers"));r.put("foot_dimensions_m",geom.get("foot_dimensions"));r.put("gravity_vector_m_s2",gravity(environment("geometry",ZERO,ZERO)).out());r.put("slope_deg",active.slope);r.put("slope_axis",active.slopeAxis);r.put("initial_tree_gravity_vertical",active.physicalVertical);r.put("rotation_fraction",tp.fraction);r.put("ideal_unload_only",tp.idealUnload);r.put("ground_release_validated",false);return r;
    }
    static final class Optimization {
        Scenario scenario;Score best,secondary;List<Score>coarse=new ArrayList<>(),verified=new ArrayList<>();List<Object>selectedPoses=new ArrayList<>();
        Map<String,Object>out(){
            Map<String,Object>r=map("scenario_id",scenario.id,"height_m",scenario.height,"dbh_m",scenario.dbh,"upper_tree_mass_kg",scenario.mass,"slope_deg",scenario.slope,"slope_axis",scenario.slopeAxis,"tree_gravity_vertical",scenario.physicalVertical,"grid_candidates",coarse.size(),"coarse_admissible_candidates",coarse.stream().filter(v->v.pass).count(),"full_candidates_verified",verified.size(),"best",best==null?null:best.out(),"least_capture_crouch_at_64kPa",secondary==null?null:secondary.out(),"top_coarse_candidates",coarse.stream().filter(v->v.pass).sorted(Comparator.comparingDouble(v->v.peak)).limit(8).map(v->(Object)v.out()).toList(),"optimization_scope","Minimum coarse worst pressure; multiple leading candidates verified through full sampled trajectory. Not a continuous or global proof.","ground_release_validated",false,"cad_collision_validation_included",false);
            r.putAll(clampMetadata(scenario.mass));return r;
        }
    }
    static Map<String,Object> clampMetadata(double mass){
        return map("max_required_clamp_normal_N",(val(budget,"feed_force")+kdyn*mass*G/2)/val(budget,"grip_friction_coefficient_assumed"),"clamp_actuator_validated",false,"grip_force_budget_interpretation","60kN is a transmitted resultant-force budget, not a jaw normal-force limit. Clamp preload, bark friction and actuator selection are not established.");
    }
    static Optimization optimize(Scenario sc,boolean logCandidates,boolean exportDetails){
        active=sc;Optimization o=new Optimization();o.scenario=sc;
        for(Posture p:grid()){Score s=score(p,false,false);o.coarse.add(s);if(logCandidates){Map<String,Object>r=s.out();r.put("scenario_id",sc.id);candidateLog.add(r);}}
        List<Score>valid=o.coarse.stream().filter(s->s.pass).sorted(Comparator.comparingDouble(s->s.peak)).toList();
        Set<String>tested=new HashSet<>();
        for(Score candidate:valid){
            Score full=score(candidate.posture,true,exportDetails);tested.add(candidate.posture.id());o.verified.add(full);
            if(full.pass&&(o.best==null||full.peak<o.best.peak))o.best=full;
            if(o.verified.size()>=8&&o.best!=null)break;
        }
        List<Score>upright=valid.stream().filter(s->s.peak<=64).sorted(Comparator.comparingDouble((Score s)->s.captureC).thenComparingDouble(s->s.peak)).toList();
        for(Score candidate:upright){
            Score full=o.verified.stream().filter(s->s.posture.id().equals(candidate.posture.id())).findFirst().orElse(null);
            if(full==null){full=score(candidate.posture,true,exportDetails);o.verified.add(full);tested.add(candidate.posture.id());}
            if(full.pass&&full.peak<=64+1e-8){o.secondary=full;break;}
        }
        if(o.best!=null&&exportDetails){
            active=sc;setPosture(o.best.posture);for(TP p:trajectory(o.best.posture,true))if(arr(search.get("coarse_pose_keys")).contains(p.pose.key))o.selectedPoses.add(cadTerrain(p));
        }
        return o;
    }
    static Map<String,Object> subsetBest(Optimization o,int kind){
        active=o.scenario;List<Score>rank=o.coarse.stream().filter(s->s.pass&&(kind>0||Math.abs(s.posture.shift)<1e-10)&&Math.abs(s.posture.stagger)<1e-10).sorted(Comparator.comparingDouble(s->s.peak)).toList();Score best=null;int evaluated=0;
        for(Score s:rank){Score f=score(s.posture,true,false);evaluated++;if(f.pass&&(best==null||f.peak<best.peak))best=f;if(evaluated>=8&&best!=null)break;}
        return map("coarse_candidates_in_subset",rank.size(),"full_candidates_verified",evaluated,"best",best==null?null:best.out());
    }
    static Map<String,Object> comparison(Optimization flat){
        active=flat.scenario;Score old=score(new Posture(.959154215872143,0,0),true,false);
        return map("v02_original_pressure_model_peak_kPa",79.91223143063058,"v02_original_capture_crouch",.959154215872143,"unchanged_v02_pose_new_foundation",old.out(),"crouch_search_only",subsetBest(flat,0),"crouch_and_hip_shift_no_stagger",subsetBest(flat,1),"full_stagger_search",flat.best==null?null:flat.best.out(),"interpretation","The contact model changed between v02 and v03. Compare unchanged posture first; only the subsequent differences measure posture and stance effects.");
    }
    static void initialize(Path base,Path terrainFile)throws Exception{
        load(base);terrain=obj(new Json(Files.readString(terrainFile,StandardCharsets.UTF_8)).parse());search=obj(terrain.get("posture_search"));massSearch=obj(terrain.get("mass_envelope"));terrainHash=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(terrainFile)));
        if(!inputHash.equals(terrain.get("base_spec_sha256")))throw new IllegalArgumentException("Frozen v02 machine specification hash mismatch");
        initialHip=vec(geom.get("hip_neutral"));for(int i=0;i<2;i++){initialAnkles[i]=vec(arr(geom.get("ankles")).get(i));initialFeet[i]=vec(arr(geom.get("feet_centers")).get(i));IK l=leg(0,i);initialShinDirections[i]=l.middle().sub(l.distal());}
    }
    public static void main(String[]args)throws Exception{
        if(args.length<3)throw new IllegalArgumentException("Usage: TerrainAnalysis base_machine_spec.json terrain_spec.json results [baseline|all|mass|checks]");
        Path base=Path.of(args[0]),terr=Path.of(args[1]);outputDirectory=Path.of(args[2]);Files.createDirectories(outputDirectory);initialize(base,terr);String mode=args.length>3?args[3]:"all";
        Map<String,Object>b=obj(terrain.get("baseline")),sl=obj(terrain.get("slopes"));double h=val(b,"height_m"),d=val(b,"dbh_m"),mass=massBound(h,d,1);List<Object>summaries=new ArrayList<>(),selected=new ArrayList<>(),fullTrajectories=new ArrayList<>();Optimization flat=null;
        if(mode.equals("checks")){
            active=new Scenario("control_level",h,d,mass,0,"X",true);Score one=score(new Posture(1,-.3,.6),true,true);
            json(outputDirectory.resolve("control_probe.json"),map("base_spec_sha256",inputHash,"terrain_spec_sha256",terrainHash,"posture",one.out(),"poses",one.poseResults,"clamp",clampMetadata(mass),"capture_cg_moment_difference_Nm",maxCaptureCGMomentDifference,"capture_cg_pressure_difference_kPa",maxCaptureCGPressureDifference,"ground_force_max_residual_N",maxNewContactForceResidual,"ground_moment_max_residual_Nm",maxNewContactMomentResidual));return;
        }
        if(!mode.equals("mass")){
            List<Object>orderedAngles=new ArrayList<>(arr(sl.get("degrees")));List<Double>priority=List.of(0.0,3.0,5.0,-3.0,-5.0,10.0,-10.0);orderedAngles.sort(Comparator.comparingInt(a->{int i=priority.indexOf(num(a));return i<0?100:i;}));
            for(Object ax:arr(sl.get("axes")))for(Object angle:orderedAngles){String axis=ax.toString();double slope=num(angle);if(axis.equals("Y")&&slope==0)continue;Scenario sc=new Scenario(axis+"_"+String.format(Locale.ROOT,"%+.0f",slope),h,d,mass,slope,axis,true);Optimization o=optimize(sc,true,true);summaries.add(o.out());if(slope==0)flat=o;
                selected.add(map("scenario_id",sc.id,"slope_deg",slope,"slope_axis",axis,"selected_posture",o.best==null?null:o.best.out(),"poses",o.selectedPoses));if(o.best!=null)fullTrajectories.add(map("scenario_id",sc.id,"posture",o.best.out(),"poses",o.best.poseResults));System.out.printf(Locale.ROOT,"%s: best=%s%n",sc.id,o.best==null?"NO OTHER-CONSTRAINT FEASIBLE CANDIDATE":String.format(Locale.ROOT,"%.3f kPa c0=%.2f hip=%+.2f stagger=%+.2f K=%.3f headGap=%.3f",o.best.peak,o.best.posture.floor,o.best.posture.shift,o.best.posture.stagger,o.best.minK,o.best.minHead));
                json(outputDirectory.resolve("baseline_progress.json"),map("base_spec_sha256",inputHash,"terrain_spec_sha256",terrainHash,"cases",summaries));writeSelected(selected);
            }
            Map<String,Object>comp=flat==null?Map.of():comparison(flat);json(outputDirectory.resolve("flat_model_and_stance_comparison.json"),comp);
            json(outputDirectory.resolve("baseline_summary.json"),map("revision",terrain.get("revision"),"base_spec_sha256",inputHash,"terrain_spec_sha256",terrainHash,"cases",summaries,"flat_comparison",comp,"limitations",terrain.get("limitations"),"release_is_ideal_unload_only",true));
            writeSelected(selected);
            json(outputDirectory.resolve("selected_trajectories.json"),fullTrajectories);json(outputDirectory.resolve("search_candidates.json"),candidateLog);
            csv(outputDirectory.resolve("search_candidates.csv"),List.of("scenario_id","posture_id","crouch_floor","capture_crouch","maximum_crouch","hip_x_shift_m","foot_half_stagger_m","other_constraints_pass","complete_evaluation","max_peak_pressure_kPa","max_arm_utilization","max_leg_utilization","min_stability_ratio","maximum_required_friction","minimum_head_trunk_bbox_gap_m","failure"),candidateLog);
        }
        if(!mode.equals("baseline"))runMassEnvelope();
        json(outputDirectory.resolve("numeric_checks.json"),map("base_spec_sha256",inputHash,"terrain_spec_sha256",terrainHash,"evaluated_candidates",evaluatedCandidates,"evaluated_load_cases",evaluatedLoads,"foundation_solves",contactSolves,"ground_force_max_residual_N",maxNewContactForceResidual,"ground_moment_max_residual_Nm",maxNewContactMomentResidual,"tree_force_max_residual_N",maxForceResidual,"tree_moment_max_residual_Nm",maxMomentResidual,"capture_cg_change_tree_moment_max_difference_Nm",maxCaptureCGMomentDifference,"capture_cg_change_pressure_max_difference_kPa",maxCaptureCGPressureDifference,"ik_length_max_residual_m",maxLinkResidual,"checks_pass",maxNewContactForceResidual<1e-3&&maxNewContactMomentResidual<1e-3&&maxForceResidual<1e-6&&maxMomentResidual<1e-5&&maxLinkResidual<1e-8&&maxCaptureCGMomentDifference<1e-6&&maxCaptureCGPressureDifference<1e-6,"scope","Equation consistency, not physical validation"));
    }
    static void writeSelected(List<Object> selected)throws Exception {
        List<Object>flat=new ArrayList<>();for(Object c:selected){Map<String,Object>sc=obj(c);for(Object pp:arr(sc.get("poses"))){Map<String,Object>p=new LinkedHashMap<>(obj(pp));p.put("phase_key",p.get("key"));p.put("key",sc.get("scenario_id")+"__"+p.get("key"));p.put("scenario_id",sc.get("scenario_id"));flat.add(p);}}
        json(outputDirectory.resolve("selected_poses.json"),map("revision",terrain.get("revision"),"base_spec_sha256",inputHash,"terrain_spec_sha256",terrainHash,"cases",selected,"poses",flat));
    }
    static Map<String,Object> massPoint(double height,double mass,String label){
        double factor=Math.PI/4*height*range(tm,"form_factor_range",1)*range(tm,"density_range",1)*(1+range(tm,"crown_mass_fraction_range",1));
        double dbh=Math.sqrt(mass/factor);Scenario sc=new Scenario(String.format(Locale.ROOT,"mass_H%.0f_M%.6f",height,mass),height,dbh,mass,0,"X",true);Optimization o=optimize(sc,false,false);Score b=o.best;
        boolean equilibrium=b!=null&&b.pass,pressure=equilibrium&&b.peak<=val(budget,"soil_pressure_limit_kpa");
        boolean mission=mass<=val(massSearch,"separate_mission_filter_kg")&&height<=val(budget,"hold_max_height")&&dbh<=val(budget,"hold_max_dbh");
        Map<String,Object>r=map("height_m",height,"upper_mass_kg",mass,"dbh_m",dbh,"cut_diameter_m",dbh*val(tm,"cut_to_dbh_ratio"),"selected_saw",cutSaw(dbh)==1?"small_left":cutSaw(dbh)==0?"large_right":"outside_cut_target","sample_label",label,"mechanical_constraints_pass",equilibrium,"pressure_pass_80kPa",pressure,"mission_filter_pass",mission,"mission_filter_800kg_pass",mass<=val(massSearch,"separate_mission_filter_kg"),"gripper_diameter_within_v02_mission",dbh<=val(budget,"hold_max_dbh"),"pressure_sensitivity",map("40_kPa",equilibrium&&b.peak<=40,"60_kPa",equilibrium&&b.peak<=60,"80_kPa",pressure,"120_kPa",equilibrium&&b.peak<=120),"best",b==null?null:b.out(),"minimum_pressure_kPa",b==null?Double.POSITIVE_INFINITY:b.peak,"limiting_result",!equilibrium?"other_constraint":pressure?"within_80_kPa":"ground_pressure","coarse_grid_count",o.coarse.size(),"full_candidates_verified",o.verified.size(),"cad_collision_validation_included",false,"ground_release_validated",false,"interpretation","Flat terrain, upper mass directly specified and DBH derived from upper mass formula. Grip aperture/whole machine geometry at every new diameter is not independently validated.");
        r.putAll(clampMetadata(mass));return r;
    }
    static void runMassEnvelope()throws Exception {
        List<Object>all=new ArrayList<>(),byHeight=new ArrayList<>();double max=val(massSearch,"max_upper_mass_kg"),step=val(massSearch,"coarse_mass_step_kg"),refine=val(massSearch,"boundary_refinement_kg"),thresholdCut=val(massSearch,"saw_switch_cut_m");
        for(Object hh:arr(massSearch.get("heights_m"))){
            double height=num(hh),thresholdDbh=thresholdCut/val(tm,"cut_to_dbh_ratio"),switchMass=massBound(height,thresholdDbh,1);
            TreeMap<Double,Map<String,Object>>rows=new TreeMap<>();TreeSet<Double>points=new TreeSet<>();for(double mass=step;mass<=max+1e-8;mass+=step)points.add(Math.min(mass,max));
            if(switchMass>0&&switchMass<=max){points.add(switchMass-.1);points.add(switchMass);points.add(switchMass+.1);}
            if(val(massSearch,"separate_mission_filter_kg")<=max)points.add(val(massSearch,"separate_mission_filter_kg"));
            for(double mass:points){
                String label=Math.abs(mass-switchMass)<1e-7?"saw_switch_exact":Math.abs(mass-(switchMass-.1))<1e-7?"below_saw_switch":Math.abs(mass-(switchMass+.1))<1e-7?"above_saw_switch":"coarse";
                Map<String,Object>row=massPoint(height,mass,label);rows.put(mass,row);System.out.printf(Locale.ROOT,"Mass H=%.0f M=%.3f: p=%s saw=%s pass=%s%n",height,mass,row.get("minimum_pressure_kPa"),row.get("selected_saw"),row.get("pressure_pass_80kPa"));
            }
            List<Double>keys=new ArrayList<>(rows.keySet());List<Double>additional=new ArrayList<>();
            for(int j=0;j+1<keys.size();j++){double a=keys.get(j),b=keys.get(j+1);boolean pa=(boolean)rows.get(a).get("pressure_pass_80kPa"),pb=(boolean)rows.get(b).get("pressure_pass_80kPa");if(pa!=pb&&b-a>refine+1e-8){for(double m=a+refine;m<b-1e-8;m+=refine)additional.add(m);}}
            for(double mass:additional)rows.put(mass,massPoint(height,mass,"transition_refinement"));
            double highest=0;boolean atCeiling=false;List<Object>transitions=new ArrayList<>();Map<String,Object>previous=null;
            for(Map<String,Object>row:rows.values()){all.add(row);if((boolean)row.get("pressure_pass_80kPa")){highest=Math.max(highest,val(row,"upper_mass_kg"));if(Math.abs(val(row,"upper_mass_kg")-max)<1e-7)atCeiling=true;}
                if(previous!=null&&!previous.get("pressure_pass_80kPa").equals(row.get("pressure_pass_80kPa")))transitions.add(map("mass_left_kg",previous.get("upper_mass_kg"),"mass_right_kg",row.get("upper_mass_kg"),"left_pass",previous.get("pressure_pass_80kPa"),"right_pass",row.get("pressure_pass_80kPa"),"left_saw",previous.get("selected_saw"),"right_saw",row.get("selected_saw")));
                previous=row;
            }
            byHeight.add(map("height_m",height,"saw_switch_mass_kg",switchMass,"saw_switch_dbh_m",thresholdDbh,"highest_tested_passing_upper_mass_kg",highest,"scan_ceiling_kg",max,"passes_at_scan_ceiling",atCeiling,"limit_is_lower_bound",atCeiling,"transitions",transitions,"tested_mass_count",rows.size(),"status",atCeiling?"At least the scan ceiling in this flat-ground mathematical screening; no upper mechanical boundary found":"Observed sampled transition; not a certified or continuously proven capacity"));
            json(outputDirectory.resolve("mass_envelope_progress.json"),map("base_spec_sha256",inputHash,"terrain_spec_sha256",terrainHash,"heights",byHeight,"samples",all));
        }
        json(outputDirectory.resolve("mass_envelope.json"),map("revision",terrain.get("revision"),"base_spec_sha256",inputHash,"terrain_spec_sha256",terrainHash,"scope","Flat ground only. Upper mass from conservative input formula, payload force factor applied separately. Separate branches on either side of saw switch.","heights",byHeight,"samples",all,"mission_filter_kg",val(massSearch,"separate_mission_filter_kg"),"ground_release_validated",false,"cad_collision_validation_included",false));
        csv(outputDirectory.resolve("mass_envelope.csv"),List.of("height_m","upper_mass_kg","dbh_m","cut_diameter_m","selected_saw","sample_label","mechanical_constraints_pass","pressure_pass_80kPa","mission_filter_pass","mission_filter_800kg_pass","gripper_diameter_within_v02_mission","minimum_pressure_kPa","max_required_clamp_normal_N","clamp_actuator_validated","limiting_result","full_candidates_verified"),all);
    }
}
