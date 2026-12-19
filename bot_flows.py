from config import OWNER_NUMBER
from sheets_service import get_config, upsert_lead
from whatsapp_api import (
    send_text,
    send_buttons,
    send_list_menu,
    send_document,
    send_image,
)

# Per-user temporary session state
user_sessions = {}


def send_language_picker(to, cfg):
    body = (
        f"Namaste! *{cfg['COACHING_NAME']}* mein aapka swagat hai.\n"
        f"_{cfg.get('TAGLINE', 'Jahan Sapne Bante Hain Selection — JEE, NEET & NDA ka Bharosa, Gurukripa!')}_\n\n"
        "Kripya apni bhasha chunein / Please select your language:"
    )
    send_buttons(to, body, [
        ("lang_en", "English"),
        ("lang_hi", "हिन्दी (Hindi)"),
    ])


def send_main_menu(to, lang, cfg):
    name = cfg["COACHING_NAME"]
    if lang == "hi":
        body = f"नमस्ते! *{name}* में आपका स्वागत है।\nआपको किस चीज़ की जानकारी चाहिए?"
        btn_text = "मेनू खोलें"
        rows = [
            ("menu_fees", "फीस की जानकारी", "JEE, NEET, NDA बैच की फीस"),
            ("menu_batch", "बैच और समय", "नए बैच की तारीख और टाइमिंग"),
            ("menu_brochure", "ब्रोशर और टॉपर्स", "कोर्स PDF और हमारे टॉपर्स देखें"),
            ("menu_demo", "फ्री डेमो बुक करें", "फ्री डेमो क्लास के लिए रजिस्टर करें"),
            ("menu_notice", "टेस्ट और छुट्टी", "मॉक टेस्ट, रिजल्ट और छुट्टी अपडेट"),
            ("menu_human", "सर/मैम से बात करें", "काउंसलर से सीधे बात करने के लिए"),
        ]
    else:
        body = f"Namaste! Welcome to *{name}*.\nHow can we help you today?"
        btn_text = "Open Menu"
        rows = [
            ("menu_fees", "Fees Structure", "Check JEE, NEET, NDA"),
            ("menu_batch", "Batch & Timings", "New batch dates & class timings"),
            ("menu_brochure", "Brochure & Toppers", "Get PDF brochure & topper results"),
            ("menu_demo", "Book Free Demo", "Register for a free demo class"),
            ("menu_notice", "Test & Holiday Info", "Weekly tests, results & holidays"),
            ("menu_human", "Talk to Counsellor", "Connect directly with our staff"),
        ]
    send_list_menu(to, body, btn_text, rows)


def send_followup_buttons(to, lang):
    if lang == "hi":
        send_buttons(to, "और कुछ मदद चाहिए?", [
            ("menu_demo", "फ्री डेमो बुक करें"),
            ("menu_main", "मुख्य मेनू"),
            ("menu_human", "सर/मैम से बात करें"),
        ])
    else:
        send_buttons(to, "Need any more help?", [
            ("menu_demo", "Book Free Demo"),
            ("menu_main", "Main Menu"),
            ("menu_human", "Talk to Counsellor"),
        ])


def handle_brochure_and_toppers(to, lang, cfg):
    pdf_url = cfg.get("BROCHURE_PDF_URL", "").strip()
    img_url = cfg.get("TOPPERS_IMAGE_URL", "").strip()
    sent_any = False

    if pdf_url:
        caption = "हमारा कोर्स ब्रोशर (PDF)" if lang == "hi" else f"{cfg['COACHING_NAME']} - Official Brochure"
        send_document(to, pdf_url, "Coaching_Brochure.pdf", caption)
        sent_any = True

    if img_url:
        caption = "हमारे टॉपर्स और सिलेक्शन रिजल्ट 🏆" if lang == "hi" else "Our Toppers & Selection Results 🏆"
        send_image(to, img_url, caption)
        sent_any = True

    if not sent_any:
        msg = (
            "ब्रोशर अभी अपडेट हो रहा है। कृपया फ्री डेमो बुक करें या काउंसलर से बात करें।"
            if lang == "hi"
            else "Our brochure is being updated. Please book a free demo or talk to our counsellor."
        )
        send_text(to, msg)

    send_followup_buttons(to, lang)


def handle_human_handoff(to, sender_name, lang):
    session = user_sessions.setdefault(to, {"lang": lang, "step": None, "human_mode": False})
    session["human_mode"] = True
    session["step"] = None

    upsert_lead(phone=to, name=sender_name, lang=lang, status="Human_Requested", note="Requested staff callback")

    if lang == "hi":
        send_text(
            to,
            "ठीक है! मैंने आपका मैसेज हमारे काउंसलर को भेज दिया है। वे जल्द ही आपसे संपर्क करेंगे।\n\n"
            "*(बॉट को दोबारा शुरू करने के लिए कभी भी 'menu' लिखकर भेजें)*",
        )
    else:
        send_text(
            to,
            "Sure! I have notified our counsellor. They will get in touch with you shortly.\n\n"
            "*(Type 'menu' anytime to restart the automated menu)*",
        )

    if OWNER_NUMBER:
        send_text(
            OWNER_NUMBER,
            f"🔔 *Counsellor Callback Requested*\n\n"
            f"• Name: {sender_name or 'Unknown'}\n"
            f"• Phone: +{to}\n"
            f"• Action: Please reply or call this student.",
        )


def process_incoming_message(from_number, sender_name, text_body, interactive_id):
    cfg = get_config()
    session = user_sessions.setdefault(
        from_number, {"lang": None, "step": None, "human_mode": False, "temp_name": ""}
    )
    clean_text = (text_body or "").strip().lower()

    # Exit human handoff mode on greeting/menu keyword
    if clean_text in ("hi", "hello", "hey", "namaste", "menu", "start", "मेनू"):
        session["human_mode"] = False
        session["step"] = None

    # Stay silent if human receptionist is chatting
    if session.get("human_mode") and not interactive_id:
        return

    # 1. Language Selection
    if interactive_id == "lang_en":
        session["lang"] = "en"
        upsert_lead(phone=from_number, name=sender_name, lang="en", status="New")
        send_main_menu(from_number, "en", cfg)
        return
    if interactive_id == "lang_hi":
        session["lang"] = "hi"
        upsert_lead(phone=from_number, name=sender_name, lang="hi", status="New")
        send_main_menu(from_number, "hi", cfg)
        return

    # First-time user -> auto-detect Hindi or show picker
    if not session["lang"]:
        if any("\u0900" <= ch <= "\u097f" for ch in (text_body or "")):
            session["lang"] = "hi"
            upsert_lead(phone=from_number, name=sender_name, lang="hi", status="New")
            send_main_menu(from_number, "hi", cfg)
        else:
            upsert_lead(phone=from_number, name=sender_name, lang="en", status="New")
            send_language_picker(from_number, cfg)
        return

    lang = session["lang"]

    # 2. Interactive Menu & Button Handlers
    if interactive_id == "menu_main":
        session["step"] = None
        send_main_menu(from_number, lang, cfg)
        return

    if interactive_id == "menu_fees":
        send_text(from_number, cfg["FEES_HI"] if lang == "hi" else cfg["FEES_EN"])
        send_followup_buttons(from_number, lang)
        upsert_lead(phone=from_number, name=sender_name, lang=lang, note="Checked Fees")
        return

    if interactive_id == "menu_batch":
        send_text(from_number, cfg["BATCH_HI"] if lang == "hi" else cfg["BATCH_EN"])
        send_followup_buttons(from_number, lang)
        upsert_lead(phone=from_number, name=sender_name, lang=lang, note="Checked Batches")
        return

    if interactive_id == "menu_notice":
        send_text(from_number, cfg["NOTICE_HI"] if lang == "hi" else cfg["NOTICE_EN"])
        send_followup_buttons(from_number, lang)
        return

    if interactive_id == "menu_brochure":
        handle_brochure_and_toppers(from_number, lang, cfg)
        upsert_lead(phone=from_number, name=sender_name, lang=lang, note="Requested Brochure")
        return

    if interactive_id == "menu_human":
        handle_human_handoff(from_number, sender_name, lang)
        return

    # 3. Demo Booking Flow
    if interactive_id == "menu_demo":
        session["step"] = "awaiting_demo_name"
        msg = (
            "फ्री डेमो क्लास बुक करने के लिए कृपया अपना *पूरा नाम* लिखकर भेजें:"
            if lang == "hi"
            else "To book your Free Demo Class, please type your *Full Name*:"
        )
        send_text(from_number, msg)
        return

    if session.get("step") == "awaiting_demo_name" and text_body:
        session["temp_name"] = text_body.strip()
        session["step"] = "awaiting_demo_course"
        msg = (
            f"धन्यवाद *{session['temp_name']}*! आप किस कोर्स के लिए डेमो लेना चाहते हैं?"
            if lang == "hi"
            else f"Thanks *{session['temp_name']}*! Which course demo would you like to book?"
        )
        send_buttons(from_number, msg, [
            ("course_ssc", "SSC Batch"),
            ("course_bank", "Banking Batch"),
            ("course_rail", "Railway Batch"),
        ])
        return

    if session.get("step") == "awaiting_demo_course" and (interactive_id or text_body):
        course_map = {
            "course_ssc": "SSC Batch",
            "course_bank": "Banking Batch",
            "course_rail": "Railway Batch",
        }
        chosen_course = course_map.get(interactive_id, text_body.strip())
        student_name = session.get("temp_name") or sender_name or "Student"
        session["step"] = None

        upsert_lead(
            phone=from_number,
            name=student_name,
            course=chosen_course,
            lang=lang,
            status="Demo_Booked",
            note="Booked Free Demo via Bot",
        )

        if lang == "hi":
            send_text(
                from_number,
                f"✅ *डेमो क्लास बुक हो गई है!*\n\n"
                f"• नाम: {student_name}\n"
                f"• कोर्स: {chosen_course}\n\n"
                f"हमारी टीम जल्द ही आपको समय कन्फर्म करने के लिए कॉल करेगी।",
            )
        else:
            send_text(
                from_number,
                f"✅ *Free Demo Booked!*\n\n"
                f"• Name: {student_name}\n"
                f"• Course: {chosen_course}\n\n"
                f"Our team will call you shortly to confirm your slot.",
            )

        if OWNER_NUMBER:
            send_text(
                OWNER_NUMBER,
                f"🎯 *New Demo Booking!*\n\n"
                f"• Name: {student_name}\n"
                f"• Phone: +{from_number}\n"
                f"• Course: {chosen_course}\n"
                f"• Saved in Google Sheet (Leads tab).",
            )
        return

    # 4. Smart Keyword Fallback (Hindi + English)
    if any(k in clean_text for k in ("fee", "fees", "फीस", "kitna", "paisa")):
        send_text(from_number, cfg["FEES_HI"] if lang == "hi" else cfg["FEES_EN"])
        send_followup_buttons(from_number, lang)
    elif any(k in clean_text for k in ("batch", "timing", "time", "बैच", "समय")):
        send_text(from_number, cfg["BATCH_HI"] if lang == "hi" else cfg["BATCH_EN"])
        send_followup_buttons(from_number, lang)
    elif any(k in clean_text for k in ("brochure", "pdf", "topper", "result", "ब्रोशर")):
        handle_brochure_and_toppers(from_number, lang, cfg)
    elif any(k in clean_text for k in ("test", "holiday", "chutti", "छुट्टी", "टेस्ट")):
        send_text(from_number, cfg["NOTICE_HI"] if lang == "hi" else cfg["NOTICE_EN"])
        send_followup_buttons(from_number, lang)
    elif any(k in clean_text for k in ("demo", "डेमो", "admission")):
        session["step"] = "awaiting_demo_name"
        msg = (
            "फ्री डेमो बुक करने के लिए कृपया अपना *पूरा नाम* लिखें:"
            if lang == "hi"
            else "To book your Free Demo, please type your *Full Name*:"
        )
        send_text(from_number, msg)
    else:
        send_main_menu(from_number, lang, cfg)
