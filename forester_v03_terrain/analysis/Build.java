import javax.tools.ToolProvider;
import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
public class Build {
    public static void main(String[]args)throws Exception {
        if(args.length!=2)throw new IllegalArgumentException("Usage: java Build.java source_directory output.jar");
        Path sources=Path.of(args[0]),output=Path.of(args[1]),classes=output.getParent().resolve("classes");Files.createDirectories(classes);
        List<String>compilerArgs=new ArrayList<>(List.of("-source","17","-target","17","-encoding","UTF-8","-d",classes.toString()));
        try(var paths=Files.list(sources)){paths.filter(p->p.toString().endsWith(".java")).sorted().forEach(p->compilerArgs.add(p.toString()));}
        int status=ToolProvider.getSystemJavaCompiler().run(null,null,null,compilerArgs.toArray(String[]::new));if(status!=0)throw new IllegalStateException("Compiler exit="+status);
        Manifest mf=new Manifest();mf.getMainAttributes().put(Attributes.Name.MANIFEST_VERSION,"1.0");mf.getMainAttributes().put(Attributes.Name.MAIN_CLASS,"TerrainAnalysis");
        try(JarOutputStream jar=new JarOutputStream(Files.newOutputStream(output))){JarEntry m=new JarEntry("META-INF/MANIFEST.MF");m.setTime(0);jar.putNextEntry(m);mf.write(jar);jar.closeEntry();
            try(var paths=Files.walk(classes)){for(Path p:paths.filter(Files::isRegularFile).filter(p->p.toString().endsWith(".class")).sorted().toList()){JarEntry e=new JarEntry(classes.relativize(p).toString().replace('\\','/'));e.setTime(0);jar.putNextEntry(e);Files.copy(p,jar);jar.closeEntry();}}
        }System.out.println("Built "+output);
    }
}
