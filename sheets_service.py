import json
import time
import logging
from datetime import datetime
import gspread
from google.oauth2.service_account import Credentials
from config import GOOGLE_SHEET_ID, GOOGLE_CREDENTIALS_JSON, DEFAULT_CONFIG, IST

logger = logging.getLogger(__name__)

# 5-minute in-memory cache for Config tab
_config_cache = {"data": None, "fetched_at": 0}


def get_gsheet_client():
    """Authenticate and return the Google Spreadsheet object."""
    if not GOOGLE_SHEET_ID or not GOOGLE_CREDENTIALS_JSON:
        return None
    try:
        creds_dict = json.loads(GOOGLE_CREDENTIALS_JSON)
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ]
        creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
        client = gspread.authorize(creds)
        return client.open_by_key(GOOGLE_SHEET_ID)
    except Exception as e:
        logger.error(f"Google Sheets connection error: {e}")
        return None


def get_config():
    """Fetch dynamic coaching config from 'Config' tab with 5-minute cache."""
    now = time.time()
    if _config_cache["data"] and (now - _config_cache["fetched_at"] < 300):
        return _config_cache["data"]

    cfg = DEFAULT_CONFIG.copy()
    sheet = get_gsheet_client()
    if sheet:
        try:
            ws = sheet.worksheet("Config")
            rows = ws.get_all_values()
            for row in rows[1:]:  # Skip header row
                if len(row) >= 2 and row[0].strip():
                    cfg[row[0].strip()] = row[1].strip()
        except Exception as e:
            logger.error(f"Config tab read error (using defaults): {e}")

    _config_cache["data"] = cfg
    _config_cache["fetched_at"] = now
    return cfg


def upsert_lead(phone, name="", course="", lang="en", status="New", note=""):
    """Insert a new lead or update an existing student in the 'Leads' tab."""
    sheet = get_gsheet_client()
    if not sheet:
        logger.warning("Google Sheet not configured; skipping lead save.")
        return

    try:
        ws = sheet.worksheet("Leads")
        now_str = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")
        records = ws.get_all_values()

        # Search existing row by Phone (Column B -> index 1)
        target_row = None
        for idx, row in enumerate(records[1:], start=2):
            if len(row) > 1 and row[1].strip() == str(phone).strip():
                target_row = idx
                break

        if target_row:
            existing = records[target_row - 1]
            existing += [""] * (9 - len(existing))  # Ensure 9 columns

            new_name = name or existing[2]
            new_course = course or existing[3]
            new_lang = lang or existing[4]

            # Preserve manual statuses like 'Called' or 'Joined'
            if status in ("Demo_Booked", "Human_Requested"):
                new_status = status
            elif existing[5] in ("", "New", "Human_Requested"):
                new_status = status
            else:
                new_status = existing[5]

            new_note = note or existing[8]

            ws.update(
                f"A{target_row}:I{target_row}",
                [[
                    existing[0],
                    str(phone),
                    new_name,
                    new_course,
                    new_lang,
                    new_status,
                    existing[6] or "No",
                    now_str,
                    new_note,
                ]],
            )
        else:
            # Columns: Created_At | Phone | Name | Course | Lang | Status | FollowUp_Sent | Last_Active_IST | Notes
            ws.append_row([
                now_str, str(phone), name, course, lang, status, "No", now_str, note
            ])
    except Exception as e:
        logger.error(f"Lead upsert error: {e}")


def get_pending_followups(followup_hours):
    """Return list of leads eligible for the 22-hr free follow-up reminder."""
    sheet = get_gsheet_client()
    if not sheet:
        return None, []

    ws = sheet.worksheet("Leads")
    rows = ws.get_all_values()
    now = datetime.now(IST)
    pending = []

    for idx, row in enumerate(rows[1:], start=2):
        if len(row) < 8:
            continue
        phone = row[1].strip()
        name = row[2].strip() or "Student"
        lang = row[4].strip() or "en"
        status = row[5].strip()
        followup_sent = row[6].strip().lower()
        last_active_str = row[7].strip()

        if status != "New" or followup_sent == "yes" or not last_active_str:
            continue

        try:
            last_active = datetime.strptime(last_active_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=IST)
        except ValueError:
            continue

        hours_passed = (now - last_active).total_seconds() / 3600.0
        if followup_hours <= hours_passed <= 23.8:
            pending.append({
                "row_idx": idx,
                "phone": phone,
                "name": name,
                "lang": lang,
            })

    return ws, pending
