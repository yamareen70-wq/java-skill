package skill.template;
import android.app.Application;
import skill.template.design.Appearance;
public class App extends Application {
    @Override public void onCreate() { super.onCreate(); new Appearance(this).applyMode(); }
}
