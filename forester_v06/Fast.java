import java.util.*;
public class Fast extends Walk {
    public static void main(String[] args)throws Exception{
        Locale.setDefault(Locale.ROOT);load(java.nio.file.Path.of("base_machine_spec.json"));
        aux=700;extra=new double[]{401.75,311.30,951.70,44,76.40,94.60,45.60,56.80};
        footW=1.40;footArea=2*footL*footW;h=16.4;d=.158;m=nominalMass(h,d);cWalk=.16;comp=.5;light=1;
        for(String file:List.of("scan","axes","motor","trace")){
            String header=java.nio.file.Files.readAllLines(java.nio.file.Path.of("results/"+file+".csv")).get(0);
            var out=csv("fast_"+file,header);
            switch(file){case "scan"->report=out;case "axes"->axes=out;case "motor"->engine=out;case "trace"->trace=out;}
        }
        for(boolean carry:new boolean[]{false,true}){
            for(int N:new int[]{80,160})test(carry,1.60,2.5,.08,.12,N,N==160);
            steps=2;test(carry,1.60,2.5,.08,.12,80,false);steps=8;
        }
        report.close();trace.close();axes.close();engine.close();
    }
}
