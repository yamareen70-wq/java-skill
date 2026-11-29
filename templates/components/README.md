# Optional Material Views component kit
19 XML examples, not a compiled demo app. Use `python scripts/components.py --list`, then `python scripts/components.py --project APP buttons field ...`. Install only needed snippets. Confirm AAPT, dependency and device compatibility. Material3Expressive parent theme supplies defaults; not every official widget has its own Expressive style. The kit preserves current palette and size resources. Do not duplicate or hardcode colors. Replace example labels and content with real bilingual feature resources. Icon vectors are original generic examples. Width/height stay content-adaptive; verify 48dp minimum touch targets and font scaling.

Java integration patterns (inside an AppCompatActivity, no lambdas):

- Button/FAB: `setOnClickListener(new View.OnClickListener() { public void onClick(View v) { /* real application action */ } });` Do not ship placeholder actions.
- MaterialButtonToggleGroup: use `addOnButtonCheckedListener`, persist checked ID, avoid callback loops during restoration.
- MaterialAlertDialogBuilder: `new MaterialAlertDialogBuilder(this).setView(getLayoutInflater().inflate(R.layout.kit_dialog_content, null)).setPositiveButton(R.string.kit_action, listener).show();` supply actual DialogInterface.OnClickListener.
- BottomSheetDialog: `BottomSheetDialog dialog = new BottomSheetDialog(this); dialog.setContentView(R.layout.kit_bottom_sheet_content); dialog.show();` connect controls, state and dismiss behavior.
- BottomNavigationView/NavigationRailView: use `setOnItemSelectedListener` to route real screens; use a single selected destination and save state.
- SearchBar: pair with Material SearchView in a CoordinatorLayout, call `setupWithSearchBar`, handle text changes and result states. The standalone XML is only the anchor.
- MaterialToolbar: wire navigation, title and menus; handle window insets.
- Chips, slider, switches, tabs: attach official listeners and restore checked/selected/value state. Slider bounds are domain values, not dimensions.
- Progress indicators: show/hide with lifecycle-aware asynchronous state; report errors and completion.
- List item: use RecyclerView with a real adapter, stable IDs when appropriate, and localized content. Menus: inflate resource menus via MaterialToolbar or PopupMenu and handle selection.
- Badge: use `BadgeDrawable.create(context)` and `BadgeUtils.attachBadgeDrawable` where supported (verify experimental API); prefer navigation component `getOrCreateBadge` for destination badges.
- A complete gallery, popup menu variants, date/time pickers, tooltips, carousel, advanced motion and all available Material widgets are not included. Consult pinned Material source and verify before adding.

V3 adds button_states, circular_progress, divider, extended_fab and range_slider examples (24 total); `java/ActionStateBinder.java.example` is an optional independent binder example, manually adapt package and wire actual logic. Static examples must be compiled and tested, not deemed complete features.
