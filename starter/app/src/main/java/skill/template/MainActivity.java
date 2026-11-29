package skill.template;
import android.content.res.ColorStateList;
import android.os.Bundle;
import android.os.Build;
import android.view.View;
import android.widget.LinearLayout;
import androidx.appcompat.app.AppCompatActivity;
import androidx.appcompat.app.AppCompatDelegate;
import androidx.core.os.LocaleListCompat;
import androidx.core.content.ContextCompat;
import androidx.core.graphics.ColorUtils;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.google.android.material.button.MaterialButton;
import com.google.android.material.button.MaterialButtonToggleGroup;
import skill.template.design.AppPalette;
import skill.template.design.Appearance;
import skill.template.design.DesignTokens;
import skill.template.design.Size;
public class MainActivity extends AppCompatActivity {
    private Appearance appearance;
    @Override protected void onCreate(Bundle state) {
        appearance=new Appearance(this);
        setTheme(appearance.active(this).theme);
        super.onCreate(state);
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        setContentView(R.layout.activity_main);
        View root=findViewById(R.id.root_scroll);
        final int left=root.getPaddingLeft(), top=root.getPaddingTop(), right=root.getPaddingRight(), bottom=root.getPaddingBottom();
        ViewCompat.setOnApplyWindowInsetsListener(root, new androidx.core.view.OnApplyWindowInsetsListener() {
            @Override public WindowInsetsCompat onApplyWindowInsets(View view, WindowInsetsCompat insets) {
                Insets safe=insets.getInsets(WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout() | WindowInsetsCompat.Type.ime());
                view.setPadding(left+safe.left,top+safe.top,right+safe.right,bottom+safe.bottom);
                return insets;
            }
        });
        WindowInsetsControllerCompat bars=WindowCompat.getInsetsController(getWindow(),root);
        int surface=com.google.android.material.color.MaterialColors.getColor(root,com.google.android.material.R.attr.colorSurface);
        boolean lightIcons=ColorUtils.calculateLuminance(surface)<0.5;
        bars.setAppearanceLightStatusBars(!lightIcons);
        bars.setAppearanceLightNavigationBars(!lightIcons);
        // API 23-25 cannot display dark navigation icons. Keep white icons legible.
        if (Build.VERSION.SDK_INT < 26 && !lightIcons) {
            getWindow().setNavigationBarColor(ContextCompat.getColor(this,R.color.palette_ink_dark));
        }
        ViewCompat.requestApplyInsets(root);
        MaterialButtonToggleGroup themes=findViewById(R.id.theme_group);
        int m=appearance.mode();
        themes.check(m==AppCompatDelegate.MODE_NIGHT_YES?R.id.theme_dark:m==AppCompatDelegate.MODE_NIGHT_NO?R.id.theme_light:R.id.theme_auto);
        themes.addOnButtonCheckedListener(new MaterialButtonToggleGroup.OnButtonCheckedListener(){
            @Override public void onButtonChecked(MaterialButtonToggleGroup g,int id,boolean checked){
                if(!checked) return;
                appearance.setMode(id==R.id.theme_dark?AppCompatDelegate.MODE_NIGHT_YES:id==R.id.theme_light?AppCompatDelegate.MODE_NIGHT_NO:AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM);
            }
        });
        MaterialButtonToggleGroup langs=findViewById(R.id.language_group);
        String lang=AppCompatDelegate.getApplicationLocales().toLanguageTags();
        langs.check(lang.startsWith("ar")?R.id.lang_ar:lang.startsWith("en")?R.id.lang_en:R.id.lang_auto);
        langs.addOnButtonCheckedListener(new MaterialButtonToggleGroup.OnButtonCheckedListener(){
            @Override public void onButtonChecked(MaterialButtonToggleGroup g,int id,boolean checked){
                if(checked) AppCompatDelegate.setApplicationLocales(LocaleListCompat.forLanguageTags(id==R.id.lang_ar?"ar":id==R.id.lang_en?"en":""));
            }
        });
        LinearLayout list=findViewById(R.id.palette_list);
        AppPalette active=appearance.active(this);
        for(final AppPalette p:AppPalette.values()) {
            if(p.dark!=active.dark) continue;
            MaterialButton b=(MaterialButton)getLayoutInflater().inflate(R.layout.palette_button,list,false);
            int color=ContextCompat.getColor(this,p.accent);
            int black=ContextCompat.getColor(this,R.color.palette_ink_dark), white=ContextCompat.getColor(this,R.color.palette_ink_light);
            int ink=ColorUtils.calculateContrast(black,color)>=ColorUtils.calculateContrast(white,color)?black:white;
            b.setBackgroundTintList(ColorStateList.valueOf(color)); b.setTextColor(ink);
            b.setCornerRadius(getResources().getDimensionPixelSize(R.dimen.palette_corner));
            b.setText(p.label); b.setCheckable(true); b.setChecked(p==active);
            if(p==active){ b.setStrokeColor(ColorStateList.valueOf(ink)); b.setStrokeWidth(DesignTokens.space(this,Size.XS)); }
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT,LinearLayout.LayoutParams.WRAP_CONTENT);
            lp.bottomMargin=DesignTokens.space(this,Size.SMALL); list.addView(b,lp);
            b.setOnClickListener(new View.OnClickListener(){@Override public void onClick(View v){appearance.setPalette(p); recreate();}});
        }
        findViewById(R.id.reset).setOnClickListener(new View.OnClickListener(){@Override public void onClick(View v){appearance.reset(); AppCompatDelegate.setApplicationLocales(LocaleListCompat.getEmptyLocaleList()); recreate();}});
    }
}
