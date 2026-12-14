import java.nio.file.*;
import javax.tools.ToolProvider;

/** Optional no-Maven build fallback for a Java installation with the compiler module. */
class Compile {
    public static void main(String[] args) throws Exception {
        if (args.length != 2) throw new IllegalArgumentException("Usage: java Compile.java src/ForesterAnalysis.java output_classes_dir");
        Files.createDirectories(Path.of(args[1]));
        int status = ToolProvider.getSystemJavaCompiler().run(null, null, null,
            "-source", "17", "-target", "17", "-encoding", "UTF-8", "-d", args[1], args[0]);
        if (status != 0) throw new IllegalStateException("Compiler exit=" + status);
    }
}
