import os
import time
import email
import email.policy
import queue
import smtplib
import imaplib
import logging
import threading
import contextlib

from dotenv import load_dotenv
from email.message import EmailMessage
from email.utils import parseaddr

import pdf_check

load_dotenv()

USERNAME = os.getenv("BOT_USERNAME")
PASSWORD = os.getenv("BOT_PASSWORD")
POLL_SECONDS = 30
NUM_WORKERS = 3
DRY_RUN = os.getenv("DRY_RUN") == "TRUE"
CHAIR_EMAIL = os.getenv("CHAIR_EMAIL")
ALLOWED_DOMAINS = {d.strip().lower() for d in os.getenv("ALLOWED_DOMAINS", "ut.edu,spartans.ut.edu").split(",") if d.strip()}

REPLY_TEXT = """Hi,

This inbox doesn't follow replies to earlier emails. If you've updated your application, please send it as a brand-new email (not a reply) with everything included: your message and all required attachments.

Thanks,
UTampa Course Approval"""

RECEIVED_TEXT = """Hi,

Your application has been received and sent to the department chair for review. They'll contact you directly with a decision.

Thanks,
UTampa Course Approval"""

SUGGESTIONS_TEXT = """Hi,

Your application couldn't be sent for review yet. Please fix the following and send a brand-new email (not a reply) with everything included:

{problems}

Thanks,
UTampa Course Approval"""

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(threadName)s] %(message)s")
log = logging.getLogger(__name__)

work_q = queue.Queue()
stop_event = threading.Event()


def construct_message(recipient, subject, content, attachments=None):
	"""
	:param recipient: The email to send the message to
	:type recipient: str
	:param subject: The subject of the email
	:type subject: str
	:param content: The email's text content
	:type content: str
	:param attachments: Any attachments the email might have
	:type attachments: list[], optional
	:return: The message object
	:rtype: EmailMessage
	"""

	msg = EmailMessage()
	msg["Subject"] = subject
	msg["From"] = "utampacourseapproval@gmail.com"
	msg["To"] = recipient
	msg.set_content(content)

	if attachments is not None:
		for file in attachments:
			msg.add_attachment(file)

	return msg


def connect_smtp():
	"""Task to setup the smtp connection (for sending)"""

	server = smtplib.SMTP("smtp.gmail.com", 587)
	server.starttls()
	server.login(USERNAME, PASSWORD)
	return server


def connect_imap():
	"""Task to setup the imtp connection (for receiving)"""

	mail = imaplib.IMAP4_SSL("imap.gmail.com")
	mail.login(USERNAME, PASSWORD)
	mail.select("inbox")
	return mail


def poll_inbox():
	"""Task to get new messages from the mailbox"""

	mail = None
	while not stop_event.is_set():
		try:
			if mail is None:
				mail = connect_imap()
				log.info("imap connected")

			mail.select("inbox")
			_, data = mail.search(None, "UNSEEN")
			ids = data[0].split()
			if ids:
				log.info(f"found {len(ids)} unread")

			# make sure we don't read the same thing twice
			for msg_id in ids:
				_, msg_data = mail.fetch(msg_id, "(RFC822)")
				mail.store(msg_id, "+FLAGS", "\\Seen")
				work_q.put(email.message_from_bytes(msg_data[0][1], policy=email.policy.default))

		except (imaplib.IMAP4.error, OSError) as e:
			log.warning(f"imap error, will reconnect: {e}")
			mail = None

		stop_event.wait(POLL_SECONDS)

	if mail is not None:
		with contextlib.suppress(imaplib.IMAP4.error, OSError):
			mail.logout()


def is_reply(msg):
	return bool(msg["In-Reply-To"] or msg["References"])


def sender_is_trusted(msg, sender):
	"""check the email for suspicious materials"""

	if sender.rsplit("@", 1)[-1] not in ALLOWED_DOMAINS: # domains are clamped down for now, only use student id's
		log.info(f"ignoring {sender}: domain not allowed")
		return False

	# check gmail headers for any issues
	results = str((msg.get_all("Authentication-Results") or [""])[0]).lower()
	if not results.startswith("mx.google.com") or "dmarc=pass" not in results:
		log.warning(f"ignoring {sender}: failed sender verification ({results[:200]})")
		return False

	return True


def check_application(msg):
	"""Returns (problems, form); an empty problems list means the application is acceptable"""

	pdfs = [part for part in msg.iter_attachments()
		if part.get_content_type() == "application/pdf" or (part.get_filename() or "").lower().endswith(".pdf")]

	if not pdfs:
		return ["- Attach your completed transient form as a PDF."], None
	if len(pdfs) > 1:
		return ["- Attach only one PDF: your completed transient form."], None

	data = pdfs[0].get_payload(decode=True) or b""
	if len(data) > pdf_check.MAX_PDF_BYTES:
		return [f"- Your PDF must be smaller than {pdf_check.MAX_PDF_BYTES // (1024 * 1024)} MB."], None

	status, form = pdf_check.parse_form(data)
	if status != "ok":
		log.warning(f"could not parse pdf: {form}")
		return ["- We couldn't read your transient form. Please attach the official UTampa transient form, filled out digitally (not scanned)."], None

	problems = []
	if not form["name"]:
		problems.append("- Fill in your name on the form.")
	if not form["id"].isdigit():
		problems.append("- Fill in your UTampa ID number on the form.")
	if not form["transfer_courses"]:
		problems.append("- List at least one course you want to transfer, including its credit hours.")
	elif len(form["ut_courses"]) < len(form["transfer_courses"]):
		problems.append("- Fill in the UTampa equivalent course and approval type for every transfer course you listed.")

	return problems, form


def forward_to_chair(form, sender):
	lines = [
		f"New course approval application from {sender}.",
		"",
		f"Student: {form['name']} (ID {form['id']})",
		"",
		"Requested transfers:",
	]
	for t, u in zip(form["transfer_courses"], form["ut_courses"]):
		lines.append(f"  {t['id']} {t['title']} ({t['hours']} cr) -> UTampa {u['id']} {u['title']} [{t['approval']}]")
	lines += ["", "The student's form is attached with any scripts removed. Replying to this email will go to the student."]

	fwd = construct_message(CHAIR_EMAIL, f"Course approval application: {form['name']}", "\n".join(lines))
	fwd["Reply-To"] = sender
	fwd.add_attachment(form["pdf"], maintype="application", subtype="pdf", filename="transient_form.pdf")
	return fwd


def handle_email(msg):
	"""Returns the list of emails to send in response to msg"""

	sender = parseaddr(str(msg["From"] or ""))[1].lower()
	if not sender or sender in ((USERNAME or "").lower(), CHAIR_EMAIL.lower()):
		return []
	if not sender_is_trusted(msg, sender):
		return []

	subject = "Re: " + str(msg["Subject"] or "")[:150]

	if is_reply(msg):
		return [construct_message(sender, subject, REPLY_TEXT)]

	problems, form = check_application(msg)
	if problems:
		return [construct_message(sender, subject, SUGGESTIONS_TEXT.format(problems="\n".join(problems)))]

	return [forward_to_chair(form, sender), construct_message(sender, subject, RECEIVED_TEXT)]


def send_replies():
	"""Task to dispatch replies to emails"""

	smtp = None

	while not (stop_event.is_set() and work_q.empty()):
		try:
			incoming = work_q.get(timeout=1)
		except queue.Empty:
			continue

		try:
			for out in handle_email(incoming):
				if DRY_RUN:
					log.info(f"dry run: would send '{out['Subject']}' to {out['To']}")
					continue

				# only retry once (gmail sucks)
				for attempt in range(2):
					try:
						if smtp is None:
							smtp = connect_smtp()
						smtp.send_message(out)
						log.info(f"sent '{out['Subject']}' to {out['To']}")
						break

					except (smtplib.SMTPException, OSError) as e:
						log.warning(f"send to {out['To']} failed (attempt {attempt + 1}): {e}")
						smtp = None

		except Exception as e:
			log.exception(f"failed to handle email: {e}")

		finally:
			work_q.task_done()

	if smtp is not None:
		with contextlib.suppress(smtplib.SMTPException, OSError):
			smtp.quit()


def main():
	"""initialize mainloop"""

	threads = [threading.Thread(target=poll_inbox, name="poller")]
	threads += [threading.Thread(target=send_replies, name=f"worker-{i + 1}") for i in range(NUM_WORKERS)]

	for t in threads:
		t.start()

	log.info("bot running, press Ctrl+C to stop")

	try:
		while any(t.is_alive() for t in threads):
			time.sleep(1)

	except KeyboardInterrupt: # when we eventually deploy this will have to change but it's fine for now
		log.info("shutting down")
		stop_event.set()

	for t in threads:
		t.join()


if __name__ == "__main__":
	main()
