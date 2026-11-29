# Semantic sizes and adaptive UI
Use `@dimen/space_small`, `@dimen/space_medium`, etc.; in Java use `DesignTokens.space(context, Size.MEDIUM)`. Use XML `style="@style/Widget.App.Button.Medium"` (XS, Small, Medium, Large, XL). Outlined/Text/Tonal/Elevated variants have the same suffix, e.g. `Widget.App.Button.Outlined.Large`. Use MaterialButton; do not force width or exact height. For programmatic views inflate the corresponding XML style or a theme wrapper that sets the widget default style; do not assume a style resource is a defStyleAttr.

| Token | XS | Small | Medium | Large | XL |
|---|---:|---:|---:|---:|---:|
| Icon dp | 16 | 20 | 24 | 32 | 48 |
| Space dp | 4 | 8 | 16 | 24 | 32 |
| Radius dp | 4 | 8 | 12 | 16 | 28 |
| Field minimum height dp | 48 | 56 | 56 | 64 | 72 |
| Card padding dp | 8 | 12 | 16 | 24 | 32 |

Use standard typography: `?attr/textAppearanceDisplayLarge/Medium/Small`, `HeadlineLarge/Medium/Small`, `TitleLarge/Medium/Small`, `BodyLarge/Medium/Small`, `LabelLarge/Medium/Small` (replace slash with the desired suffix). Do not directly set `textSize`; Material styles use sp. Buttons and fields must wrap when text grows. Icon visual sizes are independent of 48dp touch targets; use a minimum clickable container. Button and icon-button sizes use the official Expressive size overlays, including the library typography, padding and shapes; do not manually override these. Other dimension tokens are app-defined.

Use MaterialToolbar, MaterialButton, MaterialButtonToggleGroup, MaterialCardView, TextInputLayout + TextInputEditText, MaterialTextView, MaterialCheckBox, MaterialRadioButton, SwitchMaterial or MaterialSwitch if present, MaterialAlertDialogBuilder, Snackbar, Chip/ChipGroup, NavigationBar components, TabLayout, Slider, progress indicators. Verify exact APIs in 1.14.0. Use layouts/RecyclerView as infrastructure. Size field/card padding via tokens; do not shrink touch areas. Use resource-backed vector icons with content descriptions for meaningful icon-only controls; decorative icons should be excluded from accessibility.

Adaptive: default screen padding 16dp, available width >=600dp 24dp, >=840dp 32dp. Use layout-w600dp/layout-w840dp variants for substantive reflow; test split screen and landscape; do not enlarge every widget by screen percentage. Apply max content width to long forms where relevant; use weight/constraints for flexible widths. The starter demonstrates a simple scrollable appearance screen, not all layout variants.

Card variants: `Widget.App.Card.Filled.Medium`, `Widget.App.Card.Outlined.Small`, `Widget.App.Card.Elevated.Large`, all with five sizes. For icons use `Widget.App.IconButton.Medium` (five sizes), `app:icon` and an accessible content description. TextInputEditText uses `android:minHeight="@dimen/field_min_height_medium"` and wrap_content height inside official Material3 TextInputLayout.

## Expressive sizes
Aliases `Widget.App.Button.XS/Small/Medium/Large/XL` and `Widget.App.IconButton.*` inherit `Widget.Material3Expressive.Button*` and set `materialSizeOverlay` to the official `SizeOverlay.Material3Expressive.Button.[Xsmall|Small|Medium|Large|Xlarge]` (or `.IconButton.`). Keep wrap_content and minimum 48dp touch targets. For round/square and narrow/wide variants use the documented official overlays. For connected choices use `Widget.Material3Expressive.MaterialButtonToggleGroup`. Prefer official Expressive styles for navigation, progress, sliders and FABs when available; check tagged library source.
Source: https://github.com/material-components/material-components-android/blob/1.14.0/docs/components/CommonButton.md ; https://github.com/material-components/material-components-android/blob/1.14.0/docs/components/IconButton.md
