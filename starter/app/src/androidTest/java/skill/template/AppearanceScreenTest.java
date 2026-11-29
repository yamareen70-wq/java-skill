package skill.template;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import org.junit.Test;
import org.junit.runner.RunWith;
import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.action.ViewActions.scrollTo;
import static androidx.test.espresso.matcher.ViewMatchers.*;
@RunWith(AndroidJUnit4.class)
public class AppearanceScreenTest {
    @Test public void themeAndLanguageControlsSurviveRecreation() {
        try (ActivityScenario<MainActivity> scenario = ActivityScenario.launch(MainActivity.class)) {
            onView(withId(R.id.theme_group)).check(matches(isDisplayed()));
            scenario.recreate();
            onView(withId(R.id.theme_group)).check(matches(isDisplayed()));
            onView(withId(R.id.lang_en)).perform(scrollTo()).check(matches(isDisplayed()));
        }
    }
}
