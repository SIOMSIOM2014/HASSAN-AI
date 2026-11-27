from pathlib import Path
p = Path("app/src/main/java/com/hassanai/assistant/MainActivity.kt")
s = p.read_text(encoding="utf-8")
needle = 'replyOutput.text = if (source.isBlank()) "اكتب رسالة أولاً." else OfflineReplyEngine.suggest(source)'
if "hassan_ai_reply_history" not in s:
    if needle not in s:
        raise SystemExit("Expected reply-generation line was not found; refusing unsafe patch.")
    replacement = """replyOutput.text = if (source.isBlank()) "اكتب رسالة أولاً." else OfflineReplyEngine.suggest(source)
            if (source.isNotBlank()) {
                val history = prefs.getString("hassan_ai_reply_history", "[]") ?: "[]"
                val entries = org.json.JSONArray(history)
                entries.put(org.json.JSONObject().put("input", source.take(500)).put("reply", replyOutput.text.toString()).put("time", System.currentTimeMillis()))
                while (entries.length() > 20) entries.remove(0)
                prefs.edit().putString("hassan_ai_reply_history", entries.toString()).apply()
                Toast.makeText(this, "تم حفظ الاقتراح في السجل على هذا الهاتف", Toast.LENGTH_SHORT).show()
            }"""
    s = s.replace(needle, replacement, 1)
    marker = '        page.addView(sectionTitle("حالة الذكاء الاصطناعي والردود"))'
    if marker not in s:
        raise SystemExit("Expected AI status section was not found; refusing unsafe patch.")
    history_ui = '''
        page.addView(sectionTitle("سجل اقتراحات الردود – محفوظ على هذا الهاتف"))
        val historyView = TextView(this).apply {
            textSize = 13f
            setTextColor(0xFF334155.toInt())
            setPadding(12, 12, 12, 12)
            setBackgroundColor(0xFFFFFFFF.toInt())
        }
        fun refreshReplyHistory() {
            val entries = try { org.json.JSONArray(prefs.getString("hassan_ai_reply_history", "[]") ?: "[]") } catch (_: Exception) { org.json.JSONArray() }
            historyView.text = if (entries.length() == 0) "لا توجد اقتراحات محفوظة بعد." else (0 until entries.length()).reversed().joinToString("\\n\\n") { index ->
                val item = entries.optJSONObject(index)
                "الرسالة: " + item?.optString("input").orEmpty() + "\\nالاقتراح: " + item?.optString("reply").orEmpty()
            }
        }
        refreshReplyHistory()
        page.addView(historyView, LinearLayout.LayoutParams(-1, -2))
        page.addView(actionButton("مسح سجل الاقتراحات من هذا الهاتف") {
            prefs.edit().remove("hassan_ai_reply_history").apply()
            refreshReplyHistory()
            Toast.makeText(this, "تم مسح سجل الاقتراحات", Toast.LENGTH_SHORT).show()
        })
'''
    s = s.replace(marker, history_ui + marker, 1)
    p.write_text(s, encoding="utf-8")
print("Local reply history patch applied (or already present).")
