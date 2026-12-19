#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare the X9a evaluation build. Does not alter GPU capability checks."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "org.x9alab.panel"
APP = ROOT / "app/src/dev/idroid/panel"
MARKER = ROOT / ".x9a-prepared"

def replace_once(path, old, new):
    text = path.read_text()
    if text.count(old) != 1:
        raise RuntimeError(f"Expected one anchor in {path}: {old[:60]}")
    path.write_text(text.replace(old, new, 1))

def main():
    if MARKER.exists():
        print("X9a build already prepared")
        return
    if not (ROOT / "app/AndroidManifest.xml").exists():
        raise RuntimeError("Run inside the complete fork")
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    # Keep all Android component names, JNI symbols and guest bridge links consistent.
    # No firmware, authentication implementation or GPU feature checks are modified.
    for name in paths:
        if not name or name == "scripts/prepare-x9a.py":
            continue
        p = ROOT / name
        if not p.is_file():
            continue
        try:
            before = p.read_text()
        except UnicodeError:
            continue
        after = before.replace("dev.idroid.panel", PACKAGE)
        after = after.replace("dev/idroid/panel", "org/x9alab/panel")
        after = after.replace("dev_idroid_panel", "org_x9alab_panel")
        if after != before:
            p.write_text(after)
    # Java sources need not move for javac, but scripts reference their package path.
    old = ROOT / "app/src/dev/idroid/panel"
    new = ROOT / "app/src/org/x9alab/panel"
    new.parent.mkdir(parents=True, exist_ok=True)
    old.rename(new)
    app = new
    replace_once(ROOT / "app/AndroidManifest.xml", 'android:label="iDroid"', 'android:label="X9a iOS Lab"')
    for p in (ROOT / "app/res").glob("values*/*.xml"):
        p.write_text(p.read_text().replace("iDroid", "X9a iOS Lab"))
    # Preserve all user choices: only supply defaults missing on the first launch.
    replace_once(app / "IdroidApp.java", "        HostPrivilege.init(this);", """        android.content.SharedPreferences profile = getSharedPreferences("x9a-profile", MODE_PRIVATE);
        if (!profile.getBoolean("initialized-v1", false)) {
            android.content.SharedPreferences display = getSharedPreferences(PhoneDisplay.PREFS, MODE_PRIVATE);
            android.content.SharedPreferences.Editor de = display.edit();
            if (!display.contains(PhoneDisplay.WIDTH)) de.putInt(PhoneDisplay.WIDTH, 360);
            if (!display.contains(PhoneDisplay.SCALE)) de.putInt(PhoneDisplay.SCALE, 2);
            de.apply();
            android.content.SharedPreferences panel = getSharedPreferences("panel", MODE_PRIVATE);
            android.content.SharedPreferences.Editor pe = panel.edit();
            if (!panel.contains("refresh_mode")) pe.putString("refresh_mode", "HZ30");
            if (!panel.contains(PanelView.NOTCH_STYLE)) pe.putString(PanelView.NOTCH_STYLE, "island");
            pe.apply();
            profile.edit().putBoolean("initialized-v1", true).apply();
        }
        HostPrivilege.init(this);""")
    # This separately signed experimental app must never offer official APKs as its updates.
    replace_once(app / "UpdateCheck.java", "    static void onLaunch(Activity a) {", """    static void onLaunch(Activity a) {
        if (a.getPackageName().equals("org.x9alab.panel")) return;""")
    replace_once(app / "UpdateCheck.java", "    static void check(Context c, Result result) {", """    static void check(Context c, Result result) {
        if (c.getPackageName().equals("org.x9alab.panel")) {
            new Handler(Looper.getMainLooper()).post(() ->
                    result.done(null, c.getString(R.string.x9a_manual_updates)));
            return;
        }""")
    (ROOT / "app/res/values/x9a.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<resources>
    <string name="x9a_manual_updates">Experimental X9a build. Obtain matching builds from your X9a iOS Lab repository. Honor X9a compatibility is not yet verified.</string>
</resources>
""")
    (app / "BootAnimation.java").write_text("""// SPDX-License-Identifier: GPL-3.0-or-later
package org.x9alab.panel;
import android.graphics.Canvas;
import android.graphics.Paint;
/** Original geometric boot mark for this independent evaluation build. */
final class BootAnimation {
    static final float INTRO = 0.8f, WIDTH = 232, TOP = -150, BOTTOM = 74;
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    void draw(Canvas c, float cx, float cy, float unit, float t) {
        c.save();
        c.translate(cx, cy);
        c.scale(unit, unit);
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeWidth(12);
        paint.setColor(0xFF56C8FF);
        c.drawRoundRect(-70, -130, 70, 65, 24, 24, paint);
        paint.setStrokeWidth(9);
        c.drawLine(-30, -60, 30, 0, paint);
        c.drawLine(30, -60, -30, 0, paint);
        c.drawLine(-18, 43, 18, 43, paint);
        c.restore();
    }
}
""")
    for variant in ["foreground", "monochrome"]:
        color = "#56C8FF" if variant == "foreground" else "#FFFFFFFF"
        (ROOT / f"app/res/drawable/ic_launcher_{variant}.xml").write_text(f"""<?xml version="1.0" encoding="utf-8"?>
<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
 android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
 <path android:fillColor="@android:color/transparent" android:strokeColor="{color}"
 android:strokeWidth="4" android:strokeLineCap="round"
 android:pathData="M39,27 L69,27 Q74,27 74,32 L74,76 Q74,81 69,81 L39,81 Q34,81 34,76 L34,32 Q34,27 39,27 M44,43 L64,63 M64,43 L44,63 M49,73 L59,73"/>
</vector>
""")
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><rect width="256" height="256" rx="48" fill="#101828"/><g stroke="#56c8ff" stroke-width="10" fill="none" stroke-linecap="round"><rect x="73" y="35" width="110" height="186" rx="20"/><path d="M100 100l56 56m0-56l-56 56m14 42h28"/></g></svg>\n'
    for folder in ["assets", "site"]:
        for p in (ROOT / folder).glob("idroid-*.svg"):
            p.write_text(svg)
    # Keep regeneration from restoring the upstream trademarked icon.
    (ROOT / "tools/gen_logo.py").write_text("""#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
raise SystemExit("X9a build assets are generated by scripts/prepare-x9a.py")
""")
    MARKER.write_text("X9a iOS Lab experimental build\n")
    print("Prepared X9a iOS Lab: 360pt / 2x / 30Hz / decorative island; GPU checks unchanged.")

if __name__ == "__main__":
    main()
