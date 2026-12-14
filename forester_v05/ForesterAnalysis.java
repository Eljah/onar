import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.io.*;

/** FORESTER-10 v02. Reduced-order, quasi-static concept screening, not a machine rating.
 * Java 17+, no runtime dependencies. Input and every assigned budget live in design_spec.json.
 */
public class ForesterAnalysis {
    static final class V {
        final double x,y,z;
        V(double x,double y,double z){this.x=x;this.y=y;this.z=z;}
        V add(V b){return new V(x+b.x,y+b.y,z+b.z);}
        V sub(V b){return new V(x-b.x,y-b.y,z-b.z);}
        V mul(double t){return new V(x*t,y*t,z*t);}
        double dot(V b){return x*b.x+y*b.y+z*b.z;}
        V cross(V b){return new V(y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x);}
        double norm(){return Math.sqrt(dot(this));}
        V unit(){double n=norm();return n>1e-14?mul(1/n):new V(1,0,0);}
        List<Double> out(){return List.of(x,y,z);}
    }
    record Mass(String id,double m,V c) {}
    record Force(String id,V f,V p) {}
    record IK(V proximal,V middle,V distal,double reach,boolean reachable) {}
    record Env(String name,double slopeDeg,String slopeAxis,V extraForce,V extraPoint) {}
    record Saw(String name,String side,V center,V axis,boolean deployed,double radius,double hub,double mass) {}
    record GripPlan(double lower,double upper,boolean valid,String reason){double mean(){return (lower+upper)/2;}double spacing(){return upper-lower;}}
    static final V ZERO=new V(0,0,0),EX=new V(1,0,0),EY=new V(0,1,0),EZ=new V(0,0,1);
    static Map<String,Object> spec,geom,budget,tm,massInput,offsets;
    static List<Object> sawInput,treeInput;
    static double G,L1,L2,LU,LL,reachMargin,footL,footW,footHalfY,footArea,kdyn;
    static double maxForceResidual,maxMomentResidual,maxLinkResidual,maxContactForceResidual,maxContactMomentResidual,maxHandoffForceResidual,maxHandoffMomentResidual,maxIdealContactHeightResidual;
    static int equilibriumChecks;
    static String inputHash;
    static final Map<String,List<Pose>> cycleCache=new LinkedHashMap<>();
    static final List<Object> postureDiagnostics=new ArrayList<>();

    @SuppressWarnings("unchecked") static Map<String,Object> obj(Object x){return (Map<String,Object>)x;}
    @SuppressWarnings("unchecked") static List<Object> arr(Object x){return (List<Object>)x;}
    static double num(Object x){return ((Number)x).doubleValue();}
    static double val(Map<String,Object> o,String k){return num(o.get(k));}
    static double range(Map<String,Object> o,String k,int index){return num(arr(o.get(k)).get(index));}
    static V vec(Object o){List<Object>a=arr(o);return new V(num(a.get(0)),num(a.get(1)),num(a.get(2)));}
    static Map<String,Object> map(Object... kv){Map<String,Object>r=new LinkedHashMap<>();for(int i=0;i<kv.length;i+=2)r.put((String)kv[i],kv[i+1]);return r;}
    static V midpoint(V a,V b){return a.add(b).mul(.5);}
    static V ry(V v,double degrees){double a=Math.toRadians(degrees),c=Math.cos(a),s=Math.sin(a);return new V(c*v.x+s*v.z,v.y,-s*v.x+c*v.z);}
    static V axis(double theta){double a=Math.toRadians(theta);return new V(0,Math.sin(a),Math.cos(a));}
    static V rotateBetween(V v,V from,V to){
        V a=from.unit(),b=to.unit(),k=a.cross(b);double c=a.dot(b);
        if(c>1-1e-12)return v;
        if(c<-1+1e-12){V n=a.cross(EX).norm()>.001?a.cross(EX).unit():a.cross(EY).unit();return n.mul(2*n.dot(v)).sub(v);}
        return v.add(k.cross(v)).add(k.cross(k.cross(v)).mul(1/(1+c)));
    }
    static IK ik(V p,V d,double l1,double l2,V preferred){
        V dv=d.sub(p);double length=dv.norm();boolean ok=length<=l1+l2+1e-9&&length>=Math.abs(l1-l2)-1e-9&&length>1e-12;
        V e=dv.unit();double a=(l1*l1-l2*l2+length*length)/(2*Math.max(length,1e-12));
        V n=preferred.sub(e.mul(preferred.dot(e)));if(n.norm()<1e-8)n=EX.sub(e.mul(EX.dot(e)));
        V mid=p.add(e.mul(a)).add(n.unit().mul(Math.sqrt(Math.max(0,l1*l1-a*a))));
        if(ok)maxLinkResidual=Math.max(maxLinkResidual,Math.max(Math.abs(mid.sub(p).norm()-l1),Math.abs(d.sub(mid).norm()-l2)));
        return new IK(p,mid,d,length,ok);
    }
    static V hip(double c){return vec(geom.get("hip_neutral")).add(new V(-val(geom,"crouch_hip_rearward")*c,0,-val(geom,"crouch_hip_drop")*c));}
    static V body(V local,double c){return hip(c).add(ry(local,val(geom,"crouch_pitch_deg")*c));}
    static V headCenter(double c){return (boolean)geom.getOrDefault("head_level_about_neck_base",false)?body(vec(geom.get("neck_base_offset")),c).add(new V(0,0,val(geom,"head_center_above_neck"))):body(vec(offsets.get("sensor_head")),c);}
    static IK leg(double c,int i){
        double sign=i==0?-1:1;V h=hip(c).add(new V(0,sign*val(geom,"hip_half_spacing"),0)),ankle=vec(arr(geom.get("ankles")).get(i));
        return ik(h,ankle,LU,LL,EX);
    }
    static V shoulder(double c,int i){return body(vec(arr(geom.get("shoulder_offsets")).get(i)),c);}
    static IK arm(double c,int i,V grip){return ik(shoulder(c,i),grip,L1,L2,new V(0,i==0?-1:1,0));}
    static GripPlan grips(double h,double d){
        double lower=Math.max(val(geom,"grip_lower_min"),Math.min(val(geom,"grip_lower_max"),val(geom,"grip_lower_height_fraction")*h));
        if((boolean)geom.getOrDefault("adaptive_grip_ground_clearance",false)){
            double rb=.5*val(tm,"cut_to_dbh_ratio")*d,rc=val(geom,"crown_radius_fraction")*h,sa=val(geom,"crown_base_fraction")*h,t=Math.atan2(sa,rc-rb),cos=Math.cos(t);
            double required=((val(geom,"gripper_outer_radius")-rb)*Math.sin(t)+val(geom,"gripper_half_axial_length")*cos+val(geom,"grip_ground_clearance_target"))/cos;lower=Math.max(lower,required);
        }
        double upper=Math.min(lower+val(geom,"grip_spacing"),val(geom,"crown_base_fraction")*h-val(geom,"gripper_half_axial_length")-val(geom,"grip_crown_axial_margin"));
        double spacing=upper-lower;boolean valid=spacing>=val(geom,"minimum_grip_spacing")-1e-9;
        return new GripPlan(lower,upper,valid,valid?"Grip positions chosen before pickup to clear ground and remain below schematic crown":"Insufficient trunk length below crown for required ground clearance and minimum grip spacing");
    }
    static boolean feasible(double c,V mid,double theta,double spacing){
        V u=axis(theta);double half=spacing/2;
        for(int i=0;i<2;i++){IK a=arm(c,i,mid.add(u.mul(i==0?-half:half)));if(!a.reachable||a.reach>(L1+L2)*reachMargin)return false;if(!leg(c,i).reachable)return false;}
        return true;
    }
    static double minCrouch(V mid,double theta,double floor,double spacing){
        if(feasible(floor,mid,theta,spacing))return floor;
        double prev=floor;
        for(double c=floor+.001;c<=1.000001;c+=.001){double hi=Math.min(1,c);if(feasible(hi,mid,theta,spacing)){double lo=prev;for(int j=0;j<35;j++){double m=(lo+hi)/2;if(feasible(m,mid,theta,spacing))hi=m;else lo=m;}return hi;}prev=hi;}
        return 1.0;
    }
    static List<Saw> saws(double c,int active){
        List<Saw> result=new ArrayList<>();
        for(int i=0;i<sawInput.size();i++){
            Map<String,Object>s=obj(sawInput.get(i));V center,normal;boolean deploy=i==active;int side=((String)s.get("side")).equals("right")?0:1;
            if(deploy){center=vec(s.get("deployed_center"));normal=vec(s.get("deployed_axis"));}
            else {IK neutral=leg(0,side),current=leg(c,side);V from=neutral.middle.sub(neutral.distal),to=current.middle.sub(current.distal);center=current.distal.add(rotateBetween(vec(s.get("stowed_center")).sub(neutral.distal),from,to));normal=rotateBetween(vec(s.get("stowed_axis")),from,to).unit();}
            result.add(new Saw((String)s.get("name"),(String)s.get("side"),center,normal,deploy,val(s,"radius"),val(s,"hub_radius"),val(massInput,(String)s.get("mass_key"))));
        }
        return result;
    }
    static final class Pose {
        String key,label,phase;double h,d,theta,c,s1,s2,mean,handShare=1;V mid,u,butt;boolean held=true,hasTree=true;int activeSaw=-1;
        IK[] arms=new IK[2],legs=new IK[2];List<Saw>saws;
        Pose(String key,String label,String phase,double h,double d,double theta,V mid,double c,int activeSaw){
            this.key=key;this.label=label;this.phase=phase;this.h=h;this.d=d;this.theta=theta;this.mid=mid;this.c=c;this.activeSaw=activeSaw;
            GripPlan gp=grips(h,d);s1=gp.lower;s2=gp.upper;mean=gp.mean();u=axis(theta);butt=mid.sub(u.mul(mean));
            for(int i=0;i<2;i++){arms[i]=arm(c,i,mid.add(u.mul((i==0?s1:s2)-mean)));legs[i]=leg(c,i);}saws=saws(c,activeSaw);
        }
        V treeCG(double fraction){return butt.add(u.mul(fraction*h));}
        boolean reachable(){if(hasTree&&!phase.equals("felling")&&!grips(h,d).valid)return false;for(IK a:arms)if(!a.reachable||a.reach>(L1+L2)*reachMargin+1e-9)return false;for(IK l:legs)if(!l.reachable)return false;return true;}
        double lowestTool(){double t=Math.toRadians(theta);return Math.min(arms[0].distal.z,arms[1].distal.z)-val(geom,"gripper_outer_radius")*Math.abs(Math.sin(t))-num(geom.getOrDefault("gripper_half_axial_length",.31))*Math.abs(Math.cos(t));}
    }
    static int cutSaw(double d){double cut=d*val(tm,"cut_to_dbh_ratio");if(cut<=val(obj(sawInput.get(1)),"target_cut_diameter")+1e-9)return 1;if(cut<=val(obj(sawInput.get(0)),"target_cut_diameter")+1e-9)return 0;return -2;}
    static Pose neutral(){
        Pose p=new Pose("neutral","Нейтральная стойка, обе пилы убраны","neutral",20,.25,0,new V(2.6,0,5.82),0,-1);p.hasTree=false;p.held=false;p.handShare=0;
        for(int i=0;i<2;i++)p.arms[i]=ik(shoulder(0,i),new V(val(geom,"neutral_grip_x"),i==0?-1.3:1.3,4.5),L1,L2,EX);return p;
    }
    static Pose fellingAt(double c){
        double h=30,d=.5,mean=grips(h,d).mean();Pose p=new Pose("felling","Крупное дерево: пила, без удержания","felling",h,d,0,new V(val(geom,"tree_x"),0,val(geom,"cut_height")+mean),c,0);p.held=false;p.handShare=0;
        for(int i=0;i<2;i++)p.arms[i]=ik(shoulder(c,i),body(new V(val(geom,"neutral_grip_x"),i==0?-1.3:1.3,-.8),c),L1,L2,EX);return p;
    }
    static Pose felling(){
        for(int j=0;j<=100;j++){Pose p=fellingAt(j/100.0);boolean pass=true;for(String ax:List.of("X","Y"))for(int sign:new int[]{-1,1}){V f=(ax.equals("X")?EX:EY).mul(sign*val(budget,"cut_reaction_force"));Env e=new Env("cut_posture_search",0,ax,f,new V(val(geom,"tree_x"),0,val(geom,"cut_height")));Map<String,Object>r=evaluate(p,0,val(tm,"cg_height_fraction"),e,0);pass&=(boolean)r.get("screening_pass_excluding_collision");}if(pass)return p;}return fellingAt(1);
    }
    static List<Pose> cycleRaw(double h,double d,double captureFloor){
        List<Pose>r=new ArrayList<>();GripPlan gp=grips(h,d);double mean=gp.mean(),spacing=gp.spacing(),z0=val(geom,"cut_height")+mean;V start=new V(val(geom,"tree_x"),0,z0);double c=minCrouch(start,0,captureFloor,spacing);
        for(int t=0;t<=90;t+=3){c=minCrouch(start,t,c,spacing);String key=t==0?"capture":t==45?"tilt45":t==90?"horizontal":"rotate_"+t;Pose p=new Pose(key,"Поворот дерева "+t+"°","rotation",h,d,t,start,c,t==0?cutSaw(d):-1);r.add(p);
            if(t==0&&cutSaw(d)>=0){int active=cutSaw(d);List<Saw>stowed=saws(c,-1);for(int j=1;j<=5;j++){Pose retract=new Pose("retract_"+j,"Уборка пилы при удержании дерева","saw_retraction",h,d,0,start,c,-1);List<Saw>sw=new ArrayList<>(stowed);Saw a=p.saws.get(active),b=stowed.get(active);double f=j/5.0;sw.set(active,new Saw(a.name,a.side,a.center.mul(1-f).add(b.center.mul(f)),a.axis.mul(1-f).add(b.axis.mul(f)).unit(),f<1,a.radius,a.hub,a.mass));retract.saws=sw;r.add(retract);}}
        }
        double crownR=val(geom,"crown_radius_fraction")*h,crownS=val(geom,"crown_base_fraction")*h,rb=.5*val(tm,"cut_to_dbh_ratio")*d;
        int n=Math.max(1,(int)Math.ceil((z0-crownR)/.1));
        for(int j=1;j<=n;j++){double z=z0+(crownR-z0)*j/n;V mid=new V(val(geom,"tree_x"),0,z);c=minCrouch(mid,90,c,spacing);String key=j==n?"crown_contact":"lower_"+j;r.add(new Pose(key,"Снижение дерева","lowering",h,d,90,mid,c,-1));}
        double target=Math.toDegrees(Math.atan2(crownS,crownR-rb)),yc=crownS-mean;int steps=12;
        for(int j=1;j<=steps;j++){double theta=90+(target-90)*j/steps,a=Math.toRadians(theta);V mid=new V(val(geom,"tree_x"),yc-(crownS-mean)*Math.sin(a)-crownR*Math.cos(a),crownR*Math.sin(a)+(mean-crownS)*Math.cos(a));c=minCrouch(mid,theta,c,spacing);r.add(new Pose(j==steps?"placement":"contact_tilt_"+j,"Идеальная укладка: комель и крона","contact_geometry",h,d,theta,mid,c,-1));}
        Pose end=r.get(r.size()-1);for(int j=1;j<=4;j++){Pose p=new Pose(j==4?"release":"handoff_"+j,"Передача веса на грунт","handoff",h,d,end.theta,end.mid,end.c,-1);p.handShare=1-j/4.0;p.held=j<4;r.add(p);}return r;
    }
    static boolean upperScenarioPass(Pose p,double mass){
        Env level=new Env("posture_search",0,"X",ZERO,ZERO);
        for(int ci=0;ci<2;ci++)for(int fs:new int[]{-1,1}){Map<String,Object>r=evaluate(p,mass,range(tm,"cg_height_fraction_range",ci),level,fs*val(budget,"feed_force"));if(!(boolean)r.get("screening_pass_excluding_collision"))return false;}
        if(p.key.equals("capture"))for(Map<String,Object>r:captureCutCases(p,mass))if(!(boolean)r.get("screening_pass_excluding_collision"))return false;return true;
    }
    static List<Map<String,Object>> captureCutCases(Pose p,double mass){
        List<Map<String,Object>>cases=new ArrayList<>();for(String ax:List.of("X","Y"))for(int sign:new int[]{-1,1}){V force=(ax.equals("X")?EX:EY).mul(sign*val(budget,"cut_reaction_force"));Env e=new Env("capture_cut_"+ax+"_"+sign,0,ax,force,new V(val(geom,"tree_x"),0,val(geom,"cut_height")));Map<String,Object>r=evaluate(p,mass,range(tm,"cg_height_fraction_range",1),e,0);r.put("external_cut_force_N",force.out());r.put("load_path",p.activeSaw==1?"left_shin_saw":"right_shin_saw");r.put("interpretation","Conservative rooted-tree combination: hands carry full factored tree weight while residual root connection transmits an independent 5kN horizontal cutting reaction; not a dynamic cutting model.");cases.add(r);}return cases;
    }
    static List<Pose> cycle(double h,double d){
        String cacheKey=h+":"+d;if(cycleCache.containsKey(cacheKey))return cycleCache.get(cacheKey);
        List<Pose>original=cycleRaw(h,d,0),chosen=original;double initial=original.get(0).c,selected=1,upper=massBound(h,d,1);boolean found=false;
        for(double c=initial;c<=1.000001;c+=.005){double candidate=Math.min(1,c);Pose capture=new Pose("capture","Поиск рабочей позы","rotation",h,d,0,original.get(0).mid,candidate,cutSaw(d));if(!upperScenarioPass(capture,upper))continue;
            List<Pose>trial=cycleRaw(h,d,candidate);boolean ok=true;for(Pose p:trial)if(!upperScenarioPass(p,upper)){ok=false;break;}if(ok){chosen=trial;selected=candidate;found=true;break;}}
        if(!found){chosen=cycleRaw(h,d,1);boolean ok=true;for(Pose p:chosen)if(!upperScenarioPass(p,upper)){ok=false;break;}found=ok;selected=1;}
        Env e=new Env("level",0,"X",ZERO,ZERO);Pose first=original.get(0),last=chosen.get(0);Map<String,Object>o=evaluate(first,nominalMass(h,d),val(tm,"cg_height_fraction"),e,0),n=evaluate(last,nominalMass(h,d),val(tm,"cg_height_fraction"),e,0),ou=evaluate(first,upper,range(tm,"cg_height_fraction_range",1),e,0),nu=evaluate(last,upper,range(tm,"cg_height_fraction_range",1),e,0);
        double cutPeak=0;for(Map<String,Object>cc:captureCutCases(last,upper))cutPeak=Math.max(cutPeak,val(obj(cc.get("design_ground_contact")),"peak_pressure_kPa"));
        postureDiagnostics.add(map("height_m",h,"dbh_m",d,"original_capture_crouch",initial,"selected_capture_crouch",selected,"whole_cycle_upper_force_scenarios_pass",found,"original_nominal_peak_pressure_kPa",val(obj(o.get("design_ground_contact")),"peak_pressure_kPa"),"selected_nominal_peak_pressure_kPa",val(obj(n.get("design_ground_contact")),"peak_pressure_kPa"),"original_upper_peak_pressure_kPa",val(obj(ou.get("design_ground_contact")),"peak_pressure_kPa"),"selected_upper_peak_pressure_kPa",val(obj(nu.get("design_ground_contact")),"peak_pressure_kPa"),"selected_upper_capture_cut_peak_pressure_kPa",cutPeak,"original_robot_cg_m",o.get("robot_cg_m"),"selected_robot_cg_m",n.get("robot_cg_m"),"selection","Scan crouch in 0.005 steps, then c=1. Check complete sampled trajectory at upper mass, CG ends .32/.45, internal feed ±16kN. Additionally capture with ±5kN external cutting reaction in X/Y. Level ground; geometry-ground collisions are a separate gate."));
        cycleCache.put(cacheKey,chosen);return chosen;
    }
    static List<Mass> masses(Pose p,String stage){
        List<Mass>r=new ArrayList<>();boolean powered=!stage.equals("A"),equipped=stage.equals("C");
        for(int i=0;i<2;i++){
            String side=i==0?"right_":"left_";IK l=p.legs[i],a=p.arms[i];
            r.add(new Mass(side+"foot",val(massInput,"feet_pair")/2,vec(arr(geom.get("feet_centers")).get(i))));
            r.add(new Mass(side+"shin",val(massInput,"shins_pair")/2,midpoint(l.middle,l.distal)));
            r.add(new Mass(side+"thigh",val(massInput,"thighs_pair")/2,midpoint(l.proximal,l.middle)));
            r.add(new Mass(side+"upper_arm",val(massInput,"upper_arm_each"),midpoint(a.proximal,a.middle)));
            r.add(new Mass(side+"forearm",val(massInput,"forearm_each"),midpoint(a.middle,a.distal)));
            r.add(new Mass(side+"shoulder_drive",val(massInput,"shoulder_drive_each"),a.proximal));
            r.add(new Mass(side+"elbow_drive",val(massInput,"elbow_drive_each"),a.middle));
            if(equipped)r.add(new Mass(side+"gripper",val(massInput,"gripper_each"),a.distal));
        }
        for(String k:List.of("pelvis","torso","powerpack","operator_cab","sensor_head","hydraulic_reserve")){
            if(!powered&&(k.equals("powerpack")||k.equals("hydraulic_reserve")))continue;
            r.add(new Mass(k,val(massInput,k),k.equals("sensor_head")?headCenter(p.c):body(vec(offsets.get(k)),p.c)));
        }
        if(equipped)for(Saw s:p.saws)r.add(new Mass(s.name,s.mass,s.center));return r;
    }
    static double totalMass(List<Mass>a){double m=0;for(Mass b:a)m+=b.m;return m;}
    static V cg(List<Mass>a){V r=ZERO;double m=0;for(Mass b:a){r=r.add(b.c.mul(b.m));m+=b.m;}return r.mul(1/m);}
    static double treeMass(double h,double d,double form,double density,double crown){return Math.PI/4*d*d*h*form*density*(1+crown);}
    static double nominalMass(double h,double d){return treeMass(h,d,val(tm,"form_factor"),val(tm,"density"),val(tm,"crown_mass_fraction"));}
    static double massBound(double h,double d,int bound){return treeMass(h,d,range(tm,"form_factor_range",bound),range(tm,"density_range",bound),range(tm,"crown_mass_fraction_range",bound));}
    static V gravity(Env e){double a=Math.toRadians(e.slopeDeg);return new V(e.slopeAxis.equals("X")?G*Math.sin(a):0,e.slopeAxis.equals("Y")?G*Math.sin(a):0,-G*Math.cos(a));}
    static List<Force> robotForces(List<Mass>mass,Env e){List<Force>f=new ArrayList<>();V g=gravity(e);for(Mass m:mass)f.add(new Force(m.id,g.mul(m.m),m.c));return f;}
    static V[] handReactions(Pose p,double mass,double cgFraction,Env e,double feed){
        if(Math.abs(p.s2-p.s1)<1e-10)return new V[]{ZERO,ZERO};
        V force=gravity(e).mul(mass*kdyn*p.handShare);V total=force.mul(-1);double lambda=(cgFraction*p.h-p.s1)/(p.s2-p.s1);
        V perp=force.sub(p.u.mul(force.dot(p.u)));V r2=perp.mul(-lambda).add(p.u.mul(total.dot(p.u)/2-feed*p.handShare)),r1=total.sub(r2);
        V residual=r1.add(r2).add(force);V moment=p.arms[1].distal.sub(p.arms[0].distal).cross(r2).add(p.treeCG(cgFraction).sub(p.arms[0].distal).cross(force));
        maxForceResidual=Math.max(maxForceResidual,residual.norm());maxMomentResidual=Math.max(maxMomentResidual,moment.norm());equilibriumChecks++;
        return new V[]{r1,r2};
    }
    static Map<String,Object> armDemand(Pose p,int side,V onTree,Env e){
        IK a=p.arms[side];V gr=gravity(e),load=onTree.mul(-1),upper=midpoint(a.proximal,a.middle),fore=midpoint(a.middle,a.distal);
        V shoulder=a.distal.sub(a.proximal).cross(load).add(upper.sub(a.proximal).cross(gr.mul(val(massInput,"upper_arm_each")))).add(fore.sub(a.proximal).cross(gr.mul(val(massInput,"forearm_each")))).add(a.middle.sub(a.proximal).cross(gr.mul(val(massInput,"elbow_drive_each")))).add(a.distal.sub(a.proximal).cross(gr.mul(val(massInput,"gripper_each"))));
        V elbow=a.distal.sub(a.middle).cross(load).add(fore.sub(a.middle).cross(gr.mul(val(massInput,"forearm_each")))).add(a.distal.sub(a.middle).cross(gr.mul(val(massInput,"gripper_each"))));
        V flange=a.distal.sub(a.distal.sub(a.middle).unit().mul(val(geom,"forearm_tool_setback_m")));
        V wrist=a.distal.sub(flange).cross(load.add(gr.mul(val(massInput,"gripper_each"))));
        double axial=Math.abs(onTree.dot(p.u)),radial=onTree.sub(p.u.mul(onTree.dot(p.u))).norm();
        double su=shoulder.norm()/val(budget,"shoulder_moment_budget"),eu=elbow.norm()/val(budget,"elbow_moment_budget"),wu=wrist.norm()/val(budget,"wrist_moment_budget"),gu=onTree.norm()/val(budget,"grip_force_budget");
        return map("side",side==0?"right_lower":"left_upper","reaction_on_tree_N",onTree.out(),"reaction_norm_N",onTree.norm(),"axial_force_N",axial,"radial_force_N",radial,"minimum_clamp_normal_for_mu_N",axial/val(budget,"grip_friction_coefficient_assumed"),"shoulder_moment_vector_Nm",shoulder.out(),"shoulder_moment_Nm",shoulder.norm(),"elbow_moment_vector_Nm",elbow.out(),"elbow_moment_Nm",elbow.norm(),"wrist_flange_m",flange.out(),"wrist_moment_vector_Nm",wrist.out(),"wrist_moment_Nm",wrist.norm(),"shoulder_utilization",su,"elbow_utilization",eu,"wrist_utilization",wu,"grip_utilization",gu,"max_utilization",Math.max(wu,Math.max(su,Math.max(eu,gu))));
    }
    static Map<String,Object> stability(List<Force>loads,boolean singleFoot){
        double xmin=-footL/2,xmax=footL/2,ymin=-footHalfY-footW/2,ymax=singleFoot?-footHalfY+footW/2:footHalfY+footW/2;
        double[][]edge={{1,0,xmax},{-1,0,-xmin},{0,1,ymax},{0,-1,-ymin}};String[]name={"front","rear","left","right"};List<Object>all=new ArrayList<>();double k=Double.POSITIVE_INFINITY;String weak="none";
        for(int i=0;i<4;i++){
            double restore=0,overturn=0;for(Force f:loads){double n=-f.f.z,m=(edge[i][0]*f.p.x+edge[i][1]*f.p.y-edge[i][2])*n+f.p.z*(edge[i][0]*f.f.x+edge[i][1]*f.f.y);if(m>0)overturn+=m;else restore-=m;}
            double ratio=overturn>1e-10?restore/overturn:Double.POSITIVE_INFINITY;if(ratio<k){k=ratio;weak=name[i];}all.add(map("edge",name[i],"restoring_Nm",restore,"overturning_Nm",overturn,"ratio",ratio));
        }
        return map("minimum_ratio",k,"weakest_edge",weak,"target_ratio",val(budget,"tip_factor_min"),"pass",k>=val(budget,"tip_factor_min"),"single_right_foot",singleFoot,"support_bounds_m",List.of(xmin,xmax,ymin,ymax),"edges",all);
    }
    static Map<String,Object> contact(List<Force>loads){
        V f=ZERO,m=ZERO;for(Force a:loads){f=f.add(a.f);m=m.add(a.p.cross(a.f));}double n=-f.z,x=m.y/n,y=-m.x/n;
        double rr=n*(1-y/footHalfY)/2,rl=n-rr;double fx=-f.x,fy=-f.y,deltaFx=(-m.z-x*fy)/footHalfY;double[]r={rr,rl},rx={(fx+deltaFx)/2,(fx-deltaFx)/2};
        List<Object>feet=new ArrayList<>();double peak=0,maxMu=0,minR=Math.min(rr,rl);boolean valid=n>0&&minR>=0&&Math.abs(x)<footL/2;
        V contactSum=ZERO,contactMoment=ZERO;
        for(int i=0;i<2;i++){
            double actualRy=n>0?fy*r[i]/n:0,e=Math.abs(x),length=footL,pmax,pmin;
            if(r[i]<0||e>=footL/2){pmax=Double.POSITIVE_INFINITY;pmin=0;length=0;}
            else if(e<=footL/6){pmax=r[i]/(footL*footW)*(1+6*e/footL);pmin=r[i]/(footL*footW)*(1-6*e/footL);}
            else {length=3*(footL/2-e);pmax=2*r[i]/(footW*length);pmin=0;}
            double mu=r[i]>0?Math.hypot(rx[i],actualRy)/r[i]:Double.POSITIVE_INFINITY;V reaction=new V(rx[i],actualRy,r[i]),point=new V(x,i==0?-footHalfY:footHalfY,0);contactSum=contactSum.add(reaction);contactMoment=contactMoment.add(point.cross(reaction));
            peak=Math.max(peak,pmax/1000);maxMu=Math.max(maxMu,mu);feet.add(map("side",i==0?"right":"left","normal_N",r[i],"reaction_N",reaction.out(),"cop_m",point.out(),"compressed_length_m",length,"width_m",footW,"peak_pressure_kPa",pmax/1000,"minimum_pressure_kPa",pmin/1000,"required_friction",mu));
        }
        double rf=contactSum.add(f).norm(),rm=contactMoment.add(m).norm();maxContactForceResidual=Math.max(maxContactForceResidual,rf);maxContactMomentResidual=Math.max(maxContactMomentResidual,rm);
        return map("ground_normal_N",n,"total_force_N",f.out(),"cop_xy_m",List.of(x,y),"feet",feet,"full_foot_area_m2",footArea,"average_pressure_kPa",n/footArea/1000,"peak_pressure_kPa",peak,"minimum_foot_normal_N",minR,"contact_model_valid",valid,"pressure_pass",valid&&peak<=val(budget,"soil_pressure_limit_kpa"),"maximum_required_friction",maxMu,"friction_pass",valid&&maxMu<=val(budget,"friction_coefficient"),"force_residual_N",rf,"moment_residual_Nm",rm,"model","Two foot centers share lateral load; same longitudinal COP. Linear pressure on full contact, triangular after lift-off. Tangential reactions also balance yaw. No lateral pressure distribution, soil yielding or contact compliance.");
    }
    static List<Object> legDemands(Pose p,List<Mass>ms,Env e,Map<String,Object> contact){
        List<Object>r=new ArrayList<>();V grav=gravity(e);
        for(int i=0;i<2;i++){
            IK l=p.legs[i];String side=i==0?"right":"left";Map<String,Object>cf=obj(arr(contact.get("feet")).get(i));V rf=vec(cf.get("reaction_N")),cp=vec(cf.get("cop_m"));V[]joints={l.distal,l.middle,l.proximal};String[]jn={"ankle","knee","hip"};Map<String,Object>one=map("side",side);double worst=0;
            for(int j=0;j<3;j++){
                V torque=cp.sub(joints[j]).cross(rf);
                for(Mass m:ms){boolean foot=m.id.equals(side+"_foot"),shin=m.id.equals(side+"_shin"),thigh=m.id.equals(side+"_thigh"),saw=m.id.equals(i==0?"large_right":"small_left");if(foot||(j>=1&&(shin||saw))||(j>=2&&thigh))torque=torque.add(m.c.sub(joints[j]).cross(grav.mul(m.m)));}
                int sawSide=p.activeSaw==1?1:0;if(i==sawSide&&j>=1&&e.name.contains("cut"))torque=torque.add(e.extraPoint.sub(joints[j]).cross(e.extraForce));
                one.put(jn[j]+"_moment_vector_Nm",torque.out());one.put(jn[j]+"_moment_Nm",torque.norm());double utilization=torque.norm()/val(budget,jn[j]+"_moment_budget");one.put(jn[j]+"_utilization",utilization);worst=Math.max(worst,utilization);
            }
            one.put("max_utilization",worst);r.add(one);
        }return r;
    }
    static Map<String,Object> evaluate(Pose p,double mass,double com,Env e,double feed){
        List<Mass>ms=masses(p,"C");List<Force>fact=robotForces(ms,e),actual=robotForces(ms,e);V tpos=p.treeCG(com),treeGravity=gravity(e).mul(mass*p.handShare);
        if(p.hasTree&&p.handShare>0){fact.add(new Force("carried_tree",treeGravity.mul(kdyn),tpos));actual.add(new Force("carried_tree",treeGravity,tpos));}
        if(e.extraForce.norm()>0){fact.add(new Force("external_reaction",e.extraForce,e.extraPoint));actual.add(new Force("external_reaction",e.extraForce,e.extraPoint));}
        V[]reactions=p.hasTree?handReactions(p,mass,com,e,feed):new V[]{ZERO,ZERO};List<Object>arms=new ArrayList<>();double util=0;
        for(int i=0;i<2;i++){Map<String,Object>a=armDemand(p,i,reactions[i],e);arms.add(a);util=Math.max(util,val(a,"max_utilization"));}
        Map<String,Object>dc=contact(fact),ac=contact(actual),st=stability(fact,false);List<Object>legs=legDemands(p,ms,e,dc);double legUtil=0;for(Object l:legs)legUtil=Math.max(legUtil,val(obj(l),"max_utilization"));
        V mc=cg(ms);double supported=mass*p.handShare;V combined=mc.mul(totalMass(ms)).add(tpos.mul(supported)).mul(1/(totalMass(ms)+supported));
        boolean basic=p.reachable()&&util<=1&&legUtil<=1&&(boolean)st.get("pass")&&(boolean)dc.get("pressure_pass")&&(boolean)dc.get("friction_pass");
        return map("key",p.key,"phase",p.phase,"height_m",p.h,"dbh_m",p.d,"theta_deg",p.theta,"crouch",p.c,"midpoint_m",p.mid.out(),"tree_butt_m",p.butt.out(),"tree_cg_m",tpos.out(),"tree_mass_kg",mass,"tree_cg_fraction",com,"hand_load_fraction",p.handShare,"environment",e.name,"slope_deg",e.slopeDeg,"slope_axis",e.slopeAxis,"feed_force_N",feed,"robot_mass_kg",totalMass(ms),"robot_cg_m",mc.out(),"supported_actual_mass_kg",totalMass(ms)+supported,"supported_actual_cg_m",combined.out(),"arms",arms,"legs",legs,"max_arm_utilization",util,"max_leg_utilization",legUtil,"feet_stability",st,"design_ground_contact",dc,"actual_ground_contact",ac,"kinematics_pass",p.reachable(),"tool_envelope_ground_clearance_m",p.lowestTool(),"tool_ground_clearance_pass",p.lowestTool()>=val(geom,"grip_ground_clearance_target")-1e-9,"screening_pass_excluding_collision",basic);
    }
    static Map<String,Object> cadPose(Pose p){
        List<Object>legs=new ArrayList<>(),arms=new ArrayList<>(),saws=new ArrayList<>(),masspoints=new ArrayList<>();for(int i=0;i<2;i++){
            IK l=p.legs[i],a=p.arms[i];String side=i==0?"right":"left";legs.add(map("side",side,"hip_m",l.proximal.out(),"knee_m",l.middle.out(),"ankle_m",l.distal.out(),"reachable",l.reachable));arms.add(map("side",side,"shoulder_m",a.proximal.out(),"elbow_m",a.middle.out(),"grip_m",a.distal.out(),"reach_m",a.reach,"gripper_axis",p.hasTree&&!p.phase.equals("felling")?p.u.out():EZ.out(),"reachable",a.reachable));
        }
        for(Saw s:p.saws)saws.add(map("name",s.name,"side",s.side,"center_m",s.center.out(),"axis",s.axis.out(),"deployed",s.deployed,"radius_m",s.radius,"hub_radius_m",s.hub));
        List<Mass>ms=masses(p,"C");for(Mass m:ms)masspoints.add(map("id",m.id,"mass_kg",m.m,"center_m",m.c.out()));
        return map("key",p.key,"label",p.label,"phase",p.phase,"crouch",p.c,"hip_center_m",hip(p.c).out(),"head_center_m",headCenter(p.c).out(),"torso_pitch_deg",val(geom,"crouch_pitch_deg")*p.c,"legs",legs,"arms",arms,"saws",saws,"tree",p.hasTree?map("height_m",p.h,"dbh_m",p.d,"axis",p.u.out(),"butt_m",p.butt.out(),"midpoint_m",p.mid.out(),"theta_deg",p.theta,"grip_s_m",List.of(p.s1,p.s2),"held",p.held,"hand_load_fraction",p.handShare):null,"mass_points",masspoints,"robot_mass_kg",totalMass(ms),"robot_cg_m",cg(ms).out());
    }
    static Map<String,Object> summarize(String id,List<Pose>poses,double mass,double com,Env env,double feed,List<Object>full){
        double maxArm=0,maxLeg=0,maxShoulder=0,maxElbow=0,maxWrist=0,maxGrip=0,maxHip=0,maxKnee=0,maxAnkle=0,maxDesignPressure=0,maxActualPressure=0,minK=Double.POSITIVE_INFINITY,minClearance=Double.POSITIVE_INFINITY,maxMu=0,maxC=0;String worstArm="",worstGround="",worstStability="";boolean kin=true,basic=true,contact=true,friction=true;
        for(Pose p:poses){Map<String,Object>r=evaluate(p,mass,com,env,feed);if(full!=null){r.put("case_id",id);full.add(r);}double u=val(r,"max_arm_utilization"),pressure=val(obj(r.get("design_ground_contact")),"peak_pressure_kPa"),k=val(obj(r.get("feet_stability")),"minimum_ratio");if(u>maxArm){maxArm=u;worstArm=p.key;}if(pressure>maxDesignPressure){maxDesignPressure=pressure;worstGround=p.key;}if(k<minK){minK=k;worstStability=p.key;}maxActualPressure=Math.max(maxActualPressure,val(obj(r.get("actual_ground_contact")),"peak_pressure_kPa"));maxLeg=Math.max(maxLeg,val(r,"max_leg_utilization"));minClearance=Math.min(minClearance,p.lowestTool());maxC=Math.max(maxC,p.c);maxMu=Math.max(maxMu,val(obj(r.get("design_ground_contact")),"maximum_required_friction"));kin&=p.reachable();basic&=(boolean)r.get("screening_pass_excluding_collision");contact&=(boolean)obj(r.get("design_ground_contact")).get("contact_model_valid");friction&=(boolean)obj(r.get("design_ground_contact")).get("friction_pass");
            for(Object aa:arr(r.get("arms"))){Map<String,Object>a=obj(aa);maxShoulder=Math.max(maxShoulder,val(a,"shoulder_moment_Nm"));maxElbow=Math.max(maxElbow,val(a,"elbow_moment_Nm"));maxWrist=Math.max(maxWrist,val(a,"wrist_moment_Nm"));maxGrip=Math.max(maxGrip,val(a,"reaction_norm_N"));}
            for(Object ll:arr(r.get("legs"))){Map<String,Object>l=obj(ll);maxHip=Math.max(maxHip,val(l,"hip_moment_Nm"));maxKnee=Math.max(maxKnee,val(l,"knee_moment_Nm"));maxAnkle=Math.max(maxAnkle,val(l,"ankle_moment_Nm"));}
        }
        Pose p=poses.get(0),end=poses.stream().filter(x->x.key.equals("placement")).findFirst().orElse(poses.get(poses.size()-1));double rb=.5*val(tm,"cut_to_dbh_ratio")*p.d,rc=val(geom,"crown_radius_fraction")*p.h,sa=val(geom,"crown_base_fraction")*p.h;V lowestButt=end.butt.add(new V(0,Math.cos(Math.toRadians(end.theta)),-Math.sin(Math.toRadians(end.theta))).mul(rb));V lowestCrown=end.butt.add(end.u.mul(sa)).add(new V(0,Math.cos(Math.toRadians(end.theta)),-Math.sin(Math.toRadians(end.theta))).mul(rc));
        boolean policy=p.h<=val(budget,"hold_max_height")&&p.d<=val(budget,"hold_max_dbh")&&massBound(p.h,p.d,1)<=val(budget,"hold_max_upper_mass");
        double rcrown=mass*G*(end.treeCG(com).y-lowestButt.y)/(lowestCrown.y-lowestButt.y),rbutt=mass*G-rcrown;
        if(Math.abs(env.slopeDeg)<1e-12&&feed==0){
            Env level=new Env("handoff_balance",0,"X",ZERO,ZERO);V[]r=handReactions(end,mass,com,level,0);maxIdealContactHeightResidual=Math.max(maxIdealContactHeightResidual,Math.max(Math.abs(lowestButt.z),Math.abs(lowestCrown.z)));
            for(double fraction:new double[]{0,.25,.5,.75,1}){V f1=r[0].mul((1-fraction)/kdyn),f2=r[1].mul((1-fraction)/kdyn),fb=EZ.mul(fraction*rbutt),fc=EZ.mul(fraction*rcrown),weight=EZ.mul(-mass*G);V force=f1.add(f2).add(fb).add(fc).add(weight);V moment=end.arms[0].distal.cross(f1).add(end.arms[1].distal.cross(f2)).add(lowestButt.cross(fb)).add(lowestCrown.cross(fc)).add(end.treeCG(com).cross(weight));maxHandoffForceResidual=Math.max(maxHandoffForceResidual,force.norm());maxHandoffMomentResidual=Math.max(maxHandoffMomentResidual,moment.norm());}
        }
        return map("case_id",id,"height_m",p.h,"dbh_m",p.d,"mass_kg",mass,"mass_low_kg",massBound(p.h,p.d,0),"mass_high_kg",massBound(p.h,p.d,1),"cg_fraction_H",com,"grip_lower_s_m",p.s1,"grip_upper_s_m",p.s2,"grip_spacing_m",p.s2-p.s1,"grip_geometry_valid",grips(p.h,p.d).valid,"environment",env.name,"feed_force_N",feed,"cut_diameter_m",p.d*val(tm,"cut_to_dbh_ratio"),"selected_saw",cutSaw(p.d)==1?"small_left":cutSaw(p.d)==0?"large_right":"outside_cut_target","cut_geometry_pass",cutSaw(p.d)>=0,"holding_policy_pass",policy,"max_arm_utilization",maxArm,"max_leg_utilization",maxLeg,"max_shoulder_moment_Nm",maxShoulder,"max_elbow_moment_Nm",maxElbow,"max_wrist_moment_Nm",maxWrist,"max_grip_force_N",maxGrip,"max_hip_moment_Nm",maxHip,"max_knee_moment_Nm",maxKnee,"max_ankle_moment_Nm",maxAnkle,"min_feet_stability_ratio",minK,"max_design_foot_pressure_kPa",maxDesignPressure,"max_actual_foot_pressure_kPa",maxActualPressure,"maximum_required_friction",maxMu,"rotation_and_lowering_kinematics_pass",kin,"contact_model_valid_throughout",contact,"friction_pass",friction,"min_tool_ground_clearance_m",minClearance,"tool_ground_clearance_pass",minClearance>=val(geom,"grip_ground_clearance_target")-1e-9,"max_crouch",maxC,"capture_crouch",p.c,"placement_theta_deg",end.theta,"placement_crouch",end.c,"ideal_butt_contact_m",lowestButt.out(),"ideal_crown_contact_m",lowestCrown.out(),"ground_handoff_butt_reaction_N",rbutt,"ground_handoff_crown_reaction_N",rcrown,"ground_handoff_reactions_positive",rbutt>=0&&rcrown>=0,"worst_arm_pose",worstArm,"worst_ground_pressure_pose",worstGround,"worst_stability_pose",worstStability,"screened_cycle_pass_excluding_collision",basic,"screened_envelope_pass",basic&&policy&&cutSaw(p.d)>=0&&minClearance>=val(geom,"grip_ground_clearance_target")-1e-9,"physical_ground_placement_validated",false,"note","Ground handoff uses ideal rigid crown contacts. A sampled kinematic/quasi-static pass does not validate continuous collisions, flexible branches, real soil or operational safety.");
    }
    static void csv(Path path,List<String>keys,List<?>objects)throws IOException{
        StringBuilder b=new StringBuilder(String.join(",",keys)).append('\n');for(Object oo:objects){Map<String,Object>o=obj(oo);for(int i=0;i<keys.size();i++){if(i>0)b.append(',');Object v=o.get(keys.get(i));String s=v==null?"":String.valueOf(v);if(s.contains(",")||s.contains("\"")||s.contains("\n"))b.append('"').append(s.replace("\"","\"\"")).append('"');else b.append(s);}b.append('\n');}Files.writeString(path,b,StandardCharsets.UTF_8);
    }
    static void json(Path path,Object value)throws IOException{Files.writeString(path,Json.write(value,0)+"\n",StandardCharsets.UTF_8);}
    static void load(Path in)throws Exception{
        spec=obj(new Json(Files.readString(in,StandardCharsets.UTF_8)).parse());geom=obj(spec.get("geometry"));budget=obj(spec.get("screening"));tm=obj(spec.get("tree_mass"));massInput=obj(spec.get("masses"));offsets=obj(spec.get("mass_offsets"));sawInput=arr(spec.get("saws"));treeInput=arr(spec.get("tree_cases"));G=val(spec,"g");L1=val(geom,"arm_upper_length");L2=val(geom,"arm_lower_length");LU=val(geom,"leg_upper_length");LL=val(geom,"leg_lower_length");reachMargin=val(geom,"reach_margin");V size=vec(geom.get("foot_dimensions"));footL=size.x;footW=size.y;footArea=2*footL*footW;footHalfY=Math.abs(vec(arr(geom.get("feet_centers")).get(0)).y);kdyn=val(budget,"payload_factor");inputHash=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(in)));
    }
    public static void main(String[] args)throws Exception{
        if(args.length<2)throw new IllegalArgumentException("Usage: java ForesterAnalysis.java design_spec.json results_directory [cad-only]");Path in=Path.of(args[0]),out=Path.of(args[1]);Files.createDirectories(out);load(in);
        Map<String,Object>bt=treeInput.stream().map(ForesterAnalysis::obj).filter(x->x.get("id").equals(spec.get("baseline_tree_id"))).findFirst().orElseThrow();double bh=val(bt,"height"),bd=val(bt,"dbh"),bm=nominalMass(bh,bd),com=val(tm,"cg_height_fraction");List<Pose>baseline=cycle(bh,bd);List<Object>cad=new ArrayList<>();cad.add(cadPose(neutral()));
        for(Pose p:baseline)if(Set.of("capture","tilt45","horizontal","crown_contact","placement","release").contains(p.key))cad.add(cadPose(p));cad.add(cadPose(felling()));
        for(Pose p:cycle(8.8,.094))if(p.key.equals("capture")||p.key.equals("placement")){Map<String,Object>small=cadPose(p);small.put("key","small_"+p.key);small.put("label","Малая сосна 8,8м: "+p.label);cad.add(small);}
        json(out.resolve("cad_poses.json"),map("revision",spec.get("revision"),"input_sha256",inputHash,"units","m,kg,degrees","poses",cad));System.out.println("Wrote CAD poses: "+out.resolve("cad_poses.json"));if(args.length>2&&args[2].equals("cad-only"))return;
        Env level=new Env("level",0,"X",ZERO,ZERO);List<Object>allPoses=new ArrayList<>(),cases=new ArrayList<>(),sensitivity=new ArrayList<>(),stages=new ArrayList<>(),massSchedule=new ArrayList<>(),stress=new ArrayList<>(),youngCutCases=new ArrayList<>();
        for(String stage:List.of("A","B","C")){Pose p=neutral();List<Mass>ms=masses(p,stage);V center=cg(ms);List<Force>f=robotForces(ms,level);Map<String,Object>contact=contact(f),st=stability(f,false);stages.add(map("stage",stage,"description",stage.equals("A")?"Skeleton, cab and joint drive budgets":stage.equals("B")?"Plus powerpack and hydraulic reserve":"Complete machine, both saws stowed","mass_kg",totalMass(ms),"cg_x_m",center.x,"cg_y_m",center.y,"cg_z_m",center.z,"foot_average_pressure_kPa",val(contact,"average_pressure_kPa"),"foot_peak_pressure_kPa",val(contact,"peak_pressure_kPa"),"stability_ratio",val(st,"minimum_ratio")));
            for(Mass m:ms)massSchedule.add(map("stage",stage,"component",m.id,"mass_kg",m.m,"cg_x_m",m.c.x,"cg_y_m",m.c.y,"cg_z_m",m.c.z));}
        for(Object oo:treeInput){Map<String,Object>t=obj(oo);String id=(String)t.get("id");double h=val(t,"height"),d=val(t,"dbh"),m=nominalMass(h,d);boolean large=h>val(budget,"hold_max_height")||d>val(budget,"hold_max_dbh");
            if(large){cases.add(map("case_id",id,"height_m",h,"dbh_m",d,"mass_kg",m,"mass_low_kg",massBound(h,d,0),"mass_high_kg",massBound(h,d,1),"cut_diameter_m",d*val(tm,"cut_to_dbh_ratio"),"selected_saw",cutSaw(d)==0?"large_right":"outside_cut_target","cut_geometry_pass",cutSaw(d)>=0,"holding_policy_pass",false,"mode",cutSaw(d)>=0?"felling_unheld":"outside_cut_target","screened_envelope_pass",false,"physical_ground_placement_validated",false,"note","Tree weight is excluded from machine load. A fall arrest is not modeled or permitted by this concept."));continue;}
            List<Pose>poses=cycle(h,d);Map<String,Object>r=summarize(id,poses,m,com,level,0,allPoses);r.put("mode","holding_and_ideal_placement");cases.add(r);
            for(int b=0;b<2;b++){Map<String,Object>s=summarize(id,poses,massBound(h,d,b),range(tm,"cg_height_fraction_range",b),level,0,null);s.put("bound_scenario",b==0?"low_mass_low_cg":"high_mass_high_cg");sensitivity.add(s);}
            boolean robust=true;for(int ci=0;ci<2;ci++)for(int fs:new int[]{-1,1}){Map<String,Object>s=summarize(id,poses,massBound(h,d,1),range(tm,"cg_height_fraction_range",ci),level,fs*val(budget,"feed_force"),null);s.put("bound_scenario","high_mass_cg_"+ci+"_feed_"+fs);sensitivity.add(s);robust&=(boolean)s.get("screened_cycle_pass_excluding_collision");}r.put("upper_mass_cg_feed_scenarios_pass",robust);boolean cutOK=true;double cutMax=0;for(Map<String,Object>cc:captureCutCases(poses.get(0),massBound(h,d,1))){cc.put("case_id",id);youngCutCases.add(cc);cutOK&=(boolean)cc.get("screening_pass_excluding_collision");cutMax=Math.max(cutMax,val(obj(cc.get("design_ground_contact")),"peak_pressure_kPa"));}r.put("upper_mass_capture_cut_scenarios_pass",cutOK);r.put("max_upper_capture_cut_pressure_kPa",cutMax);r.put("screened_envelope_pass",(boolean)r.get("screened_envelope_pass")&&robust&&cutOK);
        }
        for(String ax:List.of("X","Y"))for(double angle:new double[]{-10,-5,-3,0,3,5,10}){if(ax.equals("Y")&&angle==0)continue;Env e=new Env("slope_"+ax+"_"+angle,angle,ax,ZERO,ZERO);stress.add(summarize("design_20_25",baseline,bm,com,e,0,null));}
        for(double feed:new double[]{-val(budget,"feed_force"),val(budget,"feed_force")})stress.add(summarize("design_20_25",baseline,bm,com,new Env("internal_feed_"+feed,0,"X",ZERO,ZERO),feed,null));
        stress.add(summarize("design_20_25",baseline,massBound(bh,bd,1),range(tm,"cg_height_fraction_range",1),new Env("upper_mass_cg",0,"X",ZERO,ZERO),0,null));
        for(int fs:new int[]{-1,1})stress.add(summarize("design_20_25",baseline,massBound(bh,bd,1),range(tm,"cg_height_fraction_range",1),new Env("upper_mass_cg_feed_"+fs,0,"X",ZERO,ZERO),fs*val(budget,"feed_force"),null));
        List<Object>fellingCases=new ArrayList<>();Pose fp=felling();
        for(String ax:List.of("X","Y"))for(int sign:new int[]{-1,1})for(String kind:List.of("push","cut")){double force=val(budget,kind.equals("push")?"large_tree_push_force":"cut_reaction_force"),height=val(budget,kind.equals("push")?"large_tree_push_height":"cut_reaction_force") ;if(kind.equals("cut"))height=val(geom,"cut_height");V f=ax.equals("X")?new V(sign*force,0,0):new V(0,sign*force,0);Env e=new Env(kind+"_"+ax+"_"+sign,0,"X",f,new V(val(geom,"tree_x"),0,height));Map<String,Object>r=evaluate(fp,0,com,e,0);r.put("external_force_N",f.out());r.put("application_height_m",height);r.put("tree_weight_on_robot_N",0);r.put("push_joint_path_validated",false);fellingCases.add(r);}
        List<Mass>emptyMass=masses(neutral(),"C");Map<String,Object>single=stability(robotForces(emptyMass,level),true);single.put("note","Neutral COM has not been transferred over the stance foot; this is not a walking analysis.");
        List<Object>baselineFull=new ArrayList<>();for(Pose p:baseline)if(Set.of("capture","tilt45","horizontal","crown_contact","placement","release").contains(p.key))baselineFull.add(evaluate(p,bm,com,level,0));
        Map<String,Object>checks=map("input_sha256",inputHash,"mass_budget_kg",totalMass(emptyMass),"mass_budget_matches_20000",Math.abs(totalMass(emptyMass)-20000)<1e-8,"tree_force_balance_max_residual_N",maxForceResidual,"tree_moment_balance_max_residual_Nm",maxMomentResidual,"ground_force_balance_max_residual_N",maxContactForceResidual,"ground_moment_balance_max_residual_Nm",maxContactMomentResidual,"level_handoff_force_balance_max_residual_N",maxHandoffForceResidual,"level_handoff_moment_balance_max_residual_Nm",maxHandoffMomentResidual,"ideal_ground_contact_max_height_residual_m",maxIdealContactHeightResidual,"link_length_max_residual_m",maxLinkResidual,"equilibrium_checks",equilibriumChecks,"numeric_checks_pass",maxForceResidual<1e-7&&maxMomentResidual<1e-6&&maxContactForceResidual<1e-6&&maxContactMomentResidual<1e-6&&maxLinkResidual<1e-8&&maxHandoffForceResidual<1e-7&&maxHandoffMomentResidual<1e-6&&maxIdealContactHeightResidual<1e-8,"interpretation","Equation and geometry consistency only; not experimental or structural validation.");
        List<String>limitations=List.of("All masses are assigned budgets; CAD envelopes are not filled steel and do not determine these masses.","Quasi-static rigid-body model and selected payload factor 1.3. No impact, acceleration history, cutting vibration, dynamic tree fall, hydraulic pressure transients or structural FEA.","Joint moment and grip force budgets are isotropic targets, not chosen or rated actuators.","Axial grip load sharing is assumed 50/50. The delimbing feed test adds an equal/opposite internal force pair only; feed kinematics and knife reactions are not solved; wrist offset is included in quasi-static joint moments.","Ground model fixes lateral COP at each foot center, making positive-contact tests conservative in lateral direction. Longitudinal pressure is idealized linear/triangular; no lateral pressure gradient, soil yielding or terrain microgeometry.","Final placement requires the retained schematic rigid crown and two ideal ground contacts. It does not apply to a completely delimbed stem. Flexible branches, rolling, release collision, pressure local to the log and time integration are not solved. Ground handoff reactions are verified on level ground only; slope scans do not prove a laid tree will not roll or slide.","Kinematic reach is checked at sampled poses with 3% straight-arm margin, but physical joint travel, hoses, self-collisions and continuous swept volumes need independent CAD checks.","Small trees use higher initial grip points and a shorter spacing chosen before pickup. A 50mm tool-ground envelope margin is checked, not continuous physical collision freedom.","Large trees are never included as carried payload. Extra push/cut forces are separate stability cases; the push joint load path and directed-cut geometry remain to be designed.","Standing on two feet is evaluated. Single-foot neutral check is deliberately not a gait proof.","Tree mass and CG ranges are selected sensitivities, not local measured confidence intervals. Age limits do not substitute for height, diameter, crown or soil measurements.");
        Map<String,Object>summary=map("project","FORESTER-10 no-outrigger concept","revision",spec.get("revision"),"input_sha256",inputHash,"units","m,kg,N,Nm,kPa,degrees","status","Concept CAD and quasi-static screening. No operational load rating and no validated dynamic ground placement.","assumed_limits",budget,"stage_summaries",stages,"tree_cases",cases,"sensitivity_cases",sensitivity,"baseline_poses",baselineFull,"posture_diagnostics",postureDiagnostics,"stress_cases",stress,"felling_cases",fellingCases,"young_capture_cut_cases",youngCutCases,"single_support_neutral",single,"numerical_checks",checks,"limitations",limitations);
        json(out.resolve("summary.json"),summary);json(out.resolve("pose_sweep.json"),allPoses);json(out.resolve("stress_cases.json"),stress);json(out.resolve("sensitivity_cases.json"),sensitivity);json(out.resolve("felling_cases.json"),fellingCases);json(out.resolve("posture_diagnostics.json"),postureDiagnostics);json(out.resolve("young_capture_cut_cases.json"),youngCutCases);json(out.resolve("numerical_checks.json"),checks);
        csv(out.resolve("mass_schedule.csv"),List.of("stage","component","mass_kg","cg_x_m","cg_y_m","cg_z_m"),massSchedule);csv(out.resolve("stage_summary.csv"),List.of("stage","description","mass_kg","cg_x_m","cg_y_m","cg_z_m","foot_average_pressure_kPa","foot_peak_pressure_kPa","stability_ratio"),stages);
        List<String>caseKeys=List.of("case_id","height_m","dbh_m","mass_kg","mass_low_kg","mass_high_kg","cut_diameter_m","selected_saw","holding_policy_pass","max_arm_utilization","max_leg_utilization","max_shoulder_moment_Nm","max_elbow_moment_Nm","max_wrist_moment_Nm","max_grip_force_N","max_hip_moment_Nm","max_knee_moment_Nm","max_ankle_moment_Nm","min_feet_stability_ratio","max_design_foot_pressure_kPa","max_actual_foot_pressure_kPa","min_tool_ground_clearance_m","capture_crouch","placement_crouch","grip_lower_s_m","grip_upper_s_m","grip_spacing_m","max_upper_capture_cut_pressure_kPa","rotation_and_lowering_kinematics_pass","screened_cycle_pass_excluding_collision","screened_envelope_pass","physical_ground_placement_validated");csv(out.resolve("tree_cases.csv"),caseKeys,cases);
        List<Object>flat=new ArrayList<>();for(Object o:allPoses){Map<String,Object>p=obj(o);V rc=vec(p.get("robot_cg_m")),tc=vec(p.get("tree_cg_m"));Map<String,Object>row=new LinkedHashMap<>(p);row.put("robot_cg_x_m",rc.x);row.put("robot_cg_y_m",rc.y);row.put("robot_cg_z_m",rc.z);row.put("tree_cg_x_m",tc.x);row.put("tree_cg_y_m",tc.y);row.put("tree_cg_z_m",tc.z);row.put("foot_peak_pressure_kPa",val(obj(p.get("design_ground_contact")),"peak_pressure_kPa"));row.put("feet_stability_ratio",val(obj(p.get("feet_stability")),"minimum_ratio"));flat.add(row);}
        csv(out.resolve("pose_sweep.csv"),List.of("case_id","key","phase","height_m","dbh_m","tree_mass_kg","theta_deg","crouch","hand_load_fraction","robot_cg_x_m","robot_cg_y_m","robot_cg_z_m","tree_cg_x_m","tree_cg_y_m","tree_cg_z_m","max_arm_utilization","max_leg_utilization","foot_peak_pressure_kPa","feet_stability_ratio","tool_envelope_ground_clearance_m","screening_pass_excluding_collision"),flat);
        System.out.println("Robot mass "+totalMass(emptyMass)+" kg; numerical checks "+checks.get("numeric_checks_pass"));for(Object oo:cases){Map<String,Object>r=obj(oo);System.out.println(r.get("case_id")+" m="+r.get("mass_kg")+" arm="+r.get("max_arm_utilization")+" K="+r.get("min_feet_stability_ratio")+" p="+r.get("max_design_foot_pressure_kPa")+" clearance="+r.get("min_tool_ground_clearance_m")+" envelope="+r.get("screened_envelope_pass"));}
    }
    /** Small strict JSON parser/serializer for the public design specification. */
    static final class Json {
        final String s;int i;
        Json(String s){this.s=s;}
        Object parse(){Object v=value();ws();if(i!=s.length())throw new IllegalArgumentException("Trailing JSON");return v;}
        void ws(){while(i<s.length()&&Character.isWhitespace(s.charAt(i)))i++;}
        char take(){return s.charAt(i++);}
        Object value(){ws();char c=s.charAt(i);if(c=='{')return object();if(c=='[')return array();if(c=='"')return string();if(s.startsWith("true",i)){i+=4;return true;}if(s.startsWith("false",i)){i+=5;return false;}if(s.startsWith("null",i)){i+=4;return null;}int a=i;while(i<s.length()&&"-+0123456789.eE".indexOf(s.charAt(i))>=0)i++;if(a==i)throw new IllegalArgumentException("Bad JSON at "+i);return Double.valueOf(s.substring(a,i));}
        Object object(){take();Map<String,Object>m=new LinkedHashMap<>();ws();if(s.charAt(i)=='}'){i++;return m;}while(true){ws();String k=string();ws();if(take()!=':')throw new IllegalArgumentException("Expected colon");m.put(k,value());ws();char c=take();if(c=='}')return m;if(c!=',')throw new IllegalArgumentException("Expected comma");}}
        Object array(){take();List<Object>a=new ArrayList<>();ws();if(s.charAt(i)==']'){i++;return a;}while(true){a.add(value());ws();char c=take();if(c==']')return a;if(c!=',')throw new IllegalArgumentException("Expected comma");}}
        String string(){if(take()!='"')throw new IllegalArgumentException("Expected string");StringBuilder b=new StringBuilder();while(true){char c=take();if(c=='"')return b.toString();if(c=='\\'){char e=take();switch(e){case '"','\\','/'->b.append(e);case 'b'->b.append('\b');case 'f'->b.append('\f');case 'n'->b.append('\n');case 'r'->b.append('\r');case 't'->b.append('\t');case 'u'->{b.append((char)Integer.parseInt(s.substring(i,i+4),16));i+=4;}default->throw new IllegalArgumentException("Escape");}}else b.append(c);}}
        static String write(Object o,int indent){if(o==null)return "null";if(o instanceof String s)return quote(s);if(o instanceof Number n)return Double.isFinite(n.doubleValue())?n.toString():"null";if(o instanceof Boolean)return o.toString();String pad="  ".repeat(indent),child="  ".repeat(indent+1);StringBuilder b=new StringBuilder();if(o instanceof Map<?,?>m){b.append("{\n");boolean first=true;for(var e:m.entrySet()){if(!first)b.append(",\n");b.append(child).append(quote(e.getKey().toString())).append(": ").append(write(e.getValue(),indent+1));first=false;}return b.append('\n').append(pad).append('}').toString();}if(o instanceof List<?>l){if(l.isEmpty())return "[]";boolean simple=l.stream().allMatch(v->!(v instanceof Map)&&!(v instanceof List));b.append(simple?"[":"[\n");for(int j=0;j<l.size();j++){if(j>0)b.append(simple?", ":",\n");if(!simple)b.append(child);b.append(write(l.get(j),indent+1));}if(!simple)b.append('\n').append(pad);return b.append(']').toString();}throw new IllegalArgumentException("Cannot serialize "+o.getClass());}
        static String quote(String s){StringBuilder b=new StringBuilder("\"");for(char c:s.toCharArray()){switch(c){case '"'->b.append("\\\"");case '\\'->b.append("\\\\");case '\n'->b.append("\\n");case '\r'->b.append("\\r");case '\t'->b.append("\\t");default->{if(c<32)b.append(String.format("\\u%04x",(int)c));else b.append(c);}}}return b.append('"').toString();}
    }
}
