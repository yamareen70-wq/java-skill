package skill.template.design;
import skill.template.R;
public enum AppPalette {
    SKY(false, R.style.Theme_App_Palette_Sky, R.color.palette_sky_accent, R.string.palette_sky),
    SLATE_ROSE(true, R.style.Theme_App_Palette_SlateRose, R.color.palette_slate_rose_accent, R.string.palette_slate_rose),
    BERRY_NIGHT(true, R.style.Theme_App_Palette_BerryNight, R.color.palette_berry_night_accent, R.string.palette_berry_night),
    NEON_VIOLET(false, R.style.Theme_App_Palette_NeonViolet, R.color.palette_neon_violet_accent, R.string.palette_neon_violet),
    PURE_BLACK(true, R.style.Theme_App_Palette_PureBlack, R.color.palette_pure_black_accent, R.string.palette_pure_black),
    OCEAN_BLUE(false, R.style.Theme_App_Palette_OceanBlue, R.color.palette_ocean_blue_accent, R.string.palette_ocean_blue),
    LEAF(false, R.style.Theme_App_Palette_Leaf, R.color.palette_leaf_accent, R.string.palette_leaf),
    CHARCOAL_BLUE(true, R.style.Theme_App_Palette_CharcoalBlue, R.color.palette_charcoal_blue_accent, R.string.palette_charcoal_blue),
    AMBER_NAVY(true, R.style.Theme_App_Palette_AmberNavy, R.color.palette_amber_navy_accent, R.string.palette_amber_navy),
    BERRY_DAY(false, R.style.Theme_App_Palette_BerryDay, R.color.palette_berry_day_accent, R.string.palette_berry_day),
    JADE_NIGHT(true, R.style.Theme_App_Palette_JadeNight, R.color.palette_jade_night_accent, R.string.palette_jade_night),
    FOREST_NIGHT(true, R.style.Theme_App_Palette_ForestNight, R.color.palette_forest_night_accent, R.string.palette_forest_night);
    public final boolean dark;
    public final int theme, accent, label;
    AppPalette(boolean dark, int theme, int accent, int label) {
        this.dark=dark; this.theme=theme; this.accent=accent; this.label=label;
    }
    public static AppPalette parse(String name, boolean dark) {
        try { AppPalette p=valueOf(name); if(p.dark==dark) return p; }
        catch (IllegalArgumentException | NullPointerException ignored) { }
        return dark?SLATE_ROSE:SKY;
    }
}
