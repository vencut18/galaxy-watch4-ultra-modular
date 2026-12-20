#!/usr/bin/env bash
set -euo pipefail

# Local Android SDK / WFF tools directory (configurable via env)
TOOLS="${WFF_TOOLS_DIR:-$HOME/.local/wff-tools}"
BT="${TOOLS}/android-16"
PLAT="${TOOLS}/android-36/android.jar"
JAVA="${TOOLS}/jdk/bin/java"
JAVAC="${TOOLS}/jdk/bin/javac"
KEYTOOL="${TOOLS}/jdk/bin/keytool"
export PATH="${TOOLS}/jdk/bin:$PATH"

ROOT="$(cd "$(dirname "$0")" && pwd)"
WF_DIR="$ROOT/watchface-ultra-modular"
DIAL_DIR="$ROOT/radial-dial-app"
KS="$ROOT/build/local_signing.jks"
PASS="${KEYSTORE_PASS:-ultramodular}"

mkdir -p "$ROOT/build" "$WF_DIR/build/compiled" "$DIAL_DIR/build"

if [ ! -f "$KS" ]; then
  "$KEYTOOL" -genkeypair \
    -keystore "$KS" -storepass "$PASS" -keypass "$PASS" \
    -alias ultramodular -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=UltraModular, OU=Local, O=Local, C=US"
fi

echo "==> Validating Ultra Modular Watch Face (WFF v4)"
"$JAVA" -jar "$TOOLS/wff-validator.jar" 4 "$WF_DIR/src/res/raw/watchface.xml"

echo "==> Building UltraModular.apk"
rm -f "$WF_DIR/build/unsigned.apk" "$WF_DIR/build/aligned.apk" "$WF_DIR/build/UltraModular.apk"
"$BT/aapt2" compile --dir "$WF_DIR/src/res" -o "$WF_DIR/build/compiled/res.zip"
"$BT/aapt2" link -I "$PLAT" --manifest "$WF_DIR/src/AndroidManifest.xml" \
  -o "$WF_DIR/build/unsigned.apk" "$WF_DIR/build/compiled/res.zip" \
  --auto-add-overlay --min-sdk-version 36 --target-sdk-version 36
"$BT/zipalign" -f -p 4 "$WF_DIR/build/unsigned.apk" "$WF_DIR/build/aligned.apk"
"$JAVA" -jar "$BT/lib/apksigner.jar" sign \
  --ks "$KS" --ks-pass "pass:$PASS" --key-pass "pass:$PASS" \
  --ks-key-alias ultramodular \
  --out "$WF_DIR/build/UltraModular.apk" "$WF_DIR/build/aligned.apk"

echo "==> Checking memory footprint"
"$JAVA" -jar "$TOOLS/memory-footprint.jar" \
  --watch-face "$WF_DIR/build/UltraModular.apk" \
  --schema-version 4 --ambient-limit-mb 10 --active-limit-mb 100

echo "==> Building RadialDial.apk"
rm -rf "$DIAL_DIR/build"/*
mkdir -p "$DIAL_DIR/build/compiled" "$DIAL_DIR/build/classes" "$DIAL_DIR/build/dex" "$DIAL_DIR/build/gen"
"$BT/aapt2" compile --dir "$DIAL_DIR/src/res" -o "$DIAL_DIR/build/compiled/res.zip"
"$BT/aapt2" link -I "$PLAT" --manifest "$DIAL_DIR/src/AndroidManifest.xml" \
  --java "$DIAL_DIR/build/gen" -o "$DIAL_DIR/build/unsigned.apk" "$DIAL_DIR/build/compiled/res.zip" \
  --auto-add-overlay --min-sdk-version 30 --target-sdk-version 36
"$JAVAC" -source 11 -target 11 -cp "$PLAT" -d "$DIAL_DIR/build/classes" \
  "$DIAL_DIR/build/gen/com/vencut/radialdial/R.java" \
  "$DIAL_DIR/src/java/com/vencut/radialdial/MainActivity.java" \
  "$DIAL_DIR/src/java/com/vencut/radialdial/RadialDialView.java"
"$BT/d8" --lib "$PLAT" --min-api 30 --output "$DIAL_DIR/build/dex" \
  $(find "$DIAL_DIR/build/classes" -name "*.class")
cp "$DIAL_DIR/build/unsigned.apk" "$DIAL_DIR/build/with_dex.apk"
zip -j "$DIAL_DIR/build/with_dex.apk" "$DIAL_DIR/build/dex/classes.dex"
"$BT/zipalign" -f -p 4 "$DIAL_DIR/build/with_dex.apk" "$DIAL_DIR/build/aligned.apk"
"$JAVA" -jar "$BT/lib/apksigner.jar" sign \
  --ks "$KS" --ks-pass "pass:$PASS" --key-pass "pass:$PASS" \
  --ks-key-alias ultramodular \
  --out "$DIAL_DIR/build/RadialDial.apk" "$DIAL_DIR/build/aligned.apk"

echo "Done:"
ls -lh "$WF_DIR/build/UltraModular.apk" "$DIAL_DIR/build/RadialDial.apk"
