package __PKG__;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.SystemClock;
import android.view.View;
import android.widget.RemoteViews;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** Local-only home-screen widgets. The host renders the countdown without per-second app work. */
public class ZadWidget extends AppWidgetProvider {
    public static class Dhikr extends ZadWidget {}
    public static class Ayah extends ZadWidget {}
    public static class Tracker extends ZadWidget {}
    public static class Fasting extends ZadWidget {}
    private static long lastRefresh;
    public static void refresh(Context c) {
        long now=System.currentTimeMillis();
        if(now-lastRefresh<1000) return;
        lastRefresh=now;
        AppWidgetManager am=AppWidgetManager.getInstance(c);
        Class<?>[] all={ZadWidget.class,Dhikr.class,Ayah.class,Tracker.class,Fasting.class};
        for(Class<?> cl:all) for(int id:am.getAppWidgetIds(new ComponentName(c,cl))) paint(c,am,id,cl);
    }
    @Override public void onUpdate(Context c, AppWidgetManager am,int[] ids) {
        for(int id:ids) paint(c,am,id,getClass());
    }
    private static void paint(Context c,AppWidgetManager am,int id,Class<?> kind) {
        SharedPreferences sp=c.getSharedPreferences("adhan",Context.MODE_PRIVATE);
        RemoteViews v=new RemoteViews(c.getPackageName(),R.layout.zad_widget);
        String title="الصلاة القادمة",body="افتح التطبيق لتحديث المواقيت",source="زاد المؤمن";
        java.util.TimeZone zone=java.util.TimeZone.getTimeZone(sp.getString("tz","Africa/Cairo"));
        SimpleDateFormat df=new SimpleDateFormat("yyyy-MM-dd",Locale.US);df.setTimeZone(zone);
        boolean fresh=df.format(new Date()).equals(sp.getString("widgetDate",""));
        long next=Long.MAX_VALUE;String name="";
        for(String row:sp.getString("times","").split(";")) {
            String[] p=row.split("\\|");
            if(p.length!=2) continue;
            try {long t=Long.parseLong(p[0]);if(t>System.currentTimeMillis()&&t<next){next=t;name=p[1];}} catch(Exception ignored){}
        }
        v.setViewVisibility(R.id.zw_timer,View.GONE);
        if(kind==ZadWidget.class && next!=Long.MAX_VALUE) {
            SimpleDateFormat tf=new SimpleDateFormat("h:mm a",new Locale("ar"));tf.setTimeZone(zone);body=name+"  "+tf.format(new Date(next));
            source="المتبقي للأذان · اضغط لفتح المواقيت";
            v.setViewVisibility(R.id.zw_timer,View.VISIBLE);
            v.setChronometer(R.id.zw_timer,SystemClock.elapsedRealtime()+next-System.currentTimeMillis(),null,true);
            v.setChronometerCountDown(R.id.zw_timer,true);
        } else if(kind==Dhikr.class) {
            title="ذِكْر اليوم";body=sp.getString("widgetDhikr","افتح التطبيق لتحديث الذكر");source=sp.getString("widgetDhikrSource","");
        } else if(kind==Ayah.class) {
            title="آية اليوم";body=sp.getString("widgetAyah","افتح التطبيق لتحديث الآية");source=sp.getString("widgetAyahSource","");
        } else if(kind==Tracker.class) {
            title="صلوات اليوم";body=sp.getString("widgetTracker","افتح التطبيق لتحديث المتابعة");source="من تسجيلك داخل التطبيق";
        } else if(kind==Fasting.class) {
            title="السحور والإفطار";body=sp.getString("widgetFasting","افتح التطبيق لتحديث المواقيت");source="السحور ينتهي عند الفجر · الإفطار عند المغرب";
        }
        if(kind!=ZadWidget.class&&!fresh){body="افتح التطبيق لتحديث بيانات اليوم";source="البيانات السابقة لا تُعرض كي لا تُفهم على أنها بيانات اليوم";}
        v.setTextViewText(R.id.zw_title,title);v.setTextViewText(R.id.zw_body,body);v.setTextViewText(R.id.zw_source,source);
        Intent open=c.getPackageManager().getLaunchIntentForPackage(c.getPackageName());
        if(open!=null){open.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP);v.setOnClickPendingIntent(R.id.zw_root,PendingIntent.getActivity(c,id,open,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE));}
        am.updateAppWidget(id,v);
    }
}
