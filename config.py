import os
from datetime import timezone, timedelta

# ==================== ENVIRONMENT VARIABLES ====================
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "coaching_secret_123")
WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN", "")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID", "1639776735876801")
OWNER_NUMBER = os.environ.get("OWNER_NUMBER", "")
GOOGLE_SHEET_ID = os.environ.get("GOOGLE_SHEET_ID", "")
GOOGLE_CREDENTIALS_JSON = os.environ.get("GOOGLE_CREDENTIALS_JSON", "")
CRON_SECRET = os.environ.get("CRON_SECRET", "shiv_cron_999")

META_API_VERSION = "v22.0"
GRAPH_API_VERSION = "v22.0"
IST = timezone(timedelta(hours=5, minutes=30))

# ==================== GURUKRIPA DEFAULT CONFIG ====================
DEFAULT_CONFIG = {
    "COACHING_NAME": "Gurukripa Career Institute",
    "TAGLINE": "Jahan Sapne Bante Hain Selection — JEE, NEET & NDA ka Bharosa, Gurukripa!",
    "FEES_EN": (
        "*Gurukripa Career Institute — Course Fees (2026-27)*\n"
        "_Jahan Sapne Bante Hain Selection — JEE, NEET & NDA ka Bharosa, Gurukripa!_\n\n"
        "• NEET (UG) Medical: ₹1,15,000 / year\n"
        "• JEE Mains + Advanced: ₹1,20,000 / year\n"
        "• NDA Foundation / Target: ₹65,000 / year\n"
        "• GSAT Scholarship: Up to 90% Fee Waiver! (https://gsat.gurukripa.ac.in/)"
    ),
    "FEES_HI": (
        "*गुरुकृपा करियर इंस्टिट्यूट — कोर्स फीस (2026-27)*\n"
        "_जहाँ सपने बनते हैं सिलेक्शन — JEE, NEET और NDA का भरोसा, गुरुकृपा!_\n\n"
        "• NEET (UG) मेडिकल: ₹1,15,000 / वर्ष\n"
        "• JEE Mains + Advanced: ₹1,20,000 / वर्ष\n"
        "• NDA फाउंडेशन / टारगेट: ₹65,000 / वर्ष\n"
        "• GSAT स्कॉलरशिप: 90% तक फीस में छूट! (https://gsat.gurukripa.ac.in/)"
    ),
    "BATCH_EN": (
        "*Upcoming Batches (Sikar | Alwar | Jaipur | Jodhpur | Agra)*\n"
        "• Morning Batch: 7:30 AM – 1:30 PM\n"
        "• Evening Batch: 2:30 PM – 7:30 PM\n"
        "• New JEE, NEET & NDA Batches starting next Monday!"
    ),
    "BATCH_HI": (
        "*नए बैच की जानकारी (सीकर | अलवर | जयपुर | जोधपुर | आगरा)*\n"
        "• सुबह का बैच: 7:30 AM – 1:30 PM\n"
        "• शाम का बैच: 2:30 PM – 7:30 PM\n"
        "• नए JEE, NEET और NDA बैच अगले सोमवार से शुरू!"
    ),
    "NOTICE_EN": (
        "*Important Update:*\n"
        "• GSAT Scholarship Test registrations are LIVE at https://gsat.gurukripa.ac.in/\n"
        "• Head Office: Jyoti Nagar, Piprali Road, Sikar\n"
        "• Helpline: +91 88751 24365 | Web: https://gurukripa.ac.in/"
    ),
    "NOTICE_HI": (
        "*जरूरी सूचना:*\n"
        "• GSAT स्कॉलरशिप टेस्ट के रजिस्ट्रेशन शुरू: https://gsat.gurukripa.ac.in/\n"
        "• हेड ऑफिस: ज्योति नगर, पिपराली रोड, सीकर\n"
        "• हेल्पलाइन: +91 88751 24365 | वेबसाइट: https://gurukripa.ac.in/"
    ),
    "BROCHURE_PDF_URL": "",
    "TOPPERS_IMAGE_URL": "",
    "FOLLOWUP_HOURS": "22"
}
