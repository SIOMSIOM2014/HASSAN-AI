from pathlib import Path
root=Path("app/src/main")
java=root/"java/com/hassanai/assistant"
main=java/"MainActivity.kt"
manifest=root/"AndroidManifest.xml"
listener=java/"MessageListenerService.kt"
for p in (main,manifest,listener):
    if not p.exists(): raise SystemExit(f"Missing source: {p}")

main.write_text(r'''package com.hassanai.assistant

import android.app.Activity
import android.content.ComponentName
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.provider.Settings
import android.speech.RecognizerIntent
import android.view.Gravity
import android.view.View
import android.widget.*
import java.util.Locale

class MainActivity : Activity() {
    private val prefs by lazy { getSharedPreferences("hassan_ai", MODE_PRIVATE) }
    private lateinit var root: LinearLayout
    private var page = "home"
    private val bg = Color.rgb(5,9,24)
    private val card = Color.rgb(19,27,48)
    private val cyan = Color.rgb(0,205,255)
    private val muted = Color.rgb(168,181,205)
    private data class Service(val title:String,val pkg:String,val key:String)
    private val services = listOf(
        Service("واتساب","com.whatsapp","whatsapp"),
        Service("واتساب Business","com.whatsapp.w4b","whatsapp_business"),
        Service("ماسنجر","com.facebook.orca","messenger"),
        Service("تيليجرام","org.telegram.messenger","telegram"),
        Service("إنستغرام","com.instagram.android","instagram"),
        Service("فيسبوك","com.facebook.katana","facebook"),
        Service("Gmail","com.google.android.gm","gmail"),
        Service("Outlook","com.microsoft.office.outlook","outlook"),
        Service("Discord","com.discord","discord"),
        Service("Snapchat","com.snapchat.android","snapchat"),
        Service("Signal","org.thoughtcrime.securesms","signal"),
        Service("Viber","com.viber.voip","viber"),
        Service("Skype","com.skype.raider","skype"),
        Service("Microsoft Teams","com.microsoft.teams","teams"),
        Service("رسائل الهاتف SMS","com.google.android.apps.messaging","sms")
    )
    override fun onCreate(savedInstanceState:Bundle?){
        super.onCreate(savedInstanceState)
        if(intent.getBooleanExtra("show_settings",false)){page="settings";render()}
        else {startActivity(Intent(this,AiChatActivity::class.java));finish()}
    }
    override fun onResume(){super.onResume();if(::root.isInitialized && page=="settings")render()}

    private fun render(){
        root=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;setBackgroundColor(bg)}
        val header=LinearLayout(this).apply{gravity=Gravity.CENTER_VERTICAL;setPadding(20,18,18,12)}
        header.addView(txt("HASSAN AI",22f,Color.WHITE,true),LinearLayout.LayoutParams(0,-2,1f))
        header.addView(txt("⚙",26f,Color.WHITE,true).apply{
            setPadding(12,5,12,5);background=rounded(card,18);setOnClickListener{page="settings";render()}
        })
        root.addView(header)
        val scroll=ScrollView(this)
        val body=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;setPadding(18,10,18,20)}
        scroll.addView(body);root.addView(scroll,LinearLayout.LayoutParams(-1,0,1f))
        when(page){"home"->home(body);"voice"->voice(body);"chat"->chat(body);else->settings(body)}
        if(page!="settings")root.addView(nav())
        setContentView(root)
    }
    private fun home(b:LinearLayout){
        b.addView(txt("مرحباً بك",25f,Color.WHITE,true))
        b.addView(txt("كيف يمكنني مساعدتك اليوم؟",14f,muted))
        b.addView(space(20))
        val orb=TextView(this).apply{
            text="✦";textSize=58f;gravity=Gravity.CENTER;setTextColor(Color.WHITE)
            background=GradientDrawable(GradientDrawable.Orientation.TL_BR,intArrayOf(0xff00d9ff.toInt(),0xff6945df.toInt(),0xffed399b.toInt())).apply{shape=GradientDrawable.OVAL;setStroke(3,0x88ffffff.toInt())}
            elevation=18f
        }
        b.addView(LinearLayout(this).apply{gravity=Gravity.CENTER;addView(orb,LinearLayout.LayoutParams(178,178))})
        b.addView(txt("مساعدك الذكي جاهز",19f,Color.WHITE,true).apply{gravity=Gravity.CENTER})
        b.addView(txt("اسأل، تحدث، أو أنشئ صورة",13f,muted).apply{gravity=Gravity.CENTER})
        b.addView(space(20))
        b.addView(tile("✎  ابدأ محادثة جديدة","اكتب سؤالك واحصل على المساعدة"){openChat()})
        b.addView(tile("🎙  تحدث مع HASSAN AI","استخدم الميكروفون للتحدث"){page="voice";render()})
        b.addView(tile("✧  إنشاء صورة","اكتب وصف الصورة المطلوبة"){openChat(true)})
        b.addView(space(10))
        b.addView(txt("مواضيع شائعة",16f,Color.WHITE,true))
        b.addView(txt("الإنتاجية  •  الكتابة  •  الترجمة  •  التلخيص",13f,muted))
    }
    private fun voice(b:LinearLayout){
        b.addView(txt("المساعد الصوتي",24f,Color.WHITE,true))
        b.addView(txt("اضغط لبدء الاستماع إلى صوتك",14f,muted))
        b.addView(space(35))
        val orb=TextView(this).apply{text="🎙";textSize=58f;gravity=Gravity.CENTER;background=GradientDrawable(GradientDrawable.Orientation.TL_BR,intArrayOf(0xff00cfff.toInt(),0xff513bc9.toInt(),0xffbc2f9b.toInt())).apply{shape=GradientDrawable.OVAL}}
        b.addView(LinearLayout(this).apply{gravity=Gravity.CENTER;addView(orb,LinearLayout.LayoutParams(185,185))})
        b.addView(space(24))
        b.addView(tile("بدء الاستماع","يفتح التعرف الصوتي المتاح على الهاتف"){
            try{startActivityForResult(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply{
                putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                putExtra(RecognizerIntent.EXTRA_LANGUAGE,Locale.getDefault().toLanguageTag())
                putExtra(RecognizerIntent.EXTRA_PROMPT,"تحدث الآن إلى HASSAN AI")
            },701)}catch(_:Exception){Toast.makeText(this,"التعرف الصوتي غير متاح",Toast.LENGTH_SHORT).show()}
        })
        b.addView(tile("فتح المحادثة النصية","تابع كتابة سؤالك"){openChat()})
    }
    override fun onActivityResult(req:Int,res:Int,data:Intent?){super.onActivityResult(req,res,data);if(req==701&&res==RESULT_OK){
        val spoken=data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull().orEmpty()
        if(spoken.isNotBlank())openChat(false,spoken)
    }}
    private fun chat(b:LinearLayout){
        b.addView(txt("المحادثات",24f,Color.WHITE,true))
        b.addView(txt("ابدأ محادثة أو أنشئ صورة",14f,muted))
        b.addView(space(18))
        b.addView(tile("＋  محادثة جديدة","تحدث مع المساعد الذكي"){openChat()})
        b.addView(tile("✧  إنشاء صورة","أدخل وصف الصورة"){openChat(true)})
    }
    private fun settings(b:LinearLayout){
        b.addView(txt("الإعدادات والتحكم",24f,Color.WHITE,true))
        b.addView(txt("هذه الصفحة مخفية داخل زر ⚙. شغّل أو أوقف كل خيار كما تريد.",13f,muted))
        b.addView(space(10))
        b.addView(tile("إذن الوصول إلى الإشعارات",if(hasAccess())"مفعّل" else "غير مفعّل — يتطلب موافقتك"){
            startActivity(Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS))
        })
        b.addView(txt("التطبيقات",18f,Color.WHITE,true))
        b.addView(txt("حالة التثبيت للعرض. الإيقاف يمنع قراءة إشعارات التطبيق.",12f,muted))
        services.forEach{s->
            val row=LinearLayout(this).apply{gravity=Gravity.CENTER_VERTICAL;setPadding(13,9,10,9);background=rounded(card,14)}
            val labels=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL}
            labels.addView(txt(s.title,15f,Color.WHITE,true))
            labels.addView(txt(if(installed(s.pkg))"التطبيق موجود على الهاتف" else "غير مثبت على الهاتف",11f,muted))
            row.addView(labels,LinearLayout.LayoutParams(0,-2,1f))
            row.addView(Switch(this).apply{
                isChecked=prefs.getBoolean("enabled_"+s.key,installed(s.pkg))
                isEnabled=installed(s.pkg)
                setOnCheckedChangeListener{_,v->prefs.edit().putBoolean("enabled_"+s.key,v).apply()}
            })
            b.addView(row,LinearLayout.LayoutParams(-1,-2).apply{bottomMargin=7})
        }
        b.addView(txt("خيارات القراءة",18f,Color.WHITE,true))
        settingSwitch(b,"قراءة محتوى الإشعارات بالصوت","speak",true)
        settingSwitch(b,"قراءة اسم المرسل قبل الرسالة","read_sender",true)
        b.addView(tile("العودة إلى المحادثة","إغلاق الإعدادات"){finish()})
        b.addView(txt("ملاحظة: هذه الإعدادات تخص معاينات الإشعارات المتاحة فقط. لا تفتح الرسائل الخاصة داخل الحسابات ولا ترسل ردوداً تلقائية.",12f,muted))
    }
    private fun settingSwitch(b:LinearLayout,title:String,key:String,default:Boolean){
        val row=LinearLayout(this).apply{gravity=Gravity.CENTER_VERTICAL;setPadding(12,7,10,7);background=rounded(card,13)}
        row.addView(txt(title,14f,Color.WHITE),LinearLayout.LayoutParams(0,-2,1f))
        row.addView(Switch(this).apply{isChecked=prefs.getBoolean(key,default);setOnCheckedChangeListener{_,v->prefs.edit().putBoolean(key,v).apply()}})
        b.addView(row,LinearLayout.LayoutParams(-1,-2).apply{bottomMargin=7})
    }
    private fun nav():View{
        val bar=LinearLayout(this).apply{gravity=Gravity.CENTER;setPadding(5,8,5,10);setBackgroundColor(0xff0b1124.toInt())}
        listOf(Triple("⌂","الرئيسية","home"),Triple("🎙","الصوت","voice"),Triple("▤","المحادثة","chat")).forEach{(ico,name,key)->
            val item=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;gravity=Gravity.CENTER;setPadding(10,4,10,4);setOnClickListener{page=key;render()}}
            item.addView(txt(ico,22f,if(page==key)cyan else muted,true).apply{gravity=Gravity.CENTER})
            item.addView(txt(name,11f,if(page==key)cyan else muted).apply{gravity=Gravity.CENTER})
            bar.addView(item,LinearLayout.LayoutParams(0,-2,1f))
        }
        return bar
    }
    private fun tile(title:String,sub:String,action:()->Unit):View{
        val box=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;setPadding(15,13,15,13);background=rounded(card,16);setOnClickListener{action()}}
        box.addView(txt(title,16f,Color.WHITE,true));box.addView(txt(sub,12f,muted))
        return box.apply{layoutParams=LinearLayout.LayoutParams(-1,-2).apply{bottomMargin=9}}
    }
    private fun txt(v:String,size:Float,color:Int,bold:Boolean=false)=TextView(this).apply{text=v;textSize=size;setTextColor(color);if(bold)typeface=Typeface.DEFAULT_BOLD;setPadding(0,3,0,3)}
    private fun space(h:Int)=View(this).apply{layoutParams=LinearLayout.LayoutParams(1,h)}
    private fun rounded(color:Int,r:Int)=GradientDrawable().apply{setColor(color);cornerRadius=r.toFloat()}
    private fun openChat(image:Boolean=false,prefill:String=""){startActivity(Intent(this,AiChatActivity::class.java).putExtra("open_image",image).putExtra("prefill_message",prefill))}
    private fun hasAccess():Boolean{val e=Settings.Secure.getString(contentResolver,"enabled_notification_listeners")?:return false;val mine=ComponentName(this,MessageListenerService::class.java).flattenToString();return e.split(":").any{it.equals(mine,true)}}
    private fun installed(pkg:String)=try{@Suppress("DEPRECATION") packageManager.getPackageInfo(pkg,0);true}catch(_:Exception){false}
}
''',encoding="utf-8")

s=listener.read_text(encoding="utf-8")
needle='''            "org.telegram.messenger" -> "telegram"
            "com.google.android.apps.messaging", "com.samsung.android.messaging", "com.android.mms" -> "sms"'''
replacement='''            "org.telegram.messenger" -> "telegram"
            "com.instagram.android" -> "instagram"
            "com.facebook.katana" -> "facebook"
            "com.google.android.gm" -> "gmail"
            "com.microsoft.office.outlook" -> "outlook"
            "com.discord" -> "discord"
            "com.snapchat.android" -> "snapchat"
            "org.thoughtcrime.securesms" -> "signal"
            "com.viber.voip" -> "viber"
            "com.skype.raider" -> "skype"
            "com.microsoft.teams" -> "teams"
            "com.google.android.apps.messaging", "com.samsung.android.messaging", "com.android.mms" -> "sms"'''
if '"com.instagram.android" -> "instagram"' not in s:
    if needle not in s: raise SystemExit("Notification listener mapping anchor missing.")
    s=s.replace(needle,replacement,1)
listener.write_text(s,encoding="utf-8")

m=manifest.read_text(encoding="utf-8").replace("\\n","\n")
for perm in ("INTERNET","RECORD_AUDIO"):
    if f'android.permission.{perm}' not in m:
        m=m.replace('<manifest xmlns:android="http://schemas.android.com/apk/res/android">',f'<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n    <uses-permission android:name="android.permission.{perm}" />',1)
if 'android:name=".AiChatActivity"' not in m:
    m=m.replace("</application>",'    <activity android:name=".AiChatActivity" android:exported="false" />\n</application>',1)
manifest.write_text(m,encoding="utf-8")
print("Installed three-tab dark UI and moved service toggles behind the settings gear.")
