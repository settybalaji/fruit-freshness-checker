import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.*;

public class HistoryServer {
    static final Path FILE = Path.of("history.txt");

    public static void main(String[] args) throws IOException {
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 8081), 0);
        server.createContext("/history", ex -> {
            if (ex.getRequestMethod().equals("POST")) {
                Map<String, String> form = new HashMap<>();
                for (String pair : new String(ex.getRequestBody().readAllBytes()).split("&")) {
                    String[] kv = pair.split("=", 2);
                    if (kv.length == 2) form.put(kv[0], URLDecoder.decode(kv[1], StandardCharsets.UTF_8));
                }
                String time = LocalDateTime.now().format(DateTimeFormatter.ofPattern("dd MMM HH:mm"));
                String line = time + ", " + form.get("fruit") + ", " + form.get("result") + "\n";
                Files.writeString(FILE, line, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
            }
            List<String> lines = Files.exists(FILE) ? Files.readAllLines(FILE) : List.of();
            byte[] out = String.join("\n", lines.subList(Math.max(0, lines.size() - 5), lines.size())).getBytes();
            ex.sendResponseHeaders(200, out.length == 0 ? -1 : out.length);
            if (out.length > 0) ex.getResponseBody().write(out);
            ex.close();
        });
        server.start();
        System.out.println("History service on http://127.0.0.1:8081");
    }
}
