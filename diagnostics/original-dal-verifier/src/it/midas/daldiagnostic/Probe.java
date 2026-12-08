package it.midas.daldiagnostic;

import android.app.Activity;
import android.app.Instrumentation;
import android.content.Context;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.os.Bundle;
import com.solana.digitalassetlinks.AndroidAppPackageVerifier;
import org.json.JSONArray;
import org.json.JSONObject;
import java.net.URI;
import java.net.Proxy;
import java.net.ProxySelector;
import java.security.MessageDigest;
import java.util.Locale;

public final class Probe extends Instrumentation {
    private static final String TARGET = "it.midas.pocketscan.identityreview";
    private static final String EXPECTED = "0db79f41466677902b5f366f18721d6e9729dc62b4be96ff3f6108a337b8accb";
    private static final URI IDENTITY = URI.create("https://square-dawn-518c.rzzmhl1.workers.dev/pocket-scan-review/");
    @Override public void onCreate(Bundle args) { super.onCreate(args); start(); }

    private static String hex(byte[] data) {
        StringBuilder s = new StringBuilder();
        for (byte b : data) s.append(String.format(Locale.ROOT, "%02x", b & 255));
        return s.toString();
    }
    private static JSONObject verify(PackageManager pm, String pkg, URI uri) throws Exception {
        JSONObject row = new JSONObject();
        long t = System.nanoTime();
        try {
            // Instantiate original upstream class without any subclass or network override.
            boolean verified = new AndroidAppPackageVerifier(pm).verify(pkg, uri);
            row.put("verified", verified);
        } catch (Exception e) {
            JSONArray types = new JSONArray();
            for (Throwable x=e; x!=null && types.length()<6; x=x.getCause())
                types.put(x.getClass().getSimpleName());
            row.put("exception_chain", types);
        }
        row.put("elapsed_ms", (System.nanoTime()-t)/1000000);
        return row;
    }
    @Override public void onStart() {
        Bundle result = new Bundle();
        JSONObject report = new JSONObject();
        try {
            Context c = getTargetContext();
            PackageManager pm = c.getPackageManager();
            PackageInfo info = pm.getPackageInfo(TARGET, PackageManager.GET_SIGNING_CERTIFICATES);
            Signature[] signatures = info.signingInfo.getApkContentsSigners();
            boolean cert = signatures.length==1 && EXPECTED.equals(hex(MessageDigest.getInstance("SHA-256").digest(signatures[0].toByteArray())));
            report.put("package", TARGET);
            report.put("actual_installed_cert_matches", cert);
            report.put("uid_observed", pm.getPackageUid(TARGET, 0) >= 10000);
            report.put("scope", "Actual Android PackageManager; original DAL v1.0.4 sources; independent diagnostic app, not the official wallet");
            if (!cert) throw new IllegalStateException("Pinned target certificate mismatch");
            JSONArray proxies = new JSONArray();
            for (Proxy p : ProxySelector.getDefault().select(IDENTITY)) proxies.put(p.type().toString());
            report.put("proxy_types",proxies);
            JSONArray trials = new JSONArray();
            for (int i=0;i<3;i++) trials.put(verify(pm,TARGET,IDENTITY));
            report.put("positive_trials",trials);
            report.put("wrong_package_control",verify(pm,c.getPackageName(),IDENTITY));
            report.put("insecure_uri_control",verify(pm,TARGET,URI.create("http://square-dawn-518c.rzzmhl1.workers.dev/pocket-scan-review/")));
            report.put("completed",true);
        } catch(Exception e) {
            try { report.put("completed",false); report.put("error_type",e.getClass().getSimpleName()); } catch(Exception ignored) {}
        }
        result.putString("MIDAS_DAL_REPORT",report.toString());
        finish(Activity.RESULT_OK,result);
    }
}

