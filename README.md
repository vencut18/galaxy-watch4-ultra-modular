# Galaxy Watch 4 Classic — Ultra Modular Watch Face & Radial Dial

A lightweight, battery-first, 100% local **Watch Face Format v4 (WFF v4)** watch face and companion **physical rotating-bezel launcher** built from scratch for the **Samsung Galaxy Watch 4 Classic LTE (`SM-R895F`, Android 16 / One UI 8.0 Watch, API 36, 450×450)**.

| Titanium Blue + Side Arcs | Stealth White Clean | Charging Reactor Preview | Radial Dial App |
| :---: | :---: | :---: | :---: |
| ![Titanium Blue](docs/titanium_blue_arcs.png) | ![Stealth White](docs/stealth_white_clean.png) | ![Charging Reactor](docs/charging_reactor_preview.png) | ![Radial Dial](docs/radial_dial_live.png) |

## What's Inside

### 1. `watchface-ultra-modular/` — Ultra Modular (`v5.0.1`)
Pure declarative XML watch face (`android:hasCode="false"`, **zero** executable code, **zero** permissions, **zero** network/tracking):
- **Size & Memory:** `730 KB` APK · `6.20 MB` active · `1.16 MB` ambient (AOD)
- **Validated:** Passes Google's official `wff-validator.jar` (schema v4) and `memory-footprint.jar`
- **Silky Laser Comet Seconds Sweep:** Continuous `[SECOND_MILLISECOND] * 6` tapered glow arc + white-hot needle head, locked inside the **exact same `<Group>` & `<Gyro>`** as the 60-tick bezel and aerospace degree numerals so wrist tilt never drifts them apart
- **Minute Horizon Chevron:** Inner-ring marker tracking exact minute position
- **Dual-Time UTC Mini Badge:** Native `<Localization timeZone="UTC" />`
- **Charging Reactor Mode:** Pulses emerald corona, flips hero time emerald-mint, and doubles comet speed while charging (`0%` off-charger battery impact)
- **On-Watch Customization** *(long-press watch face → Customize)*:
  - **Appearance:** `OLED Dark` (default) · `Daylight Light` · `Nightstand Red` *(AOD always reverts to pure `#000000` black)*
  - **Side Arcs:** `Clean (No Arcs)` · `Day & Hour` · `Steps & Battery` *(default)*
  - **Accent Theme:** `Ultra Orange` · `Titanium Blue` *(default)* · `Activity Green` · `Stealth White`
  - **Bottom-Right Complication:** Defaults to Samsung Health **Water Intake** *(swappable to Heart Rate, Sleep, SpO2, Barometer, etc.)*
- **Interactive Studio Preview:** Open `watchface-ultra-modular/ultra-modular-studio.html` in any browser to customize and test themes, arcs, fonts, Charging Reactor, AOD, and the Radial Dial simulator offline.

### 2. `radial-dial-app/` — Bezel Radial Dial (`v1.0.0`)
Tiny **17 KB** native Android Wear OS launcher (`0` permissions, `0` background services, `0%` standby battery drain):
- Reads physical rotating bezel input (`SOURCE_ROTARY_ENCODER` / `AXIS_SCROLL`) with `CLOCK_TICK` haptic detents
- Smooth 60fps easing wheel launching **Flashlight, Health, Timer, Compass, Media, Wi-Fi, Battery, and Settings**

## Build & Deploy

Requires JDK 17, Android SDK `build-tools` (36) + `platforms;android-36`, and Google's `wff-validator.jar` / `memory-footprint.jar` placed under `~/.local/wff-tools` (or set `WFF_TOOLS_DIR`).

```bash
chmod +x build.sh
./build.sh
```

Install over ADB:
```bash
adb install -r watchface-ultra-modular/build/UltraModular.apk
adb install -r radial-dial-app/build/RadialDial.apk
```

Optional snappy `0.5×` animation tweak (and rollback to `1.0`):
```bash
adb shell settings put global window_animation_scale 0.5
adb shell settings put global transition_animation_scale 0.5
adb shell settings put global animator_duration_scale 0.5

# Rollback
adb shell settings put global window_animation_scale 1.0
adb shell settings put global transition_animation_scale 1.0
adb shell settings put global animator_duration_scale 1.0
```

Uninstall anytime:
```bash
adb uninstall com.vencut.watchface.ultramodular
adb uninstall com.vencut.radialdial
```

## Notes
- Signing keystores (`*.jks`, `*.keystore`) and build artifacts are excluded via `.gitignore`. `build.sh` generates a fresh local signing key on first run.
- Always turn **Wireless debugging** off on your watch when finished to preserve battery.
