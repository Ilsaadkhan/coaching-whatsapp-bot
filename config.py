import os
from datetime import timedelta, timezone

# ===================== ENVIRONMENT VARIABLES =====================
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "coaching_secret_123")
WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN", "")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID", "")
OWNER_NUMBER = os.environ.get("OWNER_NUMBER", "")  # e.g., 918003911771
GOOGLE_SHEET_ID = os.environ.get("GOOGLE_SHEET_ID", "")
GOOGLE_CREDENTIALS_JSON = os.environ.get("GOOGLE_CREDENTIALS_JSON", "")
CRON_SECRET = os.environ.get("CRON_SECRET", "followup_secret_123")
GRAPH_API_VERSION = os.environ.get("GRAPH_API_VERSION", "v22.0")

# Indian Standard Time (IST)
IST = timezone(timedelta(hours=5, minutes=30))

# ===================== DEFAULT CONFIG (FALLBACK) =====================
DEFAULT_CONFIG = {
    "COACHING_NAME": "Shiv Coaching Classes",
    "FEES_EN": (
        "*Fees Structure*\n\n"
        "• SSC Batch: ₹12,000 / 6 months\n"
        "• Banking Batch: ₹15,000 / 6 months\n"
        "• Railway Batch: ₹10,000 / 4 months\n\n"
        "Installment option available."
    ),
    "FEES_HI": (
        "*फीस की जानकारी*\n\n"
        "• SSC बैच: ₹12,000 / 6 महीने\n"
        "• Banking बैच: ₹15,000 / 6 महीने\n"
        "• Railway बैच: ₹10,000 / 4 महीने\n\n"
        "किश्तों (Installment) की सुविधा उपलब्ध है।"
    ),
    "BATCH_EN": (
        "*Upcoming Batches & Timings*\n\n"
        "• Morning Batch: 7:00 AM – 10:00 AM\n"
        "• Day Batch: 10:30 AM – 1:30 PM\n"
        "• Evening Batch: 4:00 PM – 7:00 PM\n\n"
        "New batch starts every Monday."
    ),
    "BATCH_HI": (
        "*नए बैच और समय*\n\n"
        "• सुबह का बैच: 7:00 AM – 10:00 AM\n"
        "• दोपहर का बैच: 10:30 AM – 1:30 PM\n"
        "• शाम का बैच: 4:00 PM – 7:00 PM\n\n"
        "हर सोमवार नया बैच शुरू होता है।"
    ),
    "NOTICE_EN": (
        "*Test & Holiday Updates*\n\n"
        "• Weekly Mock Test: Every Saturday at 9:00 AM\n"
        "• Result: Every Monday on notice board\n"
        "• Sunday: Coaching Closed"
    ),
    "NOTICE_HI": (
        "*टेस्ट और छुट्टी की जानकारी*\n\n"
        "• साप्ताहिक मॉक टेस्ट: हर शनिवार सुबह 9:00 बजे\n"
        "• रिजल्ट: हर सोमवार नोटिस बोर्ड पर\n"
        "• रविवार: कोचिंग बंद रहेगी"
    ),
    "BROCHURE_PDF_URL": "",
    "TOPPERS_IMAGE_URL": "",
    "FOLLOWUP_HOURS": "22",
}
