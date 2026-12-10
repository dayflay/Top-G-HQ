"""Testing tool for emailing a PDF for course approval.

Usage:
    python send_course_approval.py path/to/file.pdf
    python send_course_approval.py file.pdf --to someone@example.com --subject "Hi" --body "See attached."

Please don't hack our email bot. I'll cry.
"""

import argparse
import smtplib
import sys
from email.message import EmailMessage
from pathlib import Path

EMAIL_ADDRESS = "utampagenericstudent@gmail.com"
DEFAULT_DESTINATION = "utampacourseapproval@gmail.com"
DEFAULT_SUBJECT = "Course Approval"
DEFAULT_BODY = "I want to transfer over a course, please."
PASSWORD = "yhsr ipvv mroi mtqc" # whatever bruh
MAX_BYTES = 25 * 1024 * 1024  # Gmail's attachment limit


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Email a PDF for course approval.")
    parser.add_argument("pdf", type=Path, help="path to the PDF to attach")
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
    if len(data) > MAX_BYTES:
        sys.exit(f"Error: {path} is larger than Gmail's 25 MB limit.")
    return data


def main() -> None:
    args = parse_args()

    pdf_data = load_pdf(args.pdf)

    msg = EmailMessage()
    msg["Subject"] = args.subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = args.to
    msg.set_content(args.body)
    msg.add_attachment(
        pdf_data,
        maintype="application",
        subtype="pdf",
        filename=args.pdf.name,
    )

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, PASSWORD)
            server.send_message(msg)
    except Exception as e:
        sys.exit(f"An error occurred while trying to send email: {e}")

    print(f"Email with {args.pdf.name} dispatched to {args.to}.")


if __name__ == "__main__":
    main()