import json
import os
from pathlib import Path

from dotenv import load_dotenv

from attachment_downloader import get_cv_attachments, save_attachment
from cv_text_ectractor import extract_cv_text
from gmail_reader import get_header, get_message, search_emails

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

QUERY = os.getenv("GMAIL_QUERY", "in:inbox has:attachment (filename:pdf OR filename:docx)")
MAX_EMAILS = int(os.getenv("MAX_EMAILS", "20"))

PROCESSED_FILE = BASE_DIR / "processed_ids.txt"
CANDIDATES_FILE = BASE_DIR / "candidates.json"


def main():
    job_text = (BASE_DIR / "job_text.txt").read_text(encoding="utf-8")
    print(f"Job description loaded ({len(job_text)} characters)")

    processed = set()
    if PROCESSED_FILE.exists():
        processed = set(PROCESSED_FILE.read_text().split())

    candidates = []
    if CANDIDATES_FILE.exists():
        candidates = json.loads(CANDIDATES_FILE.read_text(encoding="utf-8"))

    for item in search_emails(QUERY, MAX_EMAILS):
        message_id = item["id"]
        if message_id in processed:
            continue

        message = get_message(message_id)
        sender = get_header(message["payload"].get("headers", []), "From")
        print(f"Email from: {sender}")

        for attachment in get_cv_attachments(message):
            # message_id prefix avoids name clashes between candidates
            attachment["filename"] = f"{message_id}_{attachment['filename']}"
            try:
                path = save_attachment(message_id, attachment)
                text = extract_cv_text(str(path)).strip()
                print(f"  OK: {path.name} ({len(text)} characters)")
                candidates.append(
                    {"sender": sender, "file": str(path), "cv_text": text}
                )
            except Exception as error:
                print(f"  Failed: {attachment['filename']} -> {error}")

        with open(PROCESSED_FILE, "a") as f:
            f.write(message_id + "\n")

    CANDIDATES_FILE.write_text(
        json.dumps(candidates, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Done. {len(candidates)} CV(s) saved to {CANDIDATES_FILE.name}")


if __name__ == "__main__":
    main()
