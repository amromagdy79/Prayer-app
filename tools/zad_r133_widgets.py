#!/usr/bin/env python3
"""r133: native, local-only home-screen widgets. Runs after native app setup."""
from pathlib import Path
import re
base=Path('android/app/src/main')
src=next((base/'java').rglob('MainActivity.java')).parent
pkg=re.search(r'package ([^;]+);',(src/'MainActivity.java').read_text())[1]
(src/'ZadWidget.java').write_text(Path('native/ZadWidget.java').read_text().replace('__PKG__',pkg))
res=base/'res'
for folder in ['layout','drawable','xml']:(res/folder).mkdir(exist_ok=True)
(res/'drawable/zw_background.xml').write_text('''<shape xmlns:android="http://schemas.android.com/apk/res/android"><solid android:color="#F5F0E2"/><corners android:radius="24dp"/><padding android:left="16dp" android:right="16dp" android:top="12dp" android:bottom="12dp"/></shape>''')
(res/'layout/zad_widget.xml').write_text('''<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android" android:id="@+id/zw_root" android:layout_width="match_parent" android:layout_height="match_parent" android:orientation="vertical" android:gravity="center_vertical" android:layoutDirection="rtl" android:background="@drawable/zw_background">
<TextView android:id="@+id/zw_title" android:layout_width="match_parent" android:layout_height="wrap_content" android:textSize="13sp" android:textColor="#607778" android:gravity="right" android:maxLines="1"/>
<TextView android:id="@+id/zw_body" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="5dp" android:textSize="21sp" android:textStyle="bold" android:textColor="#104D5B" android:gravity="right" android:maxLines="4" android:ellipsize="end"/>
<Chronometer android:id="@+id/zw_timer" android:layout_width="match_parent" android:layout_height="wrap_content" android:textSize="26sp" android:textColor="#104D5B" android:gravity="right" android:countDown="true"/>
<TextView android:id="@+id/zw_source" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="6dp" android:textSize="11sp" android:textColor="#607778" android:gravity="right" android:maxLines="2"/>
</LinearLayout>''')
items=[('prayer','ZadWidget','الصلاة القادمة'),('dhikr','ZadWidget$Dhikr','ذِكْر اليوم'),('ayah','ZadWidget$Ayah','آية اليوم'),('tracker','ZadWidget$Tracker','صلوات اليوم'),('fasting','ZadWidget$Fasting','السحور والإفطار')]
manifest=base/'AndroidManifest.xml';s=manifest.read_text();entries=''
for key,cl,label in items:
 (res/('xml/zw_'+key+'.xml')).write_text('''<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android" android:minWidth="250dp" android:minHeight="110dp" android:minResizeWidth="180dp" android:minResizeHeight="100dp" android:updatePeriodMillis="1800000" android:initialLayout="@layout/zad_widget" android:resizeMode="horizontal|vertical" android:widgetCategory="home_screen"/>''')
 entries+=f'<receiver android:name=".{cl}" android:label="{label}" android:exported="true"><intent-filter><action android:name="android.appwidget.action.APPWIDGET_UPDATE"/></intent-filter><meta-data android:name="android.appwidget.provider" android:resource="@xml/zw_{key}"/></receiver>'
s=s.replace('</application>',entries+'</application>');manifest.write_text(s)
p=src/'AdhanNotifierPlugin.java';s=p.read_text();anchor='public class AdhanNotifierPlugin extends Plugin {'
s=s.replace(anchor,anchor+'''
    @PluginMethod
    public void widgetData(PluginCall call) {
        android.content.SharedPreferences.Editor e=getContext().getSharedPreferences("adhan",Context.MODE_PRIVATE).edit();
        String[] keys={"widgetDate","widgetDhikr","widgetDhikrSource","widgetAyah","widgetAyahSource","widgetTracker","widgetFasting"};
        for(String key:keys) e.putString(key,call.getString(key,""));
        e.apply();ZadWidget.refresh(getContext());call.resolve();
    }
''')
s=s.replace('        startService();\n        call.resolve();','        startService();\n        ZadWidget.refresh(getContext());\n        call.resolve();',1);p.write_text(s)
# Refresh current prayer on existing service tick. No new wakeups or foreground service.
p=src/'AdhanService.java';s=p.read_text();s=s.replace('            refresh();\n            handler.postDelayed', '            refresh();\n            ZadWidget.refresh(AdhanService.this);\n            handler.postDelayed',1);p.write_text(s)
print('r133 native widgets installed')
