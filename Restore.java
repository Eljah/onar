import java.nio.file.*;
import java.security.*;
import java.util.HexFormat;
import java.util.zip.GZIPInputStream;
import java.io.*;

class Restore {
    static String digest(Path p) throws Exception {
        var hash = MessageDigest.getInstance("SHA-256");
        try (var in = new DigestInputStream(Files.newInputStream(p), hash)) {
            in.transferTo(OutputStream.nullOutputStream());
        }
        return HexFormat.of().formatHex(hash.digest());
    }
    public static void main(String[] args) throws Exception {
        int checked = 0;
        for (String line : Files.readAllLines(Path.of("SHA256SUMS"))) {
            String expected = line.substring(0,64);
            Path dest = Path.of(line.substring(66));
            if (!Files.exists(dest)) {
                Path base = Path.of("parts").resolve(dest.getFileName());
                Path tmp = Files.createTempFile(dest.getParent(), "restore-", ".tmp");
                try {
                    try (var out = Files.newOutputStream(tmp)) {
                        if (Files.exists(Path.of(base + ".gz"))) {
                            try (var in = new GZIPInputStream(Files.newInputStream(Path.of(base + ".gz")))) {
                                in.transferTo(out);
                            }
                        } else {
                            for (int i=0; ; i++) {
                                Path part = Path.of(base + "." + (i<10 ? "0" : "") + i);
                                if (!Files.exists(part)) break;
                                Files.copy(part,out);
                            }
                        }
                    }
                    if (!digest(tmp).equals(expected)) throw new IOException("Missing or corrupt data for " + dest);
                    Files.move(tmp,dest);
                    System.out.println("Restored " + dest);
                } finally { Files.deleteIfExists(tmp); }
            }
            if (!digest(dest).equals(expected)) throw new IOException("SHA-256 mismatch for " + dest);
            checked++;
        }
        System.out.println("SHA-256 OK: " + checked);
    }
}
