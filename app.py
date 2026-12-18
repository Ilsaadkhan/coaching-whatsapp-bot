import os
import time
import logging
from flask import Flask, request, jsonify

from config import VERIFY_TOKEN, CRON_SECRET
from sheets_service import get_config, get_pending_followups
from whatsapp_api import send_buttons
from bot_flows import process_incoming_message

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cache to ignore duplicate webhook retries from Meta
processed_msg_ids = {}


@app.route("/", methods=["GET"])
def home():
    return "Shiv Coaching Bot v2.0 (Modular) is running!", 200


@app.route("/webhook", methods=["GET"])
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Forbidden", 403


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}
    try:
        for entry in data.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                messages = value.get("messages", [])
                contacts = value.get("contacts", [])
                sender_name = contacts[0].get("profile", {}).get("name", "") if contacts else ""

                for msg in messages:
                    msg_id = msg.get("id")
                    if msg_id in processed_msg_ids:
                        continue
                    processed_msg_ids[msg_id] = time.time()

                    # Clean old IDs so memory stays low
                    if len(processed_msg_ids) > 500:
                        cutoff = time.time() - 3600
                        for k in [k for k, v in processed_msg_ids.items() if v < cutoff]:
                            processed_msg_ids.pop(k, None)

                    from_number = msg.get("from")
                    msg_type = msg.get("type")
                    text_body = ""
                    interactive_id = ""

                    if msg_type == "text":
                        text_body = msg.get("text", {}).get("body", "")
                    elif msg_type == "interactive":
                        inter = msg.get("interactive", {})
                        if inter.get("type") == "button_reply":
                            interactive_id = inter["button_reply"]["id"]
                        elif inter.get("type") == "list_reply":
                            interactive_id = inter["list_reply"]["id"]
                    else:
                        continue

                    process_incoming_message(from_number, sender_name, text_body, interactive_id)
    except Exception as e:
        logger.error(f"Webhook processing error: {e}")

    return jsonify({"status": "ok"}), 200


@app.route("/run-followups", methods=["GET", "POST"])
def run_followups():
    """Triggered by cron-job.org every 15-30 mins for free 22-hr follow-ups."""
    if request.args.get("secret", "") != CRON_SECRET:
        return jsonify({"error": "Unauthorized"}), 401

    cfg = get_config()
    followup_hours = float(cfg.get("FOLLOWUP_HOURS", "22"))
    sent_count = 0

    try:
        ws, pending_leads = get_pending_followups(followup_hours)
        if not ws:
            return jsonify({"status": "skipped", "reason": "Google Sheet not configured"}), 200

        for lead in pending_leads:
            if lead["lang"] == "hi":
                body = (
                    f"नमस्ते {lead['name']}! आपने कल *{cfg['COACHING_NAME']}* के बारे में जानकारी ली थी।\n"
                    f"क्या आप हमारी *फ्री डेमो क्लास* जॉइन करना चाहेंगे?"
                )
                send_buttons(lead["phone"], body, [
                    ("menu_demo", "फ्री डेमो बुक करें"),
                    ("menu_human", "सर/मैम से बात करें"),
                ])
            else:
                body = (
                    f"Hi {lead['name']}! You inquired about *{cfg['COACHING_NAME']}* yesterday.\n"
                    f"Would you like to book a *Free Demo Class* this week?"
                )
                send_buttons(lead["phone"], body, [
                    ("menu_demo", "Book Free Demo"),
                    ("menu_human", "Talk to Counsellor"),
                ])

            ws.update_cell(lead["row_idx"], 7, "Yes")  # FollowUp_Sent = Yes
            sent_count += 1
    except Exception as e:
        logger.error(f"Follow-up job error: {e}")
        return jsonify({"status": "error", "details": str(e)}), 500

    return jsonify({"status": "ok", "followups_sent": sent_count}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
