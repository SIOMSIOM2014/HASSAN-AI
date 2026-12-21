from pathlib import Path
import re, shutil

root = Path("app/src/main")
main = root / "java/com/hassanai/assistant/MainActivity.kt"
manifest = root / "AndroidManifest.xml"
web = Path("web")
assets = root / "assets/studio"
if not main.exists() or not manifest.exists():
    raise SystemExit("Restored Android app source is missing.")
for name in ("index.html", "parking.html", "skywatch.html", "manifest.webmanifest", "sw.js", "icon.svg"):
    if not (web / name).exists():
        raise SystemExit(f"Missing web experience asset: {name}")
assets.mkdir(parents=True, exist_ok=True)
for name in ("index.html", "parking.html", "skywatch.html", "manifest.webmanifest", "sw.js"):
    shutil.copy2(web / name, assets / name)

activity = root / "java/com/hassanai/assistant/AiStudioActivity.kt"
activity.write_text(r'''package com.hassanai.assistant

import android.annotation.SuppressLint
import android.app.Activity
import android.os.Bundle
import android.view.View
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import android.widget.Toast

class AiStudioActivity : Activity() {
    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = android.graphics.Color.rgb(8, 13, 27)
        window.navigationBarColor = android.graphics.Color.rgb(8, 13, 27)
        val web = WebView(this)
        web.setBackgroundColor(android.graphics.Color.rgb(8, 13, 27))
        web.settings.javaScriptEnabled = true
        web.settings.domStorageEnabled = true
        web.settings.mediaPlaybackRequiresUserGesture = true
        web.settings.allowFileAccess = true
        web.settings.allowFileAccessFromFileURLs = true
        web.settings.allowUniversalAccessFromFileURLs = true
        web.settings.allowContentAccess = false
        web.settings.javaScriptCanOpenWindowsAutomatically = false
        web.settings.setSupportMultipleWindows(false)
        web.webChromeClient = WebChromeClient()
        web.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val url = request.url.toString()
                return !(url.startsWith("file:///android_asset/studio/") ||
                    url.startsWith("https://cdn.jsdelivr.net/"))
            }
        }
        setContentView(FrameLayout(this).apply { addView(web, FrameLayout.LayoutParams(-1, -1)) })
        val page = intent.getStringExtra("studio_page") ?: "index.html"
        val allowed = setOf("index.html", "parking.html", "skywatch.html")
        if (page !in allowed) {
            Toast.makeText(this, "الصفحة المطلوبة غير متاحة", Toast.LENGTH_SHORT).show()
            finish()
            return
        }
        web.loadUrl("file:///android_asset/studio/$page")
    }

    @Deprecated("Deprecated in Android")
    override fun onBackPressed() {
        val web = (findViewById<FrameLayout>(android.R.id.content)?.getChildAt(0) as? WebView)
        if (web?.canGoBack() == true) web.goBack() else super.onBackPressed()
    }
}
''', encoding="utf-8")

s = main.read_text(encoding="utf-8")
if "AiStudioActivity" not in s:
    anchor = '        b.addView(tile("✎  ابدأ محادثة جديدة","اكتب سؤالك واحصل على المساعدة"){openChat()})'
    if anchor not in s:
        raise SystemExit("Home screen insertion point not found; no partial Android UI patch applied.")
    addition = anchor + '''
        b.addView(tile("🚘  أكاديمية الركن","23 سيارة • مهام ركن ومكافآت افتراضية"){openStudio("parking.html")})
        b.addView(tile("🌌  مستكشف السماء","عرض فلكي تفاعلي من 10 شرائح وست وجهات"){openStudio("skywatch.html")})
        b.addView(tile("✦  AI GLOBAL Studio","افتح مركز الألعاب والعروض"){openStudio("index.html")})'''
    s = s.replace(anchor, addition, 1)
    s = s.replace('    private fun openChat(image:Boolean=false,prefill:String=""){', '''    private fun openStudio(page:String){startActivity(Intent(this,AiStudioActivity::class.java).putExtra("studio_page",page))}
    private fun openChat(image:Boolean=false,prefill:String=""){''', 1)
main.write_text(s, encoding="utf-8")

m = manifest.read_text(encoding="utf-8")
if "android.permission.INTERNET" not in m:
    m = re.sub(r"(<manifest[^>]*>)", r'\1\n    <uses-permission android:name="android.permission.INTERNET" />', m, count=1)
if 'android:name=".AiStudioActivity"' not in m:
    m = m.replace("</application>", '        <activity android:name=".AiStudioActivity" android:exported="false" android:hardwareAccelerated="true" />\n    </application>', 1)
manifest.write_text(m, encoding="utf-8")
print("AI GLOBAL Studio parking academy and skywatch assets copied and Android WebView activity installed.")
