"""Patch the generated Capacitor Android project with periodic feed sync support."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PACKAGE = json.loads((ROOT / "capacitor.config.json").read_text(encoding="utf-8"))["appId"]
JAVA_PACKAGE = PACKAGE.replace(".", "/")
JAVA_DIR = ROOT / "android/app/src/main/java" / JAVA_PACKAGE
JAVA_DIR.mkdir(parents=True, exist_ok=True)
(JAVA_DIR / "ExamPulseSyncPlugin.java").write_text("""package __PACKAGE__;
import android.content.Context;
import android.content.SharedPreferences;
import androidx.work.*;
import com.getcapacitor.*;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.concurrent.TimeUnit;
@CapacitorPlugin(name = "ExamPulseSync")
public class ExamPulseSyncPlugin extends Plugin {
  @Override public void load() { schedulePeriodic(); }
  private void schedulePeriodic() {
    Constraints c = new Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build();
    PeriodicWorkRequest r = new PeriodicWorkRequest.Builder(ExamPulseFeedWorker.class, 15, TimeUnit.MINUTES).setConstraints(c).build();
    WorkManager.getInstance(getContext()).enqueueUniquePeriodicWork("exam_pulse_periodic_feed_sync", ExistingPeriodicWorkPolicy.KEEP, r);
  }
  @PluginMethod public void scheduleBackgroundSync(PluginCall call) { schedulePeriodic(); call.resolve(); }
  @PluginMethod public void syncNow(PluginCall call) {
    Constraints c = new Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build();
    OneTimeWorkRequest r = new OneTimeWorkRequest.Builder(ExamPulseFeedWorker.class).setConstraints(c).build();
    WorkManager.getInstance(getContext()).enqueueUniqueWork("exam_pulse_immediate_feed_sync", ExistingWorkPolicy.REPLACE, r); call.resolve();
  }
  @PluginMethod public void getCachedFeed(PluginCall call) {
    SharedPreferences p = getContext().getSharedPreferences("exam_pulse_feed", Context.MODE_PRIVATE);
    JSObject out = new JSObject(); out.put("feed", p.getString("feed", "")); out.put("updatedAt", p.getString("updatedAt", "")); call.resolve(out);
  }
  @PluginMethod public void cacheFeed(PluginCall call) {
    String feed = call.getString("feed", "");
    if (feed.isEmpty()) { call.reject("Feed is empty"); return; }
    getContext().getSharedPreferences("exam_pulse_feed", Context.MODE_PRIVATE).edit().putString("feed", feed).putString("updatedAt", call.getString("updatedAt", "")).apply(); call.resolve();
  }
}
""".replace("__PACKAGE__", PACKAGE), encoding="utf-8")
(JAVA_DIR / "ExamPulseFeedWorker.java").write_text("""package __PACKAGE__;
import android.content.Context;
import android.content.SharedPreferences;
import androidx.annotation.NonNull;
import androidx.work.Worker;
import androidx.work.WorkerParameters;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import org.json.JSONObject;
import org.json.JSONArray;
public class ExamPulseFeedWorker extends Worker {
  private static final String FEED_URL = "https://raw.githubusercontent.com/mahaveerfamily1224-cpu/EXAM-PULSE/main/app/data/published-jobs.json";
  public ExamPulseFeedWorker(@NonNull Context c, @NonNull WorkerParameters p) { super(c,p); }
  @NonNull @Override public Result doWork() {
    HttpURLConnection conn = null;
    try {
      conn = (HttpURLConnection)new URL(FEED_URL).openConnection();
      conn.setConnectTimeout(12000); conn.setReadTimeout(15000); conn.setRequestProperty("Cache-Control","no-cache");
      conn.setRequestProperty("User-Agent","EXAM-PULSE-Android-Sync/1.0");
      int status = conn.getResponseCode(); if(status < 200 || status >= 300) return Result.retry();
      try(InputStream in=conn.getInputStream(); ByteArrayOutputStream out=new ByteArrayOutputStream()) {
        byte[] buf=new byte[8192]; int n;
        while((n=in.read(buf))!=-1){out.write(buf,0,n);if(out.size()>5000000)return Result.failure();}
        String feed=out.toString("UTF-8"); JSONObject json=new JSONObject(feed);
        if(!(json.opt("jobs") instanceof JSONArray)) return Result.retry();
        SharedPreferences prefs=getApplicationContext().getSharedPreferences("exam_pulse_feed",Context.MODE_PRIVATE);
        prefs.edit().putString("feed",feed).putString("updatedAt",json.optString("generated_at","")).apply();
      }
      return Result.success();
    } catch(Exception e) { return Result.retry(); }
    finally { if(conn!=null) conn.disconnect(); }
  }
}
""".replace("__PACKAGE__", PACKAGE), encoding="utf-8")
main = JAVA_DIR / "MainActivity.java"
if not main.exists(): raise SystemExit("Generated MainActivity.java not found: " + str(main))
main.write_text("""package __PACKAGE__;
import android.os.Bundle;
import com.getcapacitor.BridgeActivity;
public class MainActivity extends BridgeActivity {
  @Override public void onCreate(Bundle savedInstanceState) {
    registerPlugin(ExamPulseSyncPlugin.class);
    super.onCreate(savedInstanceState);
  }
}
""".replace("__PACKAGE__", PACKAGE), encoding="utf-8")
gradle = ROOT / "android/app/build.gradle"
text = gradle.read_text(encoding="utf-8")
if "androidx.work:work-runtime" not in text:
  text, count = re.subn(r"dependencies\s*\{", lambda m: m.group(0) + '\n    implementation "androidx.work:work-runtime:2.9.1"', text, count=1)
  if count != 1: raise SystemExit("Could not find app dependencies block")
  gradle.write_text(text, encoding="utf-8")

# Render the brand artwork as legacy and adaptive Android launcher icons.
try:
    import cairosvg
    from pathlib import Path
    icon_svg = ROOT / "app/assets/exam-pulse-icon.svg"
    if icon_svg.exists():
        svg = icon_svg.read_text(encoding="utf-8")
        # Keep full-bleed artwork for legacy launchers and render adaptive foregrounds
        # at Android's 108dp safe-canvas size for each density.
        legacy_sizes = {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}
        adaptive_sizes = {"mdpi":108,"hdpi":162,"xhdpi":216,"xxhdpi":324,"xxxhdpi":432}
        foreground_svg = re.sub(r'<rect width="512" height="512" rx="112" fill="[^"]+"\\s*/>', '', svg, count=1)
        for density, size in legacy_sizes.items():
            res = ROOT / "android/app/src/main/res" / f"mipmap-{density}"
            res.mkdir(parents=True, exist_ok=True)
            png = cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=size, output_height=size)
            (res / "ic_launcher.png").write_bytes(png)
            (res / "ic_launcher_round.png").write_bytes(png)
            adaptive_size = adaptive_sizes[density]
            foreground = cairosvg.svg2png(bytestring=foreground_svg.encode("utf-8"), output_width=adaptive_size, output_height=adaptive_size)
            (res / "ic_launcher_foreground.png").write_bytes(foreground)
        values = ROOT / "android/app/src/main/res/values"
        values.mkdir(parents=True, exist_ok=True)
        (values / "ic_launcher_background.xml").write_text(
            '<resources><color name="ic_launcher_background">#10243A</color></resources>\n',
            encoding="utf-8")
        adaptive = ROOT / "android/app/src/main/res/mipmap-anydpi-v26"
        adaptive.mkdir(parents=True, exist_ok=True)
        adaptive_xml = '''<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
  <background android:drawable="@color/ic_launcher_background"/>
  <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>
'''
        (adaptive / "ic_launcher.xml").write_text(adaptive_xml, encoding="utf-8")
        (adaptive / "ic_launcher_round.xml").write_text(adaptive_xml, encoding="utf-8")
        print("Generated EXAM PULSE legacy and adaptive Android launcher icons.")
except Exception as exc:
    raise SystemExit("Could not generate Android launcher icons: " + str(exc))

print("Configured WorkManager background feed sync.")
