package bench;

import com.microsoft.playwright.junit.Options;
import com.microsoft.playwright.junit.OptionsFactory;

public class BenchOptions implements OptionsFactory {
    @Override
    public Options getOptions() {
        return new Options()
            .setHeadless(true)
            .setBaseUrl(System.getenv().getOrDefault("BENCH_URL", "http://127.0.0.1:8765/"));
    }
}
