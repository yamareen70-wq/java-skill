package skill.template.design;
import org.junit.Test;
import static org.junit.Assert.*;
public class AppPaletteTest {
    @Test public void defaultAndMismatchedPalettesFallBack() {
        assertEquals(AppPalette.SKY, AppPalette.parse(null, false));
        assertEquals(AppPalette.SLATE_ROSE, AppPalette.parse("invalid", true));
        assertEquals(AppPalette.SKY, AppPalette.parse("SLATE_ROSE", false));
        assertEquals(AppPalette.SLATE_ROSE, AppPalette.parse("SKY", true));
    }
    @Test public void everyPaletteRoundTripsInItsOwnMode() {
        assertEquals(12, AppPalette.values().length);
        for (AppPalette p : AppPalette.values()) assertEquals(p, AppPalette.parse(p.name(), p.dark));
    }
}
