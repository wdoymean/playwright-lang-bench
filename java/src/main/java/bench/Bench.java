package bench;

import com.microsoft.playwright.*;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;

/**
 * Micro-benchmarks for the Java client. Same scenarios as node/bench.mjs.
 *
 *   java -cp ... bench.Bench startup   - launch, open the page, read the title, exit (timed from outside)
 *   java -cp ... bench.Bench           - all scenarios, prints one JSON line
 */
public class Bench {
    static final String URL = System.getenv().getOrDefault("BENCH_URL", "http://127.0.0.1:8765/");
    static final int WARM = Integer.parseInt(System.getenv().getOrDefault("BENCH_WARM", "5"));

    public static void main(String[] args) {
        if (args.length == 1 && args[0].equals("startup")) startup();
        else run();
    }

    static void startup() {
        try (Playwright p = Playwright.create()) {
            Browser browser = p.chromium().launch();
            Page page = browser.newPage();
            page.navigate(URL);
            page.title();
            browser.close();
        }
    }

    static void run() {
        try (Playwright p = Playwright.create()) {
            Browser browser = p.chromium().launch();
            BrowserContext context = browser.newContext();
            Page page = context.newPage();
            page.navigate(URL);

            Map<String, Runnable> scenarios = new LinkedHashMap<>();
            scenarios.put("launch", () -> {
                Browser b = p.chromium().launch();
                b.close();
            });
            scenarios.put("context", () -> {
                for (int i = 0; i < 20; i++) {
                    BrowserContext c = browser.newContext();
                    Page pg = c.newPage();
                    pg.navigate(URL);
                    c.close();
                }
            });
            scenarios.put("evaluate", () -> {
                for (int i = 0; i < 1000; i++) page.evaluate("1 + 1");
            });
            scenarios.put("locator", () -> {
                Locator title = page.locator("#title");
                for (int i = 0; i < 500; i++) title.textContent();
            });
            scenarios.put("form", () -> {
                for (int i = 0; i < 50; i++) {
                    page.locator("#email").fill("u" + i + "@example.com");
                    page.locator("#password").fill("secret");
                    page.locator("#submit").click();
                    assertThat(page.locator("#greeting")).hasText("Hello, u" + i + "@example.com");
                    page.locator("#reset").click();
                }
            });
            scenarios.put("table", () -> {
                for (int i = 0; i < 20; i++) {
                    List<String> rows = page.locator("#rows tr").allTextContents();
                    if (rows.size() != 1000) throw new AssertionError("rows: " + rows.size());
                }
            });
            scenarios.put("screenshot", () -> {
                for (int i = 0; i < 10; i++) page.screenshot(new Page.ScreenshotOptions().setFullPage(true));
            });

            StringBuilder json = new StringBuilder("{\"lang\":\"java\",\"scenarios\":{");
            boolean first = true;
            for (Map.Entry<String, Runnable> e : scenarios.entrySet()) {
                double cold = timeIt(e.getValue());
                List<Double> warm = new ArrayList<>();
                for (int i = 0; i < WARM; i++) warm.add(timeIt(e.getValue()));
                if (!first) json.append(',');
                first = false;
                json.append('"').append(e.getKey()).append("\":{\"cold\":").append(cold).append(",\"warm\":").append(warm).append('}');
            }
            json.append("}}");

            browser.close();
            System.out.println(json);
        }
    }

    static double timeIt(Runnable fn) {
        long t0 = System.nanoTime();
        fn.run();
        return (System.nanoTime() - t0) / 1_000_000.0;
    }
}
