from pathlib import Path
import re

root = Path("app/src/main")
main = root / "java/com/hassanai/assistant/MainActivity.kt"
manifest = root / "AndroidManifest.xml"
if not main.exists() or not manifest.exists():
    raise SystemExit("Restored Android source files are missing; refusing to patch.")

s = main.read_text(encoding="utf-8")
old = '        ServiceInfo("رسائل الهاتف SMS", "com.google.android.apps.messaging", "sms")'
extra = '''        ServiceInfo("إنستغرام", "com.instagram.android", "instagram"),
        ServiceInfo("فيسبوك", "com.facebook.katana", "facebook"),
        ServiceInfo("Gmail", "com.google.android.gm", "gmail"),
        ServiceInfo("Outlook", "com.microsoft.office.outlook", "outlook"),
        ServiceInfo("Discord", "com.discord", "discord"),
        ServiceInfo("Snapchat", "com.snapchat.android", "snapchat"),
        ServiceInfo("Signal", "org.thoughtcrime.securesms", "signal"),
        ServiceInfo("Viber", "com.viber.voip", "viber"),
        ServiceInfo("Skype", "com.skype.raider", "skype"),
        ServiceInfo("Microsoft Teams", "com.microsoft.teams", "teams"),
'''
if '"instagram"' not in s:
    if old not in s:
        raise SystemExit("Service list anchor missing; refusing patch.")
    s = s.replace(old, extra + old, 1)

anchor = '        page.addView(sectionTitle("التحكم في الخدمات"))'
if 'AiChatActivity' not in s:
    if anchor not in s:
        raise SystemExit("Main screen insertion anchor missing.")
    s = s.replace(anchor, '''        page.addView(actionButton("فتح HASSAN AI – المحادثة الذكية وإنشاء الصور") {
            startActivity(Intent(this, AiChatActivity::class.java))
        })
''' + anchor, 1)
main.write_text(s, encoding="utf-8")

m = manifest.read_text(encoding="utf-8")
if 'android.permission.INTERNET' not in m:
    m = m.replace('<manifest xmlns:android="http://schemas.android.com/apk/res/android">', '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\\n    <uses-permission android:name="android.permission.INTERNET" />', 1)
query_packages = [
    "com.instagram.android", "com.facebook.katana", "com.google.android.gm",
    "com.microsoft.office.outlook", "com.discord", "com.snapchat.android",
    "org.thoughtcrime.securesms", "com.viber.voip", "com.skype.raider",
    "com.microsoft.teams"
]
q = m.find("<queries>")
if q < 0:
    m = m.replace("<application", "<queries>\\n" + "".join(f'        <package android:name="{p}" />\\n' for p in query_packages) + "    </queries>\\n    <application", 1)
else:
    close = m.find("</queries>", q)
    if close < 0:
        raise SystemExit("Malformed queries block.")
    block = m[q:close]
    for p in query_packages:
        if p not in block:
            m = m[:close] + f'        <package android:name="{p}" />\\n' + m[close:]
            close = m.find("</queries>", q)
if 'android:name=".AiChatActivity"' not in m:
    m = m.replace("</application>", '        <activity android:name=".AiChatActivity" android:exported="false" />\\n    </application>', 1)
manifest.write_text(m, encoding="utf-8")

chat = r'''package com.hassanai.assistant

import android.app.Activity
import android.graphics.BitmapFactory
import android.graphics.Color
import android.os.Bundle
import android.util.Base64
import android.view.Gravity
import android.widget.*
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

class AiChatActivity : Activity() {
    private val prefs by lazy { getSharedPreferences("hassan_ai", MODE_PRIVATE) }
    private lateinit var endpoint: EditText
    private lateinit var prompt: EditText
    private lateinit var transcript: TextView
    private lateinit var imageView: ImageView
    private lateinit var status: TextView
    private val history = JSONArray()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val scroll = ScrollView(this)
        val page = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(20, 22, 20, 28)
            setBackgroundColor(Color.rgb(243, 246, 252))
        }
        scroll.addView(page)
        setContentView(scroll)

        page.addView(TextView(this).apply {
            text = "HASSAN AI\nالمحادثة الذكية"
            textSize = 26f
            setTextColor(Color.rgb(21, 59, 112))
            setPadding(0, 0, 0, 10)
        })
        page.addView(TextView(this).apply {
            text = "اكتب سؤالك يدوياً، أو اطلب إنشاء صورة. يلزم ربط خادم ذكاء اصطناعي آمن لتفعيل الإجابات التوليدية."
            textSize = 14f
            setTextColor(Color.DKGRAY)
        })
        endpoint = EditText(this).apply {
            hint = "رابط خادمك الآمن HTTPS (مثال: https://your-ai-server.example)"
            setText(prefs.getString("ai_endpoint", "https://hidden-sound-7b9d.hassan-ai-backend.workers.dev") ?: "")
            textSize = 14f
        }
        page.addView(endpoint)
        page.addView(button("حفظ رابط الخادم") {
            val value = endpoint.text.toString().trim().trimEnd('/')
            if (!value.startsWith("https://")) {
                status.text = "أدخل رابط HTTPS صالحاً. لا تضع مفتاح API هنا."
            } else {
                prefs.edit().putString("ai_endpoint", value).apply()
                status.text = "تم حفظ عنوان الخادم على هذا الهاتف."
            }
        })
        status = TextView(this).apply {
            text = "عنوان خادم HASSAN AI جاهز. ستظهر حالة الاتصال عند إرسال أول طلب."
            textSize = 13f
            setTextColor(Color.rgb(180, 83, 9))
            setPadding(0, 8, 0, 8)
        }
        page.addView(status)

        transcript = TextView(this).apply {
            textSize = 15f
            setTextColor(Color.rgb(30, 41, 59))
            setPadding(14, 14, 14, 14)
            setBackgroundColor(Color.WHITE)
            minHeight = 180
            text = "ابدأ محادثة جديدة بكتابة رسالتك أدناه."
        }
        page.addView(transcript, LinearLayout.LayoutParams(-1, -2))
        prompt = EditText(this).apply {
            hint = "اكتب سؤالك أو رسالتك هنا…"
            minLines = 3
            gravity = Gravity.TOP or Gravity.START
            setPadding(12, 12, 12, 12)
        }
        page.addView(prompt)
        page.addView(button("إرسال السؤال إلى المساعد") { sendMessage() })
        page.addView(button("مسح سجل المحادثة") {
            while (history.length() > 0) history.remove(0)
            prefs.edit().remove("ai_chat_history").apply()
            transcript.text = "تم مسح سجل المحادثة من هذا الهاتف."
        })

        page.addView(TextView(this).apply {
            text = "إنشاء الصور"
            textSize = 21f
            setTextColor(Color.rgb(21, 59, 112))
            setPadding(0, 24, 0, 6)
        })
        val imagePrompt = EditText(this).apply {
            hint = "صف الصورة التي تريد إنشاءها…"
            minLines = 2
            gravity = Gravity.TOP or Gravity.START
        }
        page.addView(imagePrompt)
        imageView = ImageView(this).apply {
            adjustViewBounds = true
            setBackgroundColor(Color.WHITE)
        }
        page.addView(imageView, LinearLayout.LayoutParams(-1, 520))
        page.addView(button("إنشاء الصورة") { generateImage(imagePrompt.text.toString().trim()) })

        val saved = prefs.getString("ai_chat_history", "[]") ?: "[]"
        try {
            val old = JSONArray(saved)
            for (i in 0 until old.length()) history.put(old.getJSONObject(i))
            if (history.length() > 0) renderHistory()
        } catch (_: Exception) { }
    }

    private fun button(label: String, action: () -> Unit): Button =
        Button(this).apply { text = label; setOnClickListener { action() } }

    private fun baseUrl(): String = (prefs.getString("ai_endpoint", "https://hidden-sound-7b9d.hassan-ai-backend.workers.dev") ?: "").trim().trimEnd('/')

    private fun sendMessage() {
        val message = prompt.text.toString().trim()
        val base = baseUrl()
        if (message.isBlank()) { status.text = "اكتب سؤالك أولاً."; return }
        if (!base.startsWith("https://")) { status.text = "أضف رابط خادم HTTPS أولاً."; return }
        prompt.setText("")
        history.put(JSONObject().put("role", "user").put("content", message))
        renderHistory()
        status.text = "جارٍ إرسال السؤال إلى خادم الذكاء الاصطناعي…"
        Thread {
            try {
                val body = JSONObject().put("message", message).put("history", history)
                val response = request("$base/chat", body)
                val reply = response.optString("reply", "")
                if (reply.isBlank()) throw IllegalStateException("لم يُرجع الخادم الحقل reply.")
                runOnUiThread {
                    history.put(JSONObject().put("role", "assistant").put("content", reply))
                    saveHistory()
                    renderHistory()
                    status.text = "وصل الرد من الخادم."
                }
            } catch (e: Exception) {
                runOnUiThread { status.text = "تعذر الحصول على إجابة: " + (e.message ?: "خطأ اتصال") }
            }
        }.start()
    }

    private fun generateImage(description: String) {
        val base = baseUrl()
        if (description.isBlank()) { status.text = "اكتب وصف الصورة أولاً."; return }
        if (!base.startsWith("https://")) { status.text = "أضف رابط خادم HTTPS أولاً."; return }
        status.text = "جارٍ طلب إنشاء الصورة…"
        Thread {
            try {
                val response = request("$base/images", JSONObject().put("prompt", description))
                val imageBase64 = response.optString("image_base64", "")
                if (imageBase64.isBlank()) throw IllegalStateException("الخادم لم يُرجع بيانات الصورة.")
                val bytes = Base64.decode(imageBase64, Base64.DEFAULT)
                val bitmap = BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
                    ?: throw IllegalStateException("تعذر فك بيانات الصورة.")
                runOnUiThread {
                    imageView.setImageBitmap(bitmap)
                    status.text = "تم استلام الصورة من الخادم."
                }
            } catch (e: Exception) {
                runOnUiThread { status.text = "تعذر إنشاء الصورة: " + (e.message ?: "خطأ اتصال") }
            }
        }.start()
    }

    private fun request(url: String, payload: JSONObject): JSONObject {
        val connection = (URL(url).openConnection() as HttpURLConnection).apply {
            requestMethod = "POST"
            connectTimeout = 20000
            readTimeout = 60000
            doOutput = true
            setRequestProperty("Content-Type", "application/json; charset=utf-8")
            setRequestProperty("Accept", "application/json")
        }
        try {
            connection.outputStream.use { it.write(payload.toString().toByteArray(Charsets.UTF_8)) }
            val code = connection.responseCode
            val stream = if (code in 200..299) connection.inputStream else connection.errorStream
            val text = stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() } ?: ""
            if (code !in 200..299) throw IllegalStateException("HTTP $code: " + text.take(250))
            return JSONObject(text)
        } finally { connection.disconnect() }
    }

    private fun saveHistory() {
        while (history.length() > 40) history.remove(0)
        prefs.edit().putString("ai_chat_history", history.toString()).apply()
    }

    private fun renderHistory() {
        val lines = ArrayList<String>()
        for (i in 0 until history.length()) {
            val item = history.optJSONObject(i) ?: continue
            val who = if (item.optString("role") == "user") "أنت" else "HASSAN AI"
            lines.add("$who:\n" + item.optString("content"))
        }
        transcript.text = lines.joinToString("\n\n")
        saveHistory()
    }
}
'''
chat_path = root / "java/com/hassanai/assistant/AiChatActivity.kt"
chat_path.parent.mkdir(parents=True, exist_ok=True)
chat_path.write_text(chat, encoding="utf-8")
print("Added manual AI chat + image request screen, configurable HTTPS backend, and 10 notification service entries.")
