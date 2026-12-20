package com.vencut.radialdial;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RadialGradient;
import android.graphics.Shader;
import android.graphics.Typeface;
import android.view.HapticFeedbackConstants;
import android.view.MotionEvent;
import android.view.View;

class RadialDialView extends View {

    interface OnSelectListener {
        void onSelect(MainActivity.DialItem item);
    }

    private final MainActivity.DialItem[] items;
    private final OnSelectListener listener;
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path notchPath = new Path();

    private int selectedIndex = 0;
    private float currentAngle = 0f;
    private float targetAngle = 0f;
    private float flashAlpha = 0f;
    private long lastFrameNs = 0L;

    private static final int ACCENT = Color.parseColor("#0EA5E9");

    RadialDialView(Context context, MainActivity.DialItem[] items, OnSelectListener listener) {
        super(context);
        this.items = items;
        this.listener = listener;
        setFocusable(true);
        setFocusableInTouchMode(true);
        setHapticFeedbackEnabled(true);
        setBackgroundColor(Color.BLACK);
    }

    void rotateBy(int step) {
        selectedIndex = (selectedIndex + step + items.length) % items.length;
        targetAngle += step * (360f / items.length);
        performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK);
        postInvalidateOnAnimation();
    }

    @Override
    public boolean onTouchEvent(MotionEvent e) {
        if (e.getAction() == MotionEvent.ACTION_UP) {
            float cx = getWidth() / 2f;
            float cy = getHeight() / 2f;
            float dx = e.getX() - cx;
            float dy = e.getY() - cy;
            float dist = (float) Math.hypot(dx, dy);
            float hubR = Math.min(getWidth(), getHeight()) * 0.175f;

            if (dist <= hubR) {
                flashAlpha = 1f;
                performHapticFeedback(HapticFeedbackConstants.CONFIRM);
                postInvalidateOnAnimation();
                listener.onSelect(items[selectedIndex]);
                return true;
            }
            // Tap near an orbiting icon selects it directly; otherwise left/right steps
            float orbitR = Math.min(getWidth(), getHeight()) * 0.33f;
            float stepDeg = 360f / items.length;
            for (int i = 0; i < items.length; i++) {
                float rel = ((i * stepDeg - targetAngle) % 360f + 540f) % 360f - 180f;
                double rad = Math.toRadians(rel - 90f);
                float ix = cx + (float) Math.cos(rad) * orbitR;
                float iy = cy + (float) Math.sin(rad) * orbitR;
                if (Math.hypot(e.getX() - ix, e.getY() - iy) < orbitR * 0.24f) {
                    if (i == selectedIndex) {
                        flashAlpha = 1f;
                        listener.onSelect(items[selectedIndex]);
                    } else {
                        int diff = Math.round(rel / stepDeg);
                        if (diff != 0) rotateBy(diff);
                    }
                    return true;
                }
            }
            rotateBy(dx >= 0 ? 1 : -1);
            return true;
        }
        return true;
    }

    @Override
    protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        long now = System.nanoTime();
        float dt = lastFrameNs == 0L ? 0.016f : Math.min(0.05f, (now - lastFrameNs) / 1e9f);
        lastFrameNs = now;

        float w = getWidth();
        float h = getHeight();
        float cx = w / 2f;
        float cy = h / 2f;
        float scale = Math.min(w, h) / 450f;

        // Exponential smooth easing (butter-smooth 60fps spring feel)
        float lerp = 1f - (float) Math.exp(-14f * dt);
        currentAngle += (targetAngle - currentAngle) * lerp;
        if (flashAlpha > 0f) flashAlpha = Math.max(0f, flashAlpha - dt * 3.5f);

        canvas.drawColor(Color.BLACK);

        // Outer rotating precision detent ring
        canvas.save();
        canvas.translate(cx, cy);
        canvas.rotate(-currentAngle);
        paint.setStyle(Paint.Style.STROKE);
        for (int i = 0; i < 48; i++) {
            double rad = Math.toRadians(i * 7.5f);
            boolean major = (i % 6 == 0);
            paint.setColor(major ? ACCENT : Color.argb(65, 255, 255, 255));
            paint.setStrokeWidth((major ? 3.2f : 1.5f) * scale);
            float rIn = 204f * scale;
            float rOut = 216f * scale;
            canvas.drawLine(
                (float) Math.cos(rad) * rIn, (float) Math.sin(rad) * rIn,
                (float) Math.cos(rad) * rOut, (float) Math.sin(rad) * rOut,
                paint
            );
        }
        canvas.restore();

        // Top selection pointer notch
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(ACCENT);
        notchPath.reset();
        notchPath.moveTo(cx, 28f * scale);
        notchPath.lineTo(cx - 8f * scale, 13f * scale);
        notchPath.lineTo(cx + 8f * scale, 13f * scale);
        notchPath.close();
        canvas.drawPath(notchPath, paint);

        // Orbiting app nodes
        float stepDeg = 360f / items.length;
        float orbitR = 148f * scale;
        paint.setTextAlign(Paint.Align.CENTER);
        paint.setTypeface(Typeface.create(Typeface.SANS_SERIF, Typeface.BOLD));

        for (int i = 0; i < items.length; i++) {
            MainActivity.DialItem item = items[i];
            float rel = ((i * stepDeg - currentAngle) % 360f + 540f) % 360f - 180f;
            double rad = Math.toRadians(rel - 90f);
            float ix = cx + (float) Math.cos(rad) * orbitR;
            float iy = cy + (float) Math.sin(rad) * orbitR;
            float focus = Math.max(0f, 1f - Math.abs(rel) / 65f);
            float nodeR = (25f + focus * 14f) * scale;

            int alpha = Math.round((0.42f + focus * 0.58f) * 255f);
            paint.setStyle(Paint.Style.FILL);
            paint.setColor(focus > 0.65f ? item.color : Color.rgb(28, 32, 41));
            paint.setAlpha(alpha);
            canvas.drawCircle(ix, iy, nodeR, paint);

            paint.setStyle(Paint.Style.STROKE);
            paint.setColor(focus > 0.65f ? Color.WHITE : Color.rgb(52, 58, 72));
            paint.setStrokeWidth((focus > 0.65f ? 2.5f : 1.2f) * scale);
            paint.setAlpha(alpha);
            canvas.drawCircle(ix, iy, nodeR, paint);

            paint.setStyle(Paint.Style.FILL);
            paint.setColor(focus > 0.65f ? Color.BLACK : Color.rgb(229, 231, 235));
            paint.setAlpha(alpha);
            paint.setTextSize((18f + focus * 8f) * scale);
            float textY = iy - (paint.descent() + paint.ascent()) / 2f;
            canvas.drawText(item.glyph, ix, textY, paint);
        }

        // Center hub glow + button
        MainActivity.DialItem cur = items[selectedIndex];
        paint.setAlpha(255);
        int gColor = Color.argb(Math.round((0.24f + flashAlpha * 0.3f) * 255f),
                Color.red(cur.color), Color.green(cur.color), Color.blue(cur.color));
        paint.setShader(new RadialGradient(cx, cy, 94f * scale, gColor, Color.TRANSPARENT, Shader.TileMode.CLAMP));
        canvas.drawCircle(cx, cy, 94f * scale, paint);
        paint.setShader(null);

        float hubR = 72f * scale;
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(flashAlpha > 0.2f ? cur.color : Color.rgb(18, 21, 28));
        canvas.drawCircle(cx, cy, hubR, paint);

        paint.setStyle(Paint.Style.STROKE);
        paint.setColor(cur.color);
        paint.setStrokeWidth(2.6f * scale);
        canvas.drawCircle(cx, cy, hubR, paint);

        paint.setStyle(Paint.Style.FILL);
        paint.setColor(flashAlpha > 0.2f ? Color.BLACK : Color.WHITE);
        paint.setTextSize(22f * scale);
        canvas.drawText(cur.label, cx, cy - 6f * scale, paint);

        paint.setColor(flashAlpha > 0.2f ? Color.DKGRAY : cur.color);
        paint.setTextSize(10.5f * scale);
        canvas.drawText(cur.sub, cx, cy + 16f * scale, paint);

        paint.setColor(Color.argb(120, 255, 255, 255));
        paint.setTextSize(9f * scale);
        canvas.drawText("TWIST BEZEL · TAP TO OPEN", cx, cy + 36f * scale, paint);

        if (Math.abs(targetAngle - currentAngle) > 0.08f || flashAlpha > 0f) {
            postInvalidateOnAnimation();
        }
    }
}
