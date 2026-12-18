import os
import csv
import datetime
import requests
from flask import Flask, request

app = Flask(__name__)

# Environment Variables (Render / Server par set honge)
TOKEN = os.getenv("WHATSAPP_TOKEN", "")
PHONE_ID = os.getenv("PHONE_NUMBER_ID", "")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "demo123")
OWNER = os.getenv("OWNER_NUMBER", "")  # Country code ke sath, bina '+' (e.g. 919876543210)

API_URL = f"https://graph.facebook.com/v21.0/{PHONE_ID}/messages"

# ==========================================
# DEMO DATA: Har client ke liye yahan badlo
# ==========================================
INSTITUTE = "Shiv Coaching Classes"

FEES_TEXT = (
    "*Fees Structure*\n\n"
    "• SSC Batch: ₹12,000 / 6 mahine\n"
    "• Banking Batch: ₹15,000 / 6 mahine\n"
    "• Railway Batch: ₹10,000 / 4 mahine\n\n"
    "Installment option available hai."
)

BATCH_TEXT = (
    "*Batch Timing*\n\n"
    "• Morning: 7:00 AM - 9:00 AM\n"
    "• Afternoon: 2:00 PM - 4:00 PM\n"
    "• Evening: 5:00 PM - 7:00 PM\n\n"
    "Naya batch har mahine ki 1 tareekh ko shuru hota hai."
)

RESULTS_TEXT = (
    "*Our Results*\n\n"
    "Pichhle saal ke selected students ki list aur toppers ka detail "
    "counsellor aapko share karenge."
)

LOCATION = {
    "latitude": 27.5530,
    "longitude": 76.6346,
    "name": INSTITUTE,
    "address": "Alwar, Rajasthan",
}

LEADS_FILE = "leads.csv"

sessions = {}   # user number -> {"step": ..., "data": {...}}
seen_ids = set() # duplicate webhook se bachne ke liye

# ==========================================
# SENDING HELPERS
# ==========================================
def _post(payload):
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
    }
    payload["messaging_product"] = "whatsapp"
    try:
        r = requests.post(API_URL, json=payload, headers=headers, timeout=15)
        if r.status_code >= 300:
            print("Send error:", r.status_code, r.text)
    except requests.RequestException as e:
        print("Network error:", e)

def send_text(to, body):
    _post({"to": to, "type": "text", "text": {"body": body}})

def send_buttons(to, body, buttons):
    """buttons: max 3 -> [(id, title), ...] title max 20 chars"""
    _post({
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": body},
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": i, "title": t}}
                    for i, t in buttons
                ]
            },
        },
    })

def send_list(to, body, button_text, rows):
    """rows: max 10 -> [(id, title, description), ...] title max 24 chars"""
    _post({
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "list",
            "body": {"text": body},
            "action": {
                "button": button_text,
                "sections": [{
                    "title": "Options",
                    "rows": [
                        {"id": i, "title": t, "description": d}
                        for i, t, d in rows
                    ],
                }],
            },
        },
    })

def send_location(to):
    _post({"to": to, "type": "location", "location": LOCATION})

# ==========================================
# BOT FLOW
# ==========================================
def send_menu(to):
    send_list(
        to,
        f"Namaste! *{INSTITUTE}* mein aapka swagat hai.\nAapko kis cheez ki jaankari chahiye?",
        "Menu Kholein",
        [
            ("fees", "Fees", "Course ki fees jaanein"),
            ("batch", "Batch Timing", "Batch ke time dekhein"),
            ("demo", "Free Demo Class", "Demo class book karein"),
            ("results", "Results", "Selections aur toppers"),
            ("location", "Location", "Institute ka address"),
            ("counsellor", "Counsellor Se Baat", "Seedha baat karein"),
        ],
    )

def after_info(to):
    send_buttons(to, "Aur kuch madad chahiye?", [
        ("demo", "Book Free Demo"),  # Fixed: 14 chars (max 20 allowed)
        ("menu", "Main Menu"),
    ])

def save_lead(number, data, kind):
    row = [
        datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        kind,
        data.get("name", ""),
        data.get("course", ""),
        data.get("slot", ""),
        data.get("query", ""),
        number,
    ]
    new_file = not os.path.exists(LEADS_FILE)
    with open(LEADS_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["time", "type", "name", "course", "slot", "query", "whatsapp"])
        w.writerow(row)

def notify_owner(number, data, kind):
    if not OWNER:
        return
    msg = (
        f"🔔 *Naya Inquiry* ({kind})\n"
        f"Naam: {data.get('name', '-')}\n"
        f"Course: {data.get('course', '-')}\n"
        f"Slot: {data.get('slot', '-')}\n"
        f"Sawal: {data.get('query', '-')}\n"
        f"WhatsApp: https://wa.me/{number}"
    )
    send_text(OWNER, msg)

def handle_input(user, kind, value):
    sess = sessions.get(user)

    # Multi-step lead capture
    if sess and kind == "text":
        step = sess["step"]
        if step == "name":
            sess["data"]["name"] = value
            sess["step"] = "course"
            send_text(user, "Dhanyavaad! Aap kaunsi taiyari kar rahe hain? (jaise SSC / Banking / Railway)")
            return

        if step == "course":
            sess["data"]["course"] = value
            sess["step"] = "slot"
            send_buttons(user, "Demo class ke liye kaunsa time theek rahega?", [
                ("slot_morning", "Morning"),
                ("slot_afternoon", "Afternoon"),
                ("slot_evening", "Evening"),
            ])
            return

        if step == "query":
            sess["data"]["query"] = value
            save_lead(user, sess["data"], "Counsellor")
            notify_owner(user, sess["data"], "Counsellor")
            sessions.pop(user, None)
            send_text(user, "Aapka message counsellor ko bhej diya gaya hai. Wo jaldi aapse sampark karenge. 🙏")
            return

    if sess and kind == "id" and value.startswith("slot_") and sess["step"] == "slot":
        sess["data"]["slot"] = value.replace("slot_", "").capitalize()
        save_lead(user, sess["data"], "Demo")
        notify_owner(user, sess["data"], "Demo Class")
        name = sess["data"].get("name", "")
        sessions.pop(user, None)
        send_text(
            user,
            f"✅ Done {name}! Aapki free demo class request mil gayi hai.\n"
            "Counsellor jaldi confirm karenge. Aapko reminder bhi milega.",
        )
        return

    # Menu routing
    if kind == "id":
        if value == "fees":
            send_text(user, FEES_TEXT)
            after_info(user)
        elif value == "batch":
            send_text(user, BATCH_TEXT)
            after_info(user)
        elif value == "results":
            send_text(user, RESULTS_TEXT)
            after_info(user)
        elif value == "location":
            send_location(user)
            after_info(user)
        elif value == "demo":
            sessions[user] = {"step": "name", "data": {}}
            send_text(user, "Badhiya! Demo class book karte hain.\nAapka *naam* kya hai?")
        elif value == "counsellor":
            sessions[user] = {"step": "query", "data": {}}
            send_text(user, "Zaroor! Apna naam aur sawal likh dein, counsellor aapko call/message karenge.")
        else:
            send_menu(user)
        return

    # Koi bhi normal text (Hi, Hello, etc.) -> Menu
    send_menu(user)

# ==========================================
# WEBHOOK ROUTES
# ==========================================
@app.route("/webhook", methods=["GET"])
def verify():
    if (
        request.args.get("hub.mode") == "subscribe"
        and request.args.get("hub.verify_token") == VERIFY_TOKEN
    ):
        return request.args.get("hub.challenge", ""), 200
    return "Forbidden", 403

@app.route("/webhook", methods=["POST"])
def webhook():
    body = request.get_json(silent=True) or {}
    try:
        for entry in body.get("entry", []):
            for change in entry.get("changes", []):
                for msg in change.get("value", {}).get("messages", []):
                    if msg["id"] in seen_ids:
                        continue
                    seen_ids.add(msg["id"])
                    user = msg["from"]
                    mtype = msg.get("type")

                    if mtype == "text":
                        handle_input(user, "text", msg["text"]["body"].strip())
                    elif mtype == "interactive":
                        inter = msg["interactive"]
                        item = inter.get("button_reply") or inter.get("list_reply") or {}
                        handle_input(user, "id", item.get("id", "menu"))
                    else:
                        send_menu(user)
    except Exception as e:
        print("Handler error:", e)
    return "OK", 200

@app.route("/")
def home():
    return "Bot is running", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))
