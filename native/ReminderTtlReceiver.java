package __PKG__;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/** Fires when one or more JS-scheduled reminders outlived their TTL: cancels them and re-arms for the next. */
public class ReminderTtlReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context ctx, Intent intent) {
        AdhanNotifierPlugin.runTtlJanitor(ctx);
    }
}
