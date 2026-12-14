import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.io.*;

/** Reduced-order concept calculation. Java 17+, no runtime dependencies.
 * All physical input is read from ../design_spec.json. Output is not a load rating.
 */
public class ForesterAnalysis {
    static final class V {
        final double x,y,z;
        V(double x,double y,double z){this.x=x;this.y=y;this.z=z;}
        V add(V b){return new V(x+b.x,y+b.y,z+b.z);}
        V sub(V b){return new V(x-b.x,y-b.y,z-b.z);}
        V mul(double a){return new V(a*x,a*y,a*z);}
        double dot(V b){return x*b.x+y*b.y+z*b.z;}
        V cross(V b){return new V(y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x);}
        double norm(){return Math.sqrt(dot(this));}
        V unit(){return mul(1/norm());}
        List<Double> out(){return List.of(x,y,z);}
    }
    record Mass(String id, double m, V c) {}
    record Force(String id, V f, V p) {}
    record Environment(String name,double slope,double inertia,double wind) {}
    record IK(V shoulder,V elbow,V grip,double reach,boolean reachable) {}
    static final V ZERO=new V(0,0,0), EZ=new V(0,0,1);
    static Map<String,Object> spec, limits, tree, armMass, analysis, saw;
    static List<Object> baseMass, shoulderRaw;
    static V gripMid;
    static double g, kdyn,L1,L2,s1,s2,smean,padArea,padX,padY,footArea;
    static double maxForceResidual,maxMomentResidual,maxLinkResidual;
    static int checksEvaluated;

    @SuppressWarnings("unchecked") static Map<String,Object> obj(Object x){return (Map<String,Object>)x;}
    @SuppressWarnings("unchecked") static List<Object> arr(Object x){return (List<Object>)x;}
    static double num(Object x){return ((Number)x).doubleValue();}
    static double val(Map<String,Object> o,String k){return num(o.get(k));}
    static V vec(Object x){List<Object>a=arr(x);return new V(num(a.get(0)),num(a.get(1)),num(a.get(2)));}
    static Map<String,Object> map(Object...pairs){Map<String,Object>m=new LinkedHashMap<>();for(int i=0;i<pairs.length;i+=2)m.put((String)pairs[i],pairs[i+1]);return m;}
    static double[] pair(Object x){List<Object>a=arr(x);return new double[]{num(a.get(0)),num(a.get(1))};}
    static V mid(V a,V b){return a.add(b).mul(.5);}
    static V u(double theta){double t=Math.toRadians(theta);return new V(Math.sin(t),0,Math.cos(t));}
    static V effectiveGravity(Environment e){double a=Math.toRadians(e.slope);return new V(g*Math.sin(a)+e.inertia,0,-g*Math.cos(a));}
    static double treeMass(double h,double d,double f,double rho,double crown){return Math.PI/4*d*d*h*f*rho*(1+crown);}
    static double massNominal(double h,double d){return treeMass(h,d,val(tree,"form_factor"),val(tree,"green_density_kg_m3"),val(tree,"crown_mass_ratio_to_stem"));}
    static double massBound(double h,double d,int index){Map<String,Object>s=obj(tree.get("sensitivity"));return treeMass(h,d,pair(s.get("form_factor"))[index],pair(s.get("green_density_kg_m3"))[index],pair(s.get("crown_mass_ratio_to_stem"))[index]);}
    static V treeCG(double h,double com,double theta){return gripMid.add(u(theta).mul(com*h-smean));}
    static IK arm(int index,double theta){return arm(index,theta,gripMid,0);}
    static IK arm(int index,double theta,V midpoint,double shoulderDrop){
        V sh=vec(shoulderRaw.get(index)).add(new V(0,0,-shoulderDrop));
        V w=midpoint.add(u(theta).mul((index==0?s1:s2)-smean));
        V dvec=w.sub(sh); double d=dvec.norm();
        boolean ok=d<=L1+L2+1e-9 && d>=Math.abs(L1-L2)-1e-9;
        V e=dvec.unit();double a=(L1*L1-L2*L2+d*d)/(2*d);
        V n=new V(0,Math.signum(sh.y),0);V v=n.sub(e.mul(n.dot(e))).unit();
        V elbow=sh.add(e.mul(a)).add(v.mul(Math.sqrt(Math.max(0,L1*L1-a*a))));
        if(ok){maxLinkResidual=Math.max(maxLinkResidual,Math.max(Math.abs(elbow.sub(sh).norm()-L1),Math.abs(w.sub(elbow).norm()-L2)));}
        return new IK(sh,elbow,w,d,ok);
    }
    static List<Mass> masses(double theta,String stage){
        List<Mass>m=new ArrayList<>();
        boolean bare=stage.equals("A");
        for(Object b:baseMass){Map<String,Object>o=obj(b);String id=(String)o.get("name");if(bare&&Set.of("outriggers","powerpack","head_cab","hydraulics_reserve").contains(id))continue;m.add(new Mass(id,val(o,"mass_kg"),vec(o.get("center_m"))));}
        for(int i=0;i<2;i++){
            IK a=arm(i,theta);String p=i==0?"left_":"right_";
            m.add(new Mass(p+"upper",val(armMass,"upper"),mid(a.shoulder,a.elbow)));
            m.add(new Mass(p+"fore",val(armMass,"fore"),mid(a.elbow,a.grip)));
            m.add(new Mass(p+"shoulder_drive",val(armMass,"shoulder_drive"),a.shoulder));
            m.add(new Mass(p+"elbow_drive",val(armMass,"elbow_drive"),a.elbow));
            if(!bare)m.add(new Mass(p+"head",val(armMass,"head"),a.grip));
        }
        if(!bare)m.add(new Mass("leg_saw_carriage",val(saw,"mass_kg"),vec(saw.get(theta==0?"center_deployed_m":"center_stowed_m"))));
        return m;
    }
    static double totalMass(List<Mass>a){return a.stream().mapToDouble(Mass::m).sum();}
    static V cg(List<Mass>a){V s=ZERO;double m=0;for(Mass b:a){s=s.add(b.c.mul(b.m));m+=b.m;}return s.mul(1/m);}
    static List<Force> gravityLoads(List<Mass>m,Environment e){V grav=effectiveGravity(e);List<Force>f=new ArrayList<>();for(Mass b:m)f.add(new Force(b.id,grav.mul(b.m),b.c));return f;}
    static List<Force> treeLoads(double h,double mass,double com,double theta,Environment e,double factor){
        List<Force> f=new ArrayList<>();
        f.add(new Force("tree_weight_inertia",effectiveGravity(e).mul(mass*factor),treeCG(h,com,theta)));
        if(e.wind!=0){V windp=gripMid.add(u(theta).mul(val(analysis,"wind_point_fraction_H")*h-smean));f.add(new Force("wind_on_tree",new V(e.wind,0,0),windp));}
        return f;
    }
    static V[] reactions(double h,double mass,double com,double theta,Environment env,double feed){
        V U=u(theta);V rtot=ZERO,r2perp=ZERO;
        IK a=arm(0,theta);List<Force>loads=treeLoads(h,mass,com,theta,env,kdyn);
        for(Force f:loads){rtot=rtot.sub(f.f);double lam=f.p.sub(a.grip).dot(U)/(s2-s1);V perp=f.f.sub(U.mul(f.f.dot(U)));r2perp=r2perp.sub(perp.mul(lam));}
        V r2=r2perp.add(U.mul(.5*rtot.dot(U))).sub(U.mul(feed));
        V r1=rtot.sub(r2);
        V fcheck=r1.add(r2),mcheck=arm(1,theta).grip.sub(a.grip).cross(r2);
        for(Force f:loads){fcheck=fcheck.add(f.f);mcheck=mcheck.add(f.p.sub(a.grip).cross(f.f));}
        maxForceResidual=Math.max(maxForceResidual,fcheck.norm());maxMomentResidual=Math.max(maxMomentResidual,mcheck.norm());checksEvaluated++;
        return new V[]{r1,r2};
    }
    static Map<String,Object> armDemand(int i,double theta,V reaction,Environment e){
        IK a=arm(i,theta);V grav=effectiveGravity(e);V onArm=reaction.mul(-1);
        V Ms=a.grip.sub(a.shoulder).cross(onArm),Me=a.grip.sub(a.elbow).cross(onArm);
        V upperc=mid(a.shoulder,a.elbow),forec=mid(a.elbow,a.grip);
        Ms=Ms.add(upperc.sub(a.shoulder).cross(grav.mul(val(armMass,"upper"))));
        Ms=Ms.add(forec.sub(a.shoulder).cross(grav.mul(val(armMass,"fore"))));
        Ms=Ms.add(a.elbow.sub(a.shoulder).cross(grav.mul(val(armMass,"elbow_drive"))));
        Ms=Ms.add(a.grip.sub(a.shoulder).cross(grav.mul(val(armMass,"head"))));
        Me=Me.add(forec.sub(a.elbow).cross(grav.mul(val(armMass,"fore"))));
        Me=Me.add(a.grip.sub(a.elbow).cross(grav.mul(val(armMass,"head"))));
        double axial=Math.abs(reaction.dot(u(theta))),radial=reaction.sub(u(theta).mul(reaction.dot(u(theta)))).norm();
        double su=Ms.norm()/val(limits,"shoulder_moment_Nm"),eu=Me.norm()/val(limits,"elbow_moment_Nm"),gu=reaction.norm()/val(limits,"grip_force_N");
        return map("side",i==0?"left_lower":"right_upper","shoulder_m",a.shoulder.out(),"elbow_m",a.elbow.out(),"grip_m",a.grip.out(),"reach_m",a.reach,"reachable",a.reachable,"reaction_on_tree_N",reaction.out(),"reaction_norm_N",reaction.norm(),"axial_force_N",axial,"radial_force_N",radial,"min_friction_normal_N",axial/val(limits,"friction_mu"),"shoulder_moment_vector_Nm",Ms.out(),"shoulder_moment_Nm",Ms.norm(),"elbow_moment_vector_Nm",Me.out(),"elbow_moment_Nm",Me.norm(),"shoulder_utilization",su,"elbow_utilization",eu,"grip_utilization",gu,"max_utilization",Math.max(gu,Math.max(su,eu)));
    }
    static Map<String,Object> stability(List<Force>loads,String support){
        double[]half=pair(obj(spec.get("support_half_extents_m")).get(support));
        List<Object>edges=new ArrayList<>();double kmin=Double.POSITIVE_INFINITY;String weak="none";
        double[][]ns={{1,0},{-1,0},{0,1},{0,-1}};String[]names={"front","rear","left","right"};
        for(int j=0;j<4;j++){
            double restoring=0,overturn=0,edge=j<2?half[0]:half[1];
            for(Force f:loads){double normal=-f.f.z;double mm=(ns[j][0]*f.p.x+ns[j][1]*f.p.y-edge)*normal+f.p.z*(ns[j][0]*f.f.x+ns[j][1]*f.f.y);if(mm>0)overturn+=mm;else restoring-=mm;}
            double ratio=overturn>1e-10?restoring/overturn:Double.POSITIVE_INFINITY;
            if(ratio<kmin){kmin=ratio;weak=names[j];}
            edges.add(map("edge",names[j],"restoring_Nm",restoring,"overturning_Nm",overturn,"ratio",ratio));
        }
        return map("support",support,"minimum_ratio",kmin,"weakest_edge",weak,"target_ratio",val(limits,"stability_factor_min"),"pass",kmin>=val(limits,"stability_factor_min"),"edges",edges);
    }
    static Map<String,Object> contact(List<Force>loads){
        V fsum=ZERO,msum=ZERO;for(Force f:loads){fsum=fsum.add(f.f);msum=msum.add(f.p.cross(f.f));}
        double normal=-fsum.z,x=msum.y/normal,y=-msum.x/normal;
        List<Double>reactions=new ArrayList<>();double peak=0,min=Double.POSITIVE_INFINITY;
        for(Object pp:arr(spec.get("outrigger_pad_centers_m"))){V p=vec(pp);double r=normal/4*(1+Math.signum(p.x)*x/padX+Math.signum(p.y)*y/padY);reactions.add(r);peak=Math.max(peak,r);min=Math.min(min,r);}
        double peakP=peak/padArea/1000,ratio=fsum.x*fsum.x+fsum.y*fsum.y;ratio=Math.sqrt(ratio)/normal;
        return map("ground_normal_N",normal,"ground_horizontal_N",Math.hypot(fsum.x,fsum.y),"resultant_projection_m",List.of(x,y),"pad_reactions_N",reactions,"pad_reaction_sum_residual_N",Math.abs(reactions.stream().mapToDouble(Double::doubleValue).sum()-normal),"minimum_pad_reaction_N",min,"contact_model_valid",min>=0,"contact_lost",min<0,"peak_pad_reaction_N",peak,"pad_area_each_m2",padArea,"average_pad_pressure_kPa",normal/(4*padArea)/1000,"peak_pad_pressure_kPa",peakP,"initial_1m_pad_peak_pressure_kPa",peak/1000,"minimum_pad_side_for_soil_m",Math.sqrt(peak/(val(limits,"ground_allowable_kPa")*1000)),"soil_target_kPa",val(limits,"ground_allowable_kPa"),"pad_pressure_pass",peakP<=val(limits,"ground_allowable_kPa")&&min>=0,"foot_only_average_pressure_kPa",normal/footArea/1000,"sliding_ratio",ratio,"assumed_mu",val(limits,"friction_mu"),"sliding_pass",ratio<=val(limits,"friction_mu"),"sharing_model","Four pads carry all load; equal vertical contact stiffness and rigid frame on one plane give additive reaction split. Feet unloaded. Local soil pressure and pad flexibility not solved.");
    }
    static Map<String,Object> pose(double h,double d,double mass,double com,double theta,Environment e,double feed){
        List<Mass>robot=masses(theta,"B");List<Mass>whole=new ArrayList<>(robot);whole.add(new Mass("tree",mass,treeCG(h,com,theta)));
        V[]r=reactions(h,mass,com,theta,e,feed);Map<String,Object>left=armDemand(0,theta,r[0],e),right=armDemand(1,theta,r[1],e);
        List<Force>fact=gravityLoads(robot,e);fact.addAll(treeLoads(h,mass,com,theta,e,kdyn));
        List<Force>actual=gravityLoads(robot,e);actual.addAll(treeLoads(h,mass,com,theta,e,1));
        Map<String,Object>feet=stability(fact,"feet"),pads=stability(fact,"outriggers"),cf=contact(fact),ca=contact(actual);
        return map("height_m",h,"dbh_m",d,"tree_mass_kg",mass,"com_fraction_H",com,"theta_deg",theta,"environment",e.name,"feed_force_N",feed,"robot_mass_kg",totalMass(robot),"robot_cg_m",cg(robot).out(),"combined_actual_mass_kg",totalMass(whole),"combined_actual_cg_m",cg(whole).out(),"tree_cg_m",treeCG(h,com,theta).out(),"tree_butt_m",gripMid.sub(u(theta).mul(smean)).out(),"arms",List.of(left,right),"max_arm_utilization",Math.max(val(left,"max_utilization"),val(right,"max_utilization")),"feet_stability",feet,"outrigger_stability",pads,"actual_ground_contact",ca,"design_ground_contact",cf,"kinematics_pass",(boolean)left.get("reachable")&&(boolean)right.get("reachable"),"cut_diameter_m",d*val(tree,"butt_to_dbh_ratio"),"cut_geometry_pass",d*val(tree,"butt_to_dbh_ratio")<=val(saw,"cut_diameter_target_m")+1e-10);
    }
    static Map<String,Object> sweep(double h,double d,double mass,double com,Environment e,double feed,List<Object>allPoses){
        double maxUtil=0,maxShoulder=0,maxElbow=0,maxGrip=0,peakActualPressure=0,peakDesignPressure=0,initialPressure=0,reqSide=0;
        double minFeet=Double.POSITIVE_INFINITY,minPads=Double.POSITIVE_INFINITY,minPadReaction=Double.POSITIVE_INFINITY,maxAxial=0,maxFrictionNormal=0;
        double worstAngle=0;String limiting="";boolean reachable=true,slide=true;
        for(int t=0;t<=90;t++){
            Map<String,Object>p=pose(h,d,mass,com,t,e,feed);
            if(allPoses!=null)allPoses.add(p);
            double util=val(p,"max_arm_utilization");if(util>maxUtil){maxUtil=util;worstAngle=t;}
            for(Object aa:arr(p.get("arms"))){Map<String,Object>a=obj(aa);maxShoulder=Math.max(maxShoulder,val(a,"shoulder_moment_Nm"));maxElbow=Math.max(maxElbow,val(a,"elbow_moment_Nm"));maxGrip=Math.max(maxGrip,val(a,"reaction_norm_N"));maxAxial=Math.max(maxAxial,val(a,"axial_force_N"));maxFrictionNormal=Math.max(maxFrictionNormal,val(a,"min_friction_normal_N"));}
            minFeet=Math.min(minFeet,val(obj(p.get("feet_stability")),"minimum_ratio"));minPads=Math.min(minPads,val(obj(p.get("outrigger_stability")),"minimum_ratio"));
            Map<String,Object>ac=obj(p.get("actual_ground_contact")),dc=obj(p.get("design_ground_contact"));
            peakActualPressure=Math.max(peakActualPressure,val(ac,"peak_pad_pressure_kPa"));peakDesignPressure=Math.max(peakDesignPressure,val(dc,"peak_pad_pressure_kPa"));initialPressure=Math.max(initialPressure,val(dc,"initial_1m_pad_peak_pressure_kPa"));reqSide=Math.max(reqSide,val(dc,"minimum_pad_side_for_soil_m"));minPadReaction=Math.min(minPadReaction,val(dc,"minimum_pad_reaction_N"));
            reachable&=(boolean)p.get("kinematics_pass");slide&=(boolean)dc.get("sliding_pass");
        }
        double su=maxShoulder/val(limits,"shoulder_moment_Nm"),eu=maxElbow/val(limits,"elbow_moment_Nm"),gu=maxGrip/val(limits,"grip_force_N");
        limiting=su>=eu&&su>=gu?"shoulder_moment":eu>=gu?"elbow_moment":"grip_resultant_force";
        boolean cut=d*val(tree,"butt_to_dbh_ratio")<=val(saw,"cut_diameter_target_m")+1e-10;
        boolean armPass=maxUtil<=1,stable=minPads>=val(limits,"stability_factor_min"),soil=peakDesignPressure<=val(limits,"ground_allowable_kPa")&&minPadReaction>=0;
        return map("height_m",h,"dbh_m",d,"mass_kg",mass,"com_fraction_H",com,"environment",e.name,"feed_force_N",feed,"cut_diameter_m",d*val(tree,"butt_to_dbh_ratio"),"max_arm_utilization",maxUtil,"worst_arm_angle_deg",worstAngle,"limiting_arm_component",limiting,"max_shoulder_moment_Nm",maxShoulder,"max_elbow_moment_Nm",maxElbow,"max_grip_force_N",maxGrip,"max_axial_grip_force_N",maxAxial,"max_min_friction_normal_N",maxFrictionNormal,"min_feet_stability_ratio",minFeet,"min_outrigger_stability_ratio",minPads,"max_actual_pad_pressure_kPa",peakActualPressure,"max_design_pad_pressure_kPa",peakDesignPressure,"initial_1m_pad_max_design_pressure_kPa",initialPressure,"required_pad_side_m",reqSide,"min_design_pad_reaction_N",minPadReaction,"cut_geometry_pass",cut,"arm_targets_pass",armPass,"outrigger_stability_pass",stable,"soil_pressure_target_pass",soil,"sliding_pass",slide,"rotation_kinematics_pass",reachable,"screened_rotation_pass",cut&&armPass&&stable&&soil&&slide&&reachable,"full_ground_laydown_pass",false);
    }
    static double capacity(double h,double com,String criterion){
        Environment e=new Environment("level_quasistatic",0,0,0);double lo=0,hi=20000;
        for(int it=0;it<32;it++){
            double m=(lo+hi)/2;boolean ok=true;
            for(int t=0;t<=90&&ok;t++){
                Map<String,Object>p=pose(h,0,m,com,t,e,0);
                switch(criterion){
                    case "arms" -> ok=val(p,"max_arm_utilization")<=1;
                    case "feet" -> ok=val(obj(p.get("feet_stability")),"minimum_ratio")>=val(limits,"stability_factor_min");
                    case "outriggers" -> ok=val(obj(p.get("outrigger_stability")),"minimum_ratio")>=val(limits,"stability_factor_min");
                    case "soil" -> ok=(boolean)obj(p.get("design_ground_contact")).get("pad_pressure_pass");
                }
            }
            if(ok)lo=m;else hi=m;
        }
        return lo;
    }
    static Map<String,Object> lowering(){
        List<Object>targets=new ArrayList<>();double lowest=-Double.MAX_VALUE;
        for(int i=0;i<2;i++){
            V sh=vec(shoulderRaw.get(i));V w=gripMid.add(u(90).mul((i==0?s1:s2)-smean));double horizontal2=(w.x-sh.x)*(w.x-sh.x)+(w.y-sh.y)*(w.y-sh.y);double z=sh.z-Math.sqrt((L1+L2)*(L1+L2)-horizontal2);lowest=Math.max(lowest,z);
        }
        for(double z:new double[]{val(analysis,"lowering_midpoint_z_target_m"),.30}){
            V m=new V(gripMid.x,gripMid.y,z);List<Object>as=new ArrayList<>();boolean pass=true;double maxreach=0;
            for(int i=0;i<2;i++){IK a=arm(i,90,m,0);pass&=a.reachable;maxreach=Math.max(maxreach,a.reach);as.add(map("side",i==0?"left":"right","required_shoulder_to_grip_m",a.reach,"available_m",L1+L2,"reachable",a.reachable));}
            targets.add(map("midpoint_z_m",z,"reachable",pass,"arms",as,"minimum_uniform_shoulder_drop_m",Math.max(0,lowest-z),"required_longer_arm_total_length_m",maxreach,"additional_total_arm_length_m",Math.max(0,maxreach-L1-L2)));
        }
        return map("horizontal_midpoint_z_m",gripMid.z,"theoretical_lowest_reachable_midpoint_z_m",lowest,"warning","At the theoretical boundary one arm is straight and singular. A real trajectory needs additional reach and joint margin. Ground and crown contact not modeled.","targets",targets,"full_ground_placement_validated",false,"required_next_revision","Crouching/telescopic/regrasp trajectory with solved leg kinematics, collisions, joint limits, ground contact and recalculated loads.");
    }
    static void csv(Path out,List<String>header,List<List<Object>>rows)throws IOException{
        StringBuilder b=new StringBuilder(String.join(",",header)).append('\n');for(List<Object>r:rows){for(int i=0;i<r.size();i++){if(i>0)b.append(',');Object a=r.get(i);String s=a==null?"":String.valueOf(a);if(s.contains(",")||s.contains("\"")||s.contains("\n"))b.append('"').append(s.replace("\"","\"\"")).append('"');else b.append(s);}b.append('\n');}Files.writeString(out,b,StandardCharsets.UTF_8);
    }
    static void json(Path p,Object x)throws IOException{Files.writeString(p,Json.write(x,0)+"\n",StandardCharsets.UTF_8);}
    public static void main(String[]args)throws Exception{
        if(args.length!=2){System.err.println("Usage: java ForesterAnalysis.java path/to/design_spec.json path/to/results");System.exit(2);}
        Path in=Path.of(args[0]),out=Path.of(args[1]);Files.createDirectories(out);spec=obj(new Json(Files.readString(in,StandardCharsets.UTF_8)).parse());
        limits=obj(spec.get("limits_assumed"));tree=obj(spec.get("tree"));armMass=obj(spec.get("arm_mass_each_kg"));analysis=obj(spec.get("analysis"));saw=obj(spec.get("saw"));baseMass=arr(spec.get("mass_groups"));shoulderRaw=arr(spec.get("shoulders"));
        gripMid=vec(spec.get("grip_midpoint_m"));g=val(spec,"gravity");kdyn=val(limits,"dynamic_load_factor");L1=val(spec,"upper_arm_length_m");L2=val(spec,"forearm_length_m");double[]grips=pair(spec.get("grip_s_m"));s1=grips[0];s2=grips[1];smean=(s1+s2)/2;
        V ps=vec(spec.get("outrigger_pad_size_m"));padArea=ps.x*ps.y;V pc=vec(arr(spec.get("outrigger_pad_centers_m")).get(0));padX=Math.abs(pc.x);padY=Math.abs(pc.y);V fs=vec(spec.get("foot_size_m"));footArea=2*fs.x*fs.y;
        Environment level=new Environment("level_quasistatic",0,0,0);double nominalCom=val(tree,"com_fraction_H");
        List<Object>allPoses=new ArrayList<>(),cases=new ArrayList<>(),bounds=new ArrayList<>(),stages=new ArrayList<>(),stageComponents=new ArrayList<>();
        List<List<Object>>massRows=new ArrayList<>(),stageRows=new ArrayList<>();
        for(String st:List.of("A","B","C")){
            double theta=st.equals("C")?90:0;List<Mass>ms=masses(theta,st);if(st.equals("C")){Map<String,Object>bt=obj(spec.get("baseline_tree"));double h=val(bt,"height_m"),d=val(bt,"dbh_m");ms.add(new Mass("tree",massNominal(h,d),treeCG(h,nominalCom,theta)));}
            V center=cg(ms);double mt=totalMass(ms);String desc=st.equals("A")?"Basic structural frame and arm drives, no equipment":st.equals("B")?"Equipped, saw deployed, both hands on vertical tree axis but no tree mass":"Equipped plus baseline tree at90deg, saw stowed";
            Map<String,Object>ss=map("stage",st,"description",desc,"mass_kg",mt,"actual_cg_m",center.out(),"theta_deg",theta);stages.add(ss);stageRows.add(List.of(st,desc,mt,center.x,center.y,center.z,theta));
            for(Mass m:ms){massRows.add(List.of(st,m.id,m.m,m.c.x,m.c.y,m.c.z));stageComponents.add(map("stage",st,"id",m.id,"mass_kg",m.m,"center_m",m.c.out()));}
        }
        for(Object oo:arr(spec.get("tree_cases"))){Map<String,Object>o=obj(oo);double h=val(o,"height_m"),d=val(o,"dbh_m"),m=massNominal(h,d);Map<String,Object>c=sweep(h,d,m,nominalCom,level,0,allPoses);c.put("mass_low_kg",massBound(h,d,0));c.put("mass_high_kg",massBound(h,d,1));cases.add(c);
            double lowCom=pair(obj(tree.get("sensitivity")).get("com_fraction_H"))[0],highCom=pair(obj(tree.get("sensitivity")).get("com_fraction_H"))[1];
            for(int bound=0;bound<2;bound++){Map<String,Object>b=sweep(h,d,massBound(h,d,bound),bound==0?lowCom:highCom,level,0,null);b.put("scenario",bound==0?"low_mass_low_com":"high_mass_high_com");bounds.add(b);}
        }
        Map<String,Object>bt=obj(spec.get("baseline_tree"));double bh=val(bt,"height_m"),bd=val(bt,"dbh_m"),bm=massNominal(bh,bd);
        List<Object>stress=new ArrayList<>();for(Environment e:List.of(level,new Environment("slope5deg",5,0,0),new Environment("slope10deg",10,0,0),new Environment("slope_minus10deg",-10,0,0),new Environment("adverse_inertia0.5",0,.5,0),new Environment("inertia_minus0.5",0,-.5,0),new Environment("wind5kN_front",0,0,5000),new Environment("wind5kN_rear",0,0,-5000),new Environment("combined_slope10_inertia0.5_wind5kN",10,.5,5000),new Environment("combined_slope_minus10_inertia_minus0.5_wind_minus5kN",-10,-.5,-5000))){stress.add(sweep(bh,bd,bm,nominalCom,e,0,null));}
        stress.add(sweep(bh,bd,bm,nominalCom,level,val(limits,"delimb_feed_force_N"),null));stress.add(sweep(bh,bd,bm,nominalCom,level,-val(limits,"delimb_feed_force_N"),null));
        List<Object>capacities=new ArrayList<>();for(double h:new double[]{10,15,20,25,30,35}){double a=capacity(h,nominalCom,"arms"),f=capacity(h,nominalCom,"feet"),p=capacity(h,nominalCom,"outriggers"),soil=capacity(h,nominalCom,"soil");capacities.add(map("height_m",h,"com_fraction_H",nominalCom,"arm_mass_limit_kg",a,"feet_stability_mass_limit_kg",f,"outrigger_stability_mass_limit_kg",p,"outrigger_limit_is_search_lower_bound",p>19999.9,"soil_mass_limit_kg",soil,"combined_mass_limit_excluding_cut_and_laydown_kg",Math.min(a,Math.min(p,soil)),"ceiling_search_kg",20000));}
        List<Object>baselinePoses=new ArrayList<>();for(Object t:arr(analysis.get("tilt_deg")))baselinePoses.add(pose(bh,bd,bm,nominalCom,num(t),level,0));
        Map<String,Object>checks=map("force_balance_max_residual_N",maxForceResidual,"moment_balance_max_residual_Nm",maxMomentResidual,"ik_link_length_max_residual_m",maxLinkResidual,"evaluated_force_balance_cases",checksEvaluated,"mass_budget_kg",totalMass(masses(0,"B")),"mass_budget_matches_31400_kg",Math.abs(totalMass(masses(0,"B"))-31400)<1e-8,"force_moment_ik_check_pass",maxForceResidual<1e-6&&maxMomentResidual<1e-5&&maxLinkResidual<1e-8,"interpretation","Numerical equation/geometry checks; these do not validate real-machine strength or safety.");
        Map<String,Object>result=map("project","10m pine forestry robot concept","revision",spec.get("revision"),"input_file",in.getFileName().toString(),"input_sha256",HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(in))),"units","m, kg, N, Nm, kPa, degrees","status","Concept screening, NOT a certified load chart; full ground laydown remains infeasible with unchanged arms/shoulder height.","assumed_limits",limits,"stage_summaries",stages,"stage_components",stageComponents,"tree_cases",cases,"sensitivity_cases",bounds,"baseline_poses",baselinePoses,"stress_cases",stress,"capacity_vs_height",capacities,"lowering",lowering(),"numerical_checks",checks,"limitations",List.of("Assigned mass budgets, not fabricated BOM or density-derived CAD masses.","Rigid quasi-static equilibrium; payload factor1.3 is a selected allowance, not simulated dynamics or certified safety factor.","Hypothetical isotropic joint moment and grip resultant targets, not selected/proven drive capacities.","Grip axial share is assumed50/50; transverse reactions follow force/moment equilibrium. Clamp preload, bark slip, jaw offset and wrist bending require separate verification.","Four-pad contact reaction model assumes all feet unloaded and an ideal equal-vertical-stiffness affine distribution; six-contact load sharing is indeterminate without compliance/control.","Tree mass/CG ranges are scenario sensitivities, not statistical confidence intervals.","No structural FEA, weld/bearing/buckling/fatigue checks, cutting vibration, saw kickback, hydraulic transients, walking or real terrain model.","Nominal pose rotation is not a complete ground laydown trajectory. Joint travel constraints and swept-volume collision validation remain open.","Tree wind force is an imposed5kN scenario; wind speed and crown drag were not inferred.","Ideal axial delimbing force pair is only an internal loading sensitivity; an actual processing/feeding trajectory and supported stem contact are not solved."));
        json(out.resolve("summary.json"),result);json(out.resolve("pose_sweep.json"),allPoses);json(out.resolve("numerical_checks.json"),checks);
        csv(out.resolve("mass_schedule.csv"),List.of("stage","component","mass_kg","cg_x_m","cg_y_m","cg_z_m"),massRows);csv(out.resolve("stage_summary.csv"),List.of("stage","description","mass_kg","cg_x_m","cg_y_m","cg_z_m","theta_deg"),stageRows);
        List<String>ck=List.of("height_m","dbh_m","mass_kg","mass_low_kg","mass_high_kg","cut_diameter_m","max_arm_utilization","worst_arm_angle_deg","limiting_arm_component","max_shoulder_moment_Nm","max_elbow_moment_Nm","max_grip_force_N","min_feet_stability_ratio","min_outrigger_stability_ratio","max_actual_pad_pressure_kPa","max_design_pad_pressure_kPa","initial_1m_pad_max_design_pressure_kPa","required_pad_side_m","cut_geometry_pass","arm_targets_pass","outrigger_stability_pass","soil_pressure_target_pass","rotation_kinematics_pass","screened_rotation_pass","full_ground_laydown_pass");
        List<List<Object>>cr=new ArrayList<>();for(Object c:cases){Map<String,Object>m=obj(c);List<Object>r=new ArrayList<>();for(String key:ck)r.add(m.get(key));cr.add(r);}csv(out.resolve("tree_cases.csv"),ck,cr);
        List<List<Object>>pr=new ArrayList<>(),ar=new ArrayList<>();for(Object oo:allPoses){Map<String,Object>p=obj(oo);V rc=vec(p.get("robot_cg_m")),tc=vec(p.get("tree_cg_m")),cg=vec(p.get("combined_actual_cg_m"));Map<String,Object>dc=obj(p.get("design_ground_contact"));pr.add(List.of(val(p,"height_m"),val(p,"dbh_m"),val(p,"tree_mass_kg"),val(p,"theta_deg"),rc.x,rc.y,rc.z,tc.x,tc.y,tc.z,cg.x,cg.y,cg.z,val(p,"max_arm_utilization"),val(obj(p.get("feet_stability")),"minimum_ratio"),val(obj(p.get("outrigger_stability")),"minimum_ratio"),val(dc,"peak_pad_pressure_kPa"),val(dc,"initial_1m_pad_peak_pressure_kPa")));
            for(Object aa:arr(p.get("arms"))){Map<String,Object>a=obj(aa);V rr=vec(a.get("reaction_on_tree_N")),ee=vec(a.get("elbow_m")),ww=vec(a.get("grip_m"));ar.add(List.of(val(p,"height_m"),val(p,"theta_deg"),a.get("side"),rr.x,rr.y,rr.z,val(a,"reaction_norm_N"),val(a,"shoulder_moment_Nm"),val(a,"elbow_moment_Nm"),ee.x,ee.y,ee.z,ww.x,ww.y,ww.z,val(a,"max_utilization")));}}
        csv(out.resolve("pose_sweep.csv"),List.of("height_m","dbh_m","tree_mass_kg","theta_deg","robot_cg_x_m","robot_cg_y_m","robot_cg_z_m","tree_cg_x_m","tree_cg_y_m","tree_cg_z_m","combined_cg_x_m","combined_cg_y_m","combined_cg_z_m","max_arm_utilization","feet_stability_ratio","outrigger_stability_ratio","design_pad_pressure_kPa","initial_1m_pad_pressure_kPa"),pr);
        csv(out.resolve("arm_loads.csv"),List.of("height_m","theta_deg","side","Rx_on_tree_N","Ry_on_tree_N","Rz_on_tree_N","Rnorm_N","shoulder_Nm","elbow_Nm","elbow_x_m","elbow_y_m","elbow_z_m","grip_x_m","grip_y_m","grip_z_m","max_utilization"),ar);
        List<String>capKeys=List.of("height_m","com_fraction_H","arm_mass_limit_kg","feet_stability_mass_limit_kg","outrigger_stability_mass_limit_kg","soil_mass_limit_kg","combined_mass_limit_excluding_cut_and_laydown_kg");List<List<Object>>capRows=new ArrayList<>();for(Object co:capacities){List<Object>r=new ArrayList<>();for(String k:capKeys)r.add(obj(co).get(k));capRows.add(r);}csv(out.resolve("capacity_vs_height.csv"),capKeys,capRows);
        json(out.resolve("stress_cases.json"),stress);json(out.resolve("sensitivity_cases.json"),bounds);
        System.out.println("Created "+out.toAbsolutePath()+"; robot mass="+totalMass(masses(0,"B"))+"kg; numerical checks="+checks.get("force_moment_ik_check_pass"));
        for(Object oo:cases){Map<String,Object>c=obj(oo);System.out.printf(Locale.ROOT,"H=%.0f DBH=%.2f mass=%.0fkg armUtil=%.3f pad=%.1fkPa Kfeet=%.2f Kpads=%.2f rotation=%s%n",val(c,"height_m"),val(c,"dbh_m"),val(c,"mass_kg"),val(c,"max_arm_utilization"),val(c,"max_design_pad_pressure_kPa"),val(c,"min_feet_stability_ratio"),val(c,"min_outrigger_stability_ratio"),c.get("screened_rotation_pass"));}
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
