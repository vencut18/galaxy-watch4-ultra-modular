package com.vencut.radialdial;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.os.Bundle;
import android.provider.Settings;
import android.view.InputDevice;
import android.view.MotionEvent;
import android.view.WindowManager;
import android.widget.Toast;

public class MainActivity extends Activity {

    private RadialDialView dialView;

    static final class DialItem {
        final String label;
        final String sub;
        final String glyph;
        final int color;
        final String pkg;
        final String action;

        DialItem(String label, String sub, String glyph, int color, String pkg, String action) {
            this.label = label;
            this.sub = sub;
            this.glyph = glyph;
            this.color = color;
            this.pkg = pkg;
            this.action = action;
        }
    }

    private final DialItem[] items = new DialItem[] {
        new DialItem("Flashlight", "QUICK TORCH",   "F", Color.parseColor("#FBBF24"), "com.samsung.android.watch.flashlight", null),
        new DialItem("Health",     "WORKOUT / HR",  "H", Color.parseColor("#10B981"), "com.samsung.android.wear.shealth", null),
        new DialItem("Timer",      "COUNTDOWN",     "T", Color.parseColor("#FF6B1A"), "com.samsung.android.watch.timer", null),
        new DialItem("Compass",    "BEARING",       "C", Color.parseColor("#94A3B8"), "com.samsung.android.watch.compass", null),
        new DialItem("Media",      "NOW PLAYING",   "M", Color.parseColor("#A855F7"), "com.samsung.android.mediacontroller", null),
        new DialItem("Wi-Fi",      "NETWORK",       "W", Color.parseColor("#0EA5E9"), null, Settings.ACTION_WIFI_SETTINGS),
        new DialItem("Battery",    "POWER STATUS",  "B", Color.parseColor("#34D399"), null, Intent.ACTION_POWER_USAGE_SUMMARY),
        new DialItem("Settings",   "WATCH SYSTEM",  "S", Color.parseColor("#64748B"), null, Settings.ACTION_SETTINGS),
    };

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        dialView = new RadialDialView(this, items, this::launchItem);
        setContentView(dialView);
        dialView.requestFocus();
    }

    @Override
    public boolean onGenericMotionEvent(MotionEvent event) {
        if (event.getAction() == MotionEvent.ACTION_SCROLL
                && event.isFromSource(InputDevice.SOURCE_ROTARY_ENCODER)) {
            float delta = -event.getAxisValue(MotionEvent.AXIS_SCROLL);
            if (delta != 0f) {
                dialView.rotateBy(delta > 0 ? 1 : -1);
                return true;
            }
        }
        return super.onGenericMotionEvent(event);
    }

    private void launchItem(DialItem item) {
        Intent intent = null;
        try {
            if (item.pkg != null) {
                intent = getPackageManager().getLaunchIntentForPackage(item.pkg);
            }
            if (intent == null && item.action != null) {
                intent = new Intent(item.action);
            }
            if (intent == null && item.pkg != null) {
                intent = new Intent(Settings.ACTION_SETTINGS);
            }
            if (intent != null) {
                intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                startActivity(intent);
            }
        } catch (Exception e) {
            Toast.makeText(this, "Unavailable: " + item.label, Toast.LENGTH_SHORT).show();
        }
    }
}
