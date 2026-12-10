#!/usr/bin/env python3
"""Email a PDF for course approval.

Usage:
    python send_course_approval.py path/to/file.pdf
    python send_course_approval.py transcript.pdf syllabus.pdf
    python send_course_approval.py file.pdf --to someone@example.com --subject "Hi" --body "See attached."

The Gmail app password is read from the GMAIL_APP_PASSWORD environment variable.
"""

import argparse
import os
import smtplib
import sys
from email.message import EmailMessage
from pathlib import Path

EMAIL_ADDRESS = "utampagenericstudent@gmail.com"
DEFAULT_DESTINATION = "utampacourseapproval@gmail.com"
DEFAULT_SUBJECT = "Course Approval"
DEFAULT_BODY = "I want to transfer over a course, please."
MAX_BYTES = 25 * 1024 * 1024  # Gmail's limit for all attachments combined


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Email one or more PDFs for course approval.")
    parser.add_argument("pdfs", type=Path, nargs="+", metavar="pdf", help="path(s) to the PDF(s) to attach")
    parser.add_argument("--to", default=DEFAULT_DESTINATION, help=f"recipient (default: {DEFAULT_DESTINATION})")
    parser.add_argument("--subject", default=DEFAULT_SUBJECT, help="email subject")
    parser.add_argument("--body", default=DEFAULT_BODY, help="email body text")
    return parser.parse_args()


def load_pdf(path: Path) -> bytes:
    if not path.is_file():
        sys.exit(f"Error: file not found: {path}")
    data = path.read_bytes()
    if not data.startswith(b"%PDF"):
        sys.exit(f"Error: {path} doesn't look like a PDF.")
    return data


def main() -> None:
    args = parse_args()

    password = os.environ.get("GMAIL_APP_PASSWORD")
    if not password:
        sys.exit("Error: set the GMAIL_APP_PASSWORD environment variable first.")

    # Load and check every file before sending anything
    attachments = [(path.name, load_pdf(path)) for path in args.pdfs]
    total = sum(len(data) for _, data in attachments)
    if total > MAX_BYTES:
        sys.exit(f"Error: the PDFs total {total / 1024 / 1024:.1f} MB, over Gmail's 25 MB limit.")

    msg = EmailMessage()
    msg["Subject"] = args.subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = args.to
    msg.set_content(args.body)
    for filename, data in attachments:
        msg.add_attachment(
            data,
            maintype="application",
            subtype="pdf",
            filename=filename,
        )

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, password)
            server.send_message(msg)
    except Exception as e:
        sys.exit(f"An error occurred while trying to send email: {e}")

    names = ", ".join(name for name, _ in attachments)
    print(f"Email with {len(attachments)} PDF(s) ({names}) dispatched to {args.to}.")


if __name__ == "__main__":
    main()