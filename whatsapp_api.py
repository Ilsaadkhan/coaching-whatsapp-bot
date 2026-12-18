import logging
import requests
from config import GRAPH_API_VERSION, PHONE_NUMBER_ID, WHATSAPP_TOKEN

logger = logging.getLogger(__name__)


def send_whatsapp_payload(payload):
    """Base function to send any payload to Meta WhatsApp Cloud API."""
    url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=15)
        if resp.status_code >= 400:
            logger.error(f"WhatsApp API Error {resp.status_code}: {resp.text}")
        return resp
    except Exception as e:
        logger.error(f"WhatsApp Request Exception: {e}")
        return None


def send_text(to, body):
    """Send a normal text message."""
    return send_whatsapp_payload({
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": body},
    })


def send_buttons(to, body, buttons):
    """
    Send interactive reply buttons.
    buttons: list of (id, title) tuples. Max 3 buttons, title <= 20 chars.
    """
    return send_whatsapp_payload({
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": body},
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": b_id, "title": b_title[:20]}}
                    for b_id, b_title in buttons[:3]
                ]
            },
        },
    })


def send_list_menu(to, body, button_text, rows):
    """
    Send an interactive list menu.
    rows: list of (id, title <= 24 chars, description <= 72 chars).
    """
    return send_whatsapp_payload({
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "list",
            "body": {"text": body},
            "action": {
                "button": button_text[:20],
                "sections": [
                    {
                        "title": "Options",
                        "rows": [
                            {"id": r_id, "title": r_title[:24], "description": r_desc[:72]}
                            for r_id, r_title, r_desc in rows
                        ],
                    }
                ],
            },
        },
    })


def send_document(to, pdf_url, filename, caption=""):
    """Send a PDF brochure or document."""
    return send_whatsapp_payload({
        "messaging_product": "whatsapp",
        "to": to,
        "type": "document",
        "document": {"link": pdf_url, "filename": filename, "caption": caption},
    })


def send_image(to, image_url, caption=""):
    """Send an image (e.g., Toppers poster)."""
    return send_whatsapp_payload({
        "messaging_product": "whatsapp",
        "to": to,
        "type": "image",
        "image": {"link": image_url, "caption": caption},
    })
