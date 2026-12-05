#!/usr/bin/env python3
"""r149 native: two things the adhan screen and the permanent notification still needed.

1. AdhanService: the adhan notification's full-screen intent carried no destination, so the app opened on
   its home screen and only the page's 2.5s poll could bring the adhan screen up. The intent now carries
   zadRoute = "adhan:<name>", and tapping the notification lands on the adhan screen too.
2. pn_custom.xml: the permanent notification is smaller and tidy — 26dp logo, the prayer name on one line
   and a compact countdown chip, all inside one 64dp row. The two hidden frame views stay in the tree so
   the existing colour code keeps working.
"""
p = "native/AdhanService.java"
s = open(p, encoding="utf-8").read()

old = """            PendingIntent open = openAppIntent();
            if (open != null) nb.setContentIntent(open);
            if (open != null) nb.setFullScreenIntent(open, true); // r141: the adhan screen on the lock screen (best effort)
"""
new = """            PendingIntent open = openAppIntent();
            // r149: the notification carries the adhan screen's own destination, so the app opens on the
            // screen itself (closed, in the background, or on the lock screen) instead of the home page
            Intent scr = new Intent(Intent.ACTION_MAIN);
            scr.addCategory(Intent.CATEGORY_LAUNCHER);
            scr.setClassName(getPackageName(), getPackageName() + ".MainActivity");
            scr.putExtra("zadRoute", "adhan:" + name);
            scr.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
            PendingIntent scrPi = PendingIntent.getActivity(this, 4601, scr, fl);
            if (open != null) nb.setContentIntent(scrPi);
            nb.setFullScreenIntent(scrPi, true);
"""
assert s.count(old) == 1, ("r149 native: full-screen intent anchor", s.count(old))
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)

XML = '''<?xml version="1.0" encoding="utf-8"?>
<!-- r149: the permanent notification, smaller and tidy. Everything stays inside one 64dp row:
     26dp logo, the prayer name on one line, and a compact countdown chip. The two frame views stay in
     the tree (gone) so the existing colour code keeps working. -->
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/pn_root"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:layoutDirection="rtl"
    android:background="@drawable/pn_bg"
    android:paddingStart="10dp"
    android:paddingEnd="10dp"
    android:paddingTop="7dp"
    android:paddingBottom="7dp">
    <ImageView
        android:layout_width="26dp"
        android:layout_height="26dp"
        android:src="@drawable/ic_launcher_bg_art"
        android:scaleType="centerInside" />
    <ImageView
        android:id="@+id/pn_name_frame"
        android:layout_width="0dp"
        android:layout_height="0dp"
        android:visibility="gone"
        android:src="@drawable/pn_frame_name" />
    <ImageView
        android:id="@+id/pn_time_frame"
        android:layout_width="0dp"
        android:layout_height="0dp"
        android:visibility="gone"
        android:src="@drawable/pn_frame_time" />
    <TextView
        android:id="@+id/pn_name"
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:layout_marginStart="9dp"
        android:layout_marginEnd="9dp"
        android:includeFontPadding="false"
        android:maxLines="1"
        android:ellipsize="end"
        android:gravity="center_vertical|start"
        android:textColor="#FFFFFF"
        android:textStyle="bold"
        android:autoSizeTextType="uniform"
        android:autoSizeMinTextSize="12sp"
        android:autoSizeMaxTextSize="16sp"
        android:autoSizeStepGranularity="1sp"
        android:textSize="16sp" />
    <LinearLayout
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:orientation="horizontal"
        android:gravity="center_vertical"
        android:layoutDirection="ltr"
        android:background="@drawable/pn_chip"
        android:paddingStart="9dp"
        android:paddingEnd="9dp"
        android:paddingTop="4dp"
        android:paddingBottom="4dp">
        <TextView
            android:id="@+id/pn_label"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:includeFontPadding="false"
            android:text="متبقي"
            android:textColor="#B7A06A"
            android:textSize="9sp" />
        <Chronometer
            android:id="@+id/pn_time"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginStart="5dp"
            android:includeFontPadding="false"
            android:maxLines="1"
            android:textColor="#F0CF7F"
            android:textStyle="bold"
            android:textSize="19sp" />
    </LinearLayout>
</LinearLayout>
'''
open("native/pn_custom.xml", "w", encoding="utf-8").write(XML)
print("r149 native: adhan notification routes to the adhan screen; permanent notification rebuilt")
