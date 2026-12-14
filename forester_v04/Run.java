import javax.tools.ToolProvider;
import java.nio.file.*;
class Run {
 public static void main(String[] args)throws Exception{
  Files.createDirectories(Path.of("target"));
  if(ToolProvider.getSystemJavaCompiler().run(null,null,null,"-source","17","-target","17","-encoding","UTF-8","-d","target","ForesterAnalysis.java","Motion.java")!=0)throw new IllegalStateException();
  int status=new ProcessBuilder("java","-Xmx384m","-cp","target","Motion").inheritIO().start().waitFor();
  if(status!=0)throw new IllegalStateException();
 }
}
