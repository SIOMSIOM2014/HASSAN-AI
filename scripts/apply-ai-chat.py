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
    "com.whatsapp", "com.whatsapp.w4b", "com.facebook.orca", "org.telegram.messenger",
    "com.instagram.android", "com.facebook.katana", "com.google.android.gm",
    "com.microsoft.office.outlook", "com.discord", "com.snapchat.android",
    "org.thoughtcrime.securesms", "com.viber.voip", "com.skype.raider",
    "com.microsoft.teams", "com.google.android.apps.messaging", "com.samsung.android.messaging", "com.android.mms"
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
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.os.Build
import android.view.WindowInsets
import android.speech.RecognizerIntent
import android.text.Editable
import android.text.TextWatcher
import android.view.Gravity
import android.view.View
import android.view.inputmethod.EditorInfo
import android.widget.*
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.util.Locale

class AiChatActivity : Activity() {
    private val prefs by lazy { getSharedPreferences("hassan_ai", MODE_PRIVATE) }
    private lateinit var transcript: LinearLayout
    private lateinit var scroll: ScrollView
    private lateinit var composer: EditText
    private lateinit var status: TextView
    private lateinit var welcome: LinearLayout
    private val history = JSONArray()
    private val ink = Color.rgb(25, 28, 35)
    private val grey = Color.rgb(105, 111, 121)
    private val blue = Color.rgb(55, 102, 230)
    private val speechRequest = 702
    private val attachRequest = 703

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.WHITE
        window.navigationBarColor = Color.WHITE
        window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR
        window.setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE or android.view.WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            window.setDecorFitsSystemWindows(false)
        }
        buildScreen()
        loadHistory()
        val prefill = intent.getStringExtra("prefill_message").orEmpty()
        if (prefill.isNotBlank()) { composer.setText(prefill); composer.setSelection(composer.text.length) }
        if (intent.getBooleanExtra("open_image", false)) showStatus("إنشاء الصور غير متاح حالياً على الخادم المجاني.")
    }

    private fun buildScreen() {
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(Color.WHITE) }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            root.setOnApplyWindowInsetsListener { view, insets ->
                val bars = insets.getInsets(WindowInsets.Type.systemBars())
                val ime = insets.getInsets(WindowInsets.Type.ime())
                val imeVisible = insets.isVisible(WindowInsets.Type.ime())
                val bottomInset = if (imeVisible) ime.bottom else bars.bottom
                view.setPadding(0, bars.top, 0, bottomInset)
                insets
            }
        } else {
            root.fitsSystemWindows = true
        }
        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL
            setPadding(12, 8, 12, 8); setBackgroundColor(Color.WHITE)
        }
        header.addView(roundIcon("☰", 42) { showMenu() })
        header.addView(TextView(this).apply {
            text = "HASSAN AI  ▾"; textSize = 17f; setTextColor(ink); typeface = Typeface.DEFAULT_BOLD
            gravity = Gravity.CENTER; background = rounded(Color.rgb(247,248,250), 28, Color.TRANSPARENT)
            setPadding(14, 11, 14, 11); setOnClickListener { chooseModel() }
        }, LinearLayout.LayoutParams(0,-2,1f).apply { leftMargin=8; rightMargin=8 })
        header.addView(roundIcon("✎", 42) { newChat() })
        root.addView(header)

        status = TextView(this).apply { textSize=12f; setTextColor(grey); setPadding(18,2,18,4); visibility=View.GONE }
        root.addView(status)
        scroll = ScrollView(this).apply { isFillViewport=true; clipToPadding=false; setBackgroundColor(Color.WHITE) }
        transcript = LinearLayout(this).apply { orientation=LinearLayout.VERTICAL; setPadding(16,12,16,12) }
        scroll.addView(transcript, LinearLayout.LayoutParams(-1,-2))
        root.addView(scroll, LinearLayout.LayoutParams(-1,0,1f))

        welcome = LinearLayout(this).apply { orientation=LinearLayout.VERTICAL; gravity=Gravity.CENTER; setPadding(18,18,18,22) }
        welcome.addView(TextView(this).apply {
            text="✦"; textSize=34f; gravity=Gravity.CENTER; setTextColor(blue)
            background=rounded(Color.rgb(239,245,255),52,Color.TRANSPARENT)
        },LinearLayout.LayoutParams(68,68).apply{bottomMargin=20})
        welcome.addView(TextView(this).apply {
            text="مرحباً، كيف يمكنني مساعدتك؟"; textSize=23f; setTextColor(ink)
            typeface=Typeface.DEFAULT; gravity=Gravity.CENTER
        })
        welcome.addView(TextView(this).apply {
            text="أنا HASSAN AI، مساعدك الذكي"; textSize=14f; setTextColor(grey)
            gravity=Gravity.CENTER; setPadding(0,10,0,22)
        })
        val suggestions=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;gravity=Gravity.CENTER}
        listOf("اشرح لي موضوعاً","ساعدني في كتابة نص","ترجم نصاً إلى لغة أخرى").forEach { value ->
            suggestions.addView(TextView(this).apply {
                text=value; textSize=14f; setTextColor(ink); gravity=Gravity.CENTER
                background=rounded(Color.WHITE,24,Color.rgb(230,232,236)); setPadding(17,11,17,11)
                setOnClickListener{composer.setText(value);composer.setSelection(composer.text.length)}
            },LinearLayout.LayoutParams(-2,-2).apply{bottomMargin=9})
        }
        welcome.addView(suggestions)
        transcript.addView(welcome)

        val footer=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;setPadding(12,6,12,8);setBackgroundColor(Color.WHITE)}
        val card=LinearLayout(this).apply{
            orientation=LinearLayout.HORIZONTAL;gravity=Gravity.BOTTOM;setPadding(12,12,12,12);minimumHeight=(112*resources.displayMetrics.density).toInt()
            background=rounded(Color.WHITE,30,Color.rgb(225,228,233));elevation=3f
        }
        val attachButton=roundIcon("+",42){chooseAttachment()}
        card.addView(attachButton,LinearLayout.LayoutParams(42,42).apply{rightMargin=6})
        composer=EditText(this).apply{
            hint="اكتب رسالتك إلى HASSAN AI";textSize=16f;setTextColor(ink);setHintTextColor(Color.rgb(135,139,147))
            background=null;minLines=2;maxLines=5;gravity=Gravity.TOP or Gravity.START
            showSoftInputOnFocus=true
            setPadding(5,8,5,8);imeOptions=EditorInfo.IME_ACTION_SEND
            inputType=android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_FLAG_CAP_SENTENCES or android.text.InputType.TYPE_TEXT_FLAG_MULTI_LINE
            setOnEditorActionListener{_,action,_ -> if(action==EditorInfo.IME_ACTION_SEND){sendMessage();true}else false}
        }
        card.addView(composer,LinearLayout.LayoutParams(0,-2,1f))
        val micButton=roundIcon("♩",42){startSpeechInput()}
        val sendButton=TextView(this).apply{
            text="≋";textSize=25f;gravity=Gravity.CENTER;setTextColor(Color.WHITE)
            background=rounded(Color.rgb(112,151,213),48,Color.TRANSPARENT)
            setOnClickListener{if(composer.text.isNullOrBlank()) startSpeechInput() else sendMessage()}
            layoutParams=LinearLayout.LayoutParams(48,48).apply{leftMargin=6}
            visibility=View.VISIBLE
        }
        card.addView(micButton,LinearLayout.LayoutParams(42,42).apply{leftMargin=5})
        card.addView(sendButton,LinearLayout.LayoutParams(48,48).apply{leftMargin=6})
        composer.addTextChangedListener(object:TextWatcher{
            override fun beforeTextChanged(s:CharSequence?,start:Int,count:Int,after:Int){}
            override fun onTextChanged(s:CharSequence?,start:Int,before:Int,count:Int){
                val hasText=!s.isNullOrBlank()
                sendButton.text=if(hasText) "➤" else "≋"
                sendButton.background=rounded(if(hasText) Color.rgb(16,132,119) else Color.rgb(112,151,213),48,Color.TRANSPARENT)
                sendButton.contentDescription=if(hasText) "إرسال الرسالة" else "بدء المحادثة الصوتية"
                micButton.visibility=View.VISIBLE
            }
            override fun afterTextChanged(s:Editable?){}
        })
        footer.addView(card)
        footer.addView(TextView(this).apply{
            text="قد يخطئ HASSAN AI؛ تحقّق من المعلومات المهمة.";textSize=10f
            setTextColor(Color.rgb(145,149,157));gravity=Gravity.CENTER;setPadding(0,6,0,0)
        })
        root.addView(footer, LinearLayout.LayoutParams(-1, -2))
        setContentView(root)
    }
    private fun roundIcon(value:String, size:Int, action:()->Unit) = TextView(this).apply {
        text=value; textSize=if(value=="🎙")18f else 25f; gravity=Gravity.CENTER; setTextColor(ink)
        background=rounded(Color.rgb(247,248,250),size,Color.TRANSPARENT)
        setOnClickListener { action() }
        layoutParams=LinearLayout.LayoutParams(size,size).apply { leftMargin=2; rightMargin=2 }
    }
    private fun rounded(fill:Int,radius:Int,stroke:Int)=GradientDrawable().apply {
        setColor(fill); cornerRadius=radius.toFloat(); if(stroke!=Color.TRANSPARENT)setStroke(1,stroke)
    }
    private fun showMenu() {
        val options=arrayOf("محادثة جديدة","البحث في هذه المحادثة","إنشاء صورة","المساعدة في الكتابة","الترجمة","المحادثة الصوتية","اختيار نموذج الذكاء الاصطناعي","الإعدادات والخدمات")
        android.app.AlertDialog.Builder(this).setTitle("HASSAN AI").setItems(options){_,which->
            when(which){
                0->newChat()
                1->{
                    val field=EditText(this).apply{hint="ابحث في الرسائل"}
                    android.app.AlertDialog.Builder(this).setTitle("البحث في المحادثة").setView(field)
                        .setPositiveButton("بحث"){_,_->val q=field.text.toString().trim();val count=(0 until history.length()).count{history.optJSONObject(it)?.optString("content","")?.contains(q,true)==true};showStatus("تم العثور على $count نتيجة في سجل هذه المحادثة.")}
                        .setNegativeButton("إلغاء",null).show()
                }
                2->showStatus("إنشاء الصور غير مفعّل على الخادم حالياً. لن نستخدم خدمة مدفوعة دون إذنك.")
                3->{composer.setText("ساعدني في كتابة نص عن: ");composer.setSelection(composer.text.length)}
                4->{composer.setText("ترجم النص التالي، وحدد اللغة المطلوبة: ");composer.setSelection(composer.text.length)}
                5->startSpeechInput()
                6->chooseModel()
                7->startActivity(Intent(this,MainActivity::class.java).putExtra("show_settings",true))
            }
        }.show()
    }
    private fun chooseModel(){
        val labels=arrayOf("GLM 4.7 Flash — مجاني","Gemma 4 26B — مجاني","Nemotron 3 120B — مجاني")
        val ids=arrayOf("@cf/zai-org/glm-4.7-flash","@cf/google/gemma-4-26b-a4b-it","@cf/nvidia/nemotron-3-120b-a12b")
        val current=prefs.getString("chat_model",ids[0])?:ids[0]
        val selected=ids.indexOf(current).coerceAtLeast(0)
        android.app.AlertDialog.Builder(this).setTitle("اختر النموذج المجاني")
            .setSingleChoiceItems(labels,selected){dialog,which->
                prefs.edit().putString("chat_model",ids[which]).apply()
                showStatus("النموذج المحدد: "+labels[which]);dialog.dismiss()
            }.setNegativeButton("إغلاق",null).show()
    }
    private fun newChat() {
        while(history.length()>0)history.remove(0)
        prefs.edit().remove("ai_chat_history").apply()
        transcript.removeAllViews(); transcript.addView(welcome)
        showStatus("بدأت محادثة جديدة.")
    }
    private fun showStatus(value:String) { status.text=value; status.visibility=View.VISIBLE }

    private fun addBubble(message:String,user:Boolean) {
        val row=LinearLayout(this).apply { orientation=LinearLayout.HORIZONTAL; gravity=if(user)Gravity.END else Gravity.START; setPadding(0,5,0,5) }
        val bubble=TextView(this).apply {
            text=message; textSize=16f; setTextColor(if(user)Color.WHITE else ink); setPadding(15,12,15,12)
            background=rounded(if(user)Color.rgb(49,91,190) else Color.rgb(245,246,248),20,Color.TRANSPARENT)
        }
        row.addView(bubble,LinearLayout.LayoutParams((resources.displayMetrics.widthPixels*0.82f).toInt(),-2))
        transcript.addView(row)
    }
    private fun renderHistory() {
        transcript.removeAllViews()
        if(history.length()==0){transcript.addView(welcome);return}
        for(i in 0 until history.length()){
            val item=history.optJSONObject(i)?:continue
            addBubble(item.optString("content"),item.optString("role")=="user")
        }
        scroll.post { scroll.fullScroll(View.FOCUS_DOWN) }
    }
    private fun loadHistory() {
        try { val old=JSONArray(prefs.getString("ai_chat_history","[]")?:"[]"); for(i in 0 until old.length())history.put(old.getJSONObject(i)); renderHistory() } catch(_:Exception){}
    }
    private fun saveHistory() { while(history.length()>40)history.remove(0); prefs.edit().putString("ai_chat_history",history.toString()).apply() }

    private fun sendMessage() {
        val message=composer.text.toString().trim(); if(message.isBlank())return
        composer.setText("")
        if(history.length()==0)transcript.removeAllViews()
        history.put(JSONObject().put("role","user").put("content",message)); addBubble(message,true); saveHistory()
        val loading=TextView(this).apply { text="HASSAN AI يكتب الآن…"; textSize=14f; setTextColor(grey); setPadding(8,12,8,12) }
        transcript.addView(loading); scroll.post { scroll.fullScroll(View.FOCUS_DOWN) }; showStatus("جارٍ الاتصال بالمساعد الذكي…")
        Thread {
            try {
                val response=request(baseUrl()+"/api/chat",JSONObject().put("message",message).put("history",history).put("model",prefs.getString("chat_model","@cf/zai-org/glm-4.7-flash")))
                val reply=response.optString("reply","")
                if(reply.isBlank())throw IllegalStateException(response.optString("error","لم يصل رد من الخادم."))
                runOnUiThread {
                    transcript.removeView(loading); history.put(JSONObject().put("role","assistant").put("content",reply))
                    saveHistory(); addBubble(reply,false); scroll.post { scroll.fullScroll(View.FOCUS_DOWN) }; showStatus("متصل")
                }
            } catch(e:Exception) {
                runOnUiThread {
                    transcript.removeView(loading)
                    addBubble("تعذر الحصول على الرد: "+(e.message?:"خطأ اتصال")+". حاول مرة أخرى.",false)
                    scroll.post { scroll.fullScroll(View.FOCUS_DOWN) }; showStatus("تعذر الاتصال بالخادم.")
                }
            }
        }.start()
    }
    private fun baseUrl()="https://hidden-sound-7b9d.hassan-ai-backend.workers.dev"
    private fun request(url:String,payload:JSONObject):JSONObject {
        val c=(URL(url).openConnection() as HttpURLConnection).apply {
            requestMethod="POST"; connectTimeout=20000; readTimeout=60000; doOutput=true
            setRequestProperty("Content-Type","application/json; charset=utf-8"); setRequestProperty("Accept","application/json")
        }
        try {
            c.outputStream.use { it.write(payload.toString().toByteArray(Charsets.UTF_8)) }
            val code=c.responseCode; val stream=if(code in 200..299)c.inputStream else c.errorStream
            val body=stream?.bufferedReader(Charsets.UTF_8)?.use{it.readText()}?:""
            val result=try{JSONObject(body)}catch(_:Exception){JSONObject().put("error",body)}
            if(code !in 200..299)throw IllegalStateException(result.optString("error","HTTP "+code))
            return result
        } finally { c.disconnect() }
    }
    private fun startSpeechInput() {
        try {
            startActivityForResult(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                putExtra(RecognizerIntent.EXTRA_LANGUAGE,Locale.getDefault().toLanguageTag())
                putExtra(RecognizerIntent.EXTRA_PROMPT,"تحدث إلى HASSAN AI")
            },speechRequest)
        } catch(_:Exception){showStatus("التعرف الصوتي غير متاح على هذا الجهاز.")}
    }
    private fun chooseAttachment() {
        android.app.AlertDialog.Builder(this).setItems(arrayOf("اختيار صورة أو ملف","إنشاء صورة")){_,which->
            if(which==0){
                try{startActivityForResult(Intent(Intent.ACTION_GET_CONTENT).apply{type="*/*";addCategory(Intent.CATEGORY_OPENABLE)},attachRequest)}
                catch(_:Exception){showStatus("تعذر فتح مدير الملفات.")}
            }else showStatus("إنشاء الصور متوقف حالياً على الخادم المجاني، ولن يتم استخدام خدمة مدفوعة.")
        }.show()
    }
    override fun onActivityResult(requestCode:Int,resultCode:Int,data:Intent?){
        super.onActivityResult(requestCode,resultCode,data); if(resultCode!=RESULT_OK)return
        if(requestCode==speechRequest){
            val spoken=data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull().orEmpty()
            if(spoken.isNotBlank()){composer.setText(spoken);composer.setSelection(composer.text.length);sendMessage()}
        }else if(requestCode==attachRequest)showStatus("تم اختيار ملف. إرسال المرفقات إلى الخادم غير مدعوم بعد.")
    }
}
'''
chat_path = root / "java/com/hassanai/assistant/AiChatActivity.kt"
chat_path.parent.mkdir(parents=True, exist_ok=True)
chat_path.write_text(chat, encoding="utf-8")
print("Installed ChatGPT-like white chat UI with message bubbles, fixed composer, voice input, and live free backend.")
