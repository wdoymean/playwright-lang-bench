package bench;

import com.microsoft.playwright.Page;
import com.microsoft.playwright.junit.UsePlaywright;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;

@UsePlaywright(BenchOptions.class)
class Form3Test {
    @ParameterizedTest
    @ValueSource(ints = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9})
    void login(int i, Page page) {
        page.navigate("/");
        page.locator("#email").fill("u" + i + "@example.com");
        page.locator("#password").fill("secret");
        page.locator("#submit").click();
        assertThat(page.locator("#greeting")).hasText("Hello, u" + i + "@example.com");
        assertThat(page.locator("#rows tr")).hasCount(1000);
    }
}
