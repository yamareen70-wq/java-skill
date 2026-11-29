package skill.template.design;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.Configuration;
import androidx.appcompat.app.AppCompatDelegate;
public final class Appearance {
    private final SharedPreferences prefs;
    public Appearance(Context c) { prefs=c.getSharedPreferences("appearance", Context.MODE_PRIVATE); }
    public int mode() {
        int m=prefs.getInt("mode", AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM);
        return m==AppCompatDelegate.MODE_NIGHT_YES || m==AppCompatDelegate.MODE_NIGHT_NO ? m : AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM;
    }
    public void applyMode() { AppCompatDelegate.setDefaultNightMode(mode()); }
    public void setMode(int mode) { prefs.edit().putInt("mode",mode).apply(); applyMode(); }
    public boolean dark(Context c) {
        int m=mode();
        if(m==AppCompatDelegate.MODE_NIGHT_YES) return true;
        if(m==AppCompatDelegate.MODE_NIGHT_NO) return false;
        return (c.getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK)==Configuration.UI_MODE_NIGHT_YES;
    }
    public AppPalette active(Context c) { boolean d=dark(c); return AppPalette.parse(prefs.getString(d?"dark_palette":"light_palette",null),d); }
    public void setPalette(AppPalette p) { prefs.edit().putString(p.dark?"dark_palette":"light_palette",p.name()).apply(); }
    public void reset() { prefs.edit().clear().apply(); applyMode(); }
}
