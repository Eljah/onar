import javax.tools.ToolProvider;
import java.nio.file.*;
import java.util.jar.*;
import java.io.*;

/** Reproducible fallback build with the compiler module; Maven remains the normal build. */
class BuildJar {
    public static void main(String[] args) throws Exception {
        if (args.length != 2) throw new IllegalArgumentException(
            "Usage: java BuildJar.java path/to/ForesterAnalysis.java path/to/output.jar");
        Path source = Path.of(args[0]).toAbsolutePath();
        Path output = Path.of(args[1]).toAbsolutePath();
        Path classes = output.getParent().resolve("classes");
        Files.createDirectories(classes);
        var compiler = ToolProvider.getSystemJavaCompiler();
        if (compiler == null) throw new IllegalStateException("JDK compiler module is required");
        int status = compiler.run(null, null, null, "-source", "17", "-target", "17",
            "-encoding", "UTF-8", "-d", classes.toString(), source.toString());
        if (status != 0) throw new IllegalStateException("Compiler returned " + status);
        Manifest mf = new Manifest();
        mf.getMainAttributes().put(Attributes.Name.MANIFEST_VERSION, "1.0");
        mf.getMainAttributes().put(Attributes.Name.MAIN_CLASS, "ForesterAnalysis");
        mf.getMainAttributes().putValue("Implementation-Title", "FORESTER-10 concept mechanics");
        mf.getMainAttributes().putValue("Implementation-Version", "0.2.0");
        try (JarOutputStream jar = new JarOutputStream(Files.newOutputStream(output))) {
            JarEntry manifest = new JarEntry("META-INF/MANIFEST.MF");
            manifest.setTime(0);
            jar.putNextEntry(manifest);
            mf.write(jar);
            jar.closeEntry();
            try (var paths = Files.walk(classes)) {
                for (Path p : paths.filter(Files::isRegularFile)
                        .filter(p -> p.getFileName().toString().startsWith("ForesterAnalysis")
                            && p.toString().endsWith(".class")).sorted().toList()) {
                    JarEntry entry = new JarEntry(classes.relativize(p).toString().replace('\\', '/'));
                    entry.setTime(0);
                    jar.putNextEntry(entry);
                    Files.copy(p, jar);
                    jar.closeEntry();
                }
            }
        }
        System.out.println("Built " + output);
    }
}
