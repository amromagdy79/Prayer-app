#!/usr/bin/env python3
"""r161: the permanent notification, the seal design he picked (1) at the size he picked (b).

1. native/pn_custom.xml becomes the seal card: the app emblem in its gold circle, the prayer name with
   the small gold cap above it, and the countdown on a cream pill. One row, same as before, just taller.
2. AdhanService: the navy gradient stays until he picks a card colour himself, and the countdown takes a
   colour that reads on the cream pill instead of the old dark-card gold.

The layout is written here (not only committed) because zad_r149_native.py rewrites the same file earlier
in the chain; this script runs after it and owns the final shape.
"""
n = 0


def rep(path, old, new, why):
    global n
    s = open(path, encoding="utf-8").read()
    assert s.count(old) == 1, "r161: %s -> found %d" % (why, s.count(old))
    open(path, "w", encoding="utf-8").write(s.replace(old, new))
    n += 1


XML = """<?xml version="1.0" encoding="utf-8"?>
<!-- r161: the permanent notification, the seal design at the size he picked (ب).
     Everything stays inside one row: the app emblem in its gold circle, the prayer name with its
     small gold cap above it, and the countdown on a cream pill. The two frame views stay in the tree
     (gone) so the existing colour code keeps working. -->
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/pn_root"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:layoutDirection="rtl"
    android:background="@drawable/pn_seal_bg"
    android:paddingStart="11dp"
    android:paddingEnd="11dp"
    android:paddingTop="8dp"
    android:paddingBottom="10dp">
    <ImageView
        android:id="@+id/pn_emblem"
        android:layout_width="40dp"
        android:layout_height="40dp"
        android:src="@drawable/pn_emblem"
        android:scaleType="fitCenter"
        android:contentDescription="@string/app_name" />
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
        android:layout_marginStart="11dp"
        android:layout_marginEnd="9dp"
        android:orientation="vertical">
        <TextView
            android:id="@+id/pn_cap"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:includeFontPadding="false"
            android:maxLines="1"
            android:text="الصلاة القادمة"
            android:textColor="#E8CD8A"
            android:fontFamily="@font/tajawal_400"
            android:textSize="10sp" />
        <TextView
            android:id="@+id/pn_name"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:includeFontPadding="false"
            android:maxLines="1"
            android:ellipsize="end"
            android:textColor="#FBF6E6"
            android:fontFamily="@font/tajawal_700"
            android:textSize="20sp" />
    </LinearLayout>
    <LinearLayout
        android:id="@+id/pn_pill"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:orientation="horizontal"
        android:gravity="center_vertical"
        android:background="@drawable/pn_seal_pill"
        android:paddingStart="10dp"
        android:paddingEnd="10dp"
        android:paddingTop="5dp"
        android:paddingBottom="5dp">
        <TextView
            android:id="@+id/pn_label"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:includeFontPadding="false"
            android:text="متبقي"
            android:textColor="#B48A2C"
            android:fontFamily="@font/tajawal_400"
            android:textSize="10sp" />
        <Chronometer
            android:id="@+id/pn_time"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginStart="5dp"
            android:includeFontPadding="false"
            android:maxLines="1"
            android:textDirection="ltr"
            android:textColor="#0B2658"
            android:fontFamily="@font/tajawal_700"
            android:textSize="24sp" />
    </LinearLayout>
</LinearLayout>
"""
open("native/pn_custom.xml", "w", encoding="utf-8").write(XML)
for need in ('@+id/pn_root', '@+id/pn_emblem', '@+id/pn_name', '@+id/pn_time', '@+id/pn_label',
             '@+id/pn_name_frame', '@+id/pn_time_frame', '@drawable/pn_seal_bg', '@drawable/pn_seal_pill',
             '@drawable/pn_emblem', '@font/tajawal_700'):
    assert need in XML, "r161: the layout lost " + need
n += 1

rep("native/AdhanService.java",
    '            rv.setInt(R.id.pn_root, "setBackgroundColor", card);',
    '            // r161: the seal card keeps its navy gradient until he picks a card colour himself\n'
    '            if (themed) rv.setInt(R.id.pn_root, "setBackgroundColor", card);',
    "seal background")

rep("native/AdhanService.java",
    '            rv.setTextColor(R.id.pn_name, textOn(card));\n'
    '            rv.setTextColor(R.id.pn_time, dig);\n'
    '            rv.setTextColor(R.id.pn_label, themed ? dig : 0xFFB7A06A);',
    '            // r161: the name sits on the seal card, the countdown sits on the cream pill\n'
    '            rv.setTextColor(R.id.pn_name, textOn(themed ? card : 0xFF0B2658));\n'
    '            int pillInk = contrast(dig, 0xFFFBF6E6) >= 4.5 ? dig : 0xFF0B2658;\n'
    '            rv.setTextColor(R.id.pn_time, pillInk);\n'
    '            rv.setTextColor(R.id.pn_label, contrast(dig, 0xFFFBF6E6) >= 4.5 ? dig : 0xFFB48A2C);',
    "seal colours")

print("r161: the seal notification, size (b) (%d edits)" % n)
