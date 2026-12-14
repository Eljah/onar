import java.nio.file.*;
import javax.tools.ToolProvider;

/** Review-only isolated compilation; production classes and source files stay untouched. */
class CompileAudit {
    public static void main(String[] args) throws Exception {
        if(args.length<2)throw new IllegalArgumentException("output_classes_dir source_files...");
        Files.createDirectories(Path.of(args[0]));
        String[] base={"-source","17","-target","17","-encoding","UTF-8","-d",args[0]};
        // Eight compiler options plus args.length-1 source paths.
        String[] opts=new String[8+args.length-1];
        System.arraycopy(base,0,opts,0,8);
        System.arraycopy(args,1,opts,8,args.length-1);
        int status=ToolProvider.getSystemJavaCompiler().run(null,null,null,opts);
        if(status!=0)throw new IllegalStateException("Compiler exit="+status);
    }
}
