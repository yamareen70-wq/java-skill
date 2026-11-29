package skill.template.design;
import android.content.Context;
import skill.template.R;
public final class DesignTokens {
    private DesignTokens() {}
    private static final int[] SPACE={R.dimen.space_xs,R.dimen.space_small,R.dimen.space_medium,R.dimen.space_large,R.dimen.space_xl};
    private static final int[] ICON={R.dimen.icon_xs,R.dimen.icon_small,R.dimen.icon_medium,R.dimen.icon_large,R.dimen.icon_xl};
    private static final int[] RADIUS={R.dimen.radius_xs,R.dimen.radius_small,R.dimen.radius_medium,R.dimen.radius_large,R.dimen.radius_xl};
    private static final int[] BUTTON={R.style.Widget_App_Button_XS,R.style.Widget_App_Button_Small,R.style.Widget_App_Button_Medium,R.style.Widget_App_Button_Large,R.style.Widget_App_Button_XL};
    public static int space(Context c, Size s) { return c.getResources().getDimensionPixelSize(SPACE[s.ordinal()]); }
    public static int icon(Context c, Size s) { return c.getResources().getDimensionPixelSize(ICON[s.ordinal()]); }
    public static int radius(Context c, Size s) { return c.getResources().getDimensionPixelSize(RADIUS[s.ordinal()]); }
    public static int buttonStyle(Size s) { return BUTTON[s.ordinal()]; }
}
