#!/usr/bin/env python3
"""r143 native: smaller persistent prayer notification (no second large icon, one slim row, 22dp logo)."""
p = "native/AdhanService.java"
s = open(p, encoding="utf-8").read()
old = "                .setLargeIcon(BitmapFactory.decodeResource(getResources(), R.drawable.ic_launcher_bg_art))\n"
assert s.count(old) == 1, "r143: setLargeIcon line not found once"
s = s.replace(old, "")
open(p, "w", encoding="utf-8").write(s)
XML = '''<?xml version="1.0" encoding="utf-8"?>
<!-- r143 slim persistent notification: 22dp logo, prayer name + "next prayer" on one line, gold countdown. Frames stay in the tree (gone) so the colour code keeps working. -->
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/pn_root"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:layoutDirection="rtl"
    android:background="@drawable/pn_bg"
    android:paddingStart="12dp"
    android:paddingEnd="12dp"
    android:paddingTop="6dp"
    android:paddingBottom="6dp">
    <ImageView
        android:layout_width="22dp"
        android:layout_height="22dp"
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
    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:orientation="horizontal"
        android:gravity="center_vertical"
        android:paddingStart="10dp"
        android:paddingEnd="8dp">
        <TextView
            android:id="@+id/pn_name"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:includeFontPadding="false"
            android:maxLines="1"
            android:textColor="#FFFFFF"
            android:textStyle="bold"
            android:textSize="16sp" />
        <TextView
            android:id="@+id/pn_label"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginStart="8dp"
            android:includeFontPadding="false"
            android:maxLines="1"
            android:text="الصلاة القادمة"
            android:textColor="#B7A06A"
            android:textSize="12sp" />
    </LinearLayout>
    <Chronometer
        android:id="@+id/pn_time"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:includeFontPadding="false"
        android:layoutDirection="ltr"
        android:textColor="#F0CF7F"
        android:textStyle="bold"
        android:textSize="20sp" />
</LinearLayout>
'''
open("native/pn_custom.xml", "w", encoding="utf-8").write(XML)
print("[r143] native: large icon removed, pn_custom.xml slimmed")
