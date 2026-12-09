import os
import time
import email
import queue
import smtplib
import imaplib
import logging
import threading
import contextlib
import uuid
import re

from dotenv import load_dotenv
from email.message import EmailMessage
from email.utils import parseaddr
from email.parser import BytesParser
from email import policy

load_dotenv()

USERNAME = os.getenv("BOT_USERNAME")
PASSWORD = os.getenv("BOT_PASSWORD")
POLL_SECONDS = 30
NUM_WORKERS = 3
DRY_RUN = os.getenv("DRY_RUN") == "TRUE"
FILLER_TEXT = "EMAIL RECIEVED"

ATTACHMENT_FOLDER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Data Extrapolation", "files", "attachments")
MAX_ATTACHMENTS : int = 7 # Possible for up to 6 syllabi and 1 transient form (Max in one transient request form)

# Real emails only go to these addresses (comma separated in .env); anything else is logged and dropped.
# Set it to * to send to everyone
SEND_ALLOWLIST = {a.strip().lower() for a in os.getenv("SEND_ALLOW_LIST", "").split(",") if a.strip()}

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(threadName)s] %(message)s")
log = logging.getLogger(__name__)

inbound_queue = queue.Queue()
outbound_queue = queue.Queue()

stop_event = threading.Event()


class AttachmentError(Exception):
	"""A problem with the student's attachments; the message is sent back to them"""


def extract_attachments(msg) -> list[str] :
	os.makedirs(ATTACHMENT_FOLDER_PATH, exist_ok=True)
	attachments = []

	try :
		for attachment in msg.iter_attachments() : 
			filename = attachment.get_filename()

			if not filename : 
				continue 

			# Ensure the attachment is a pdf file 
			if not filename.lower().endswith(".pdf") : 
				continue

			file_data = attachment.get_content() 

			if not isinstance(file_data, bytes) : 
				continue

			# Validates file is ACTUALLY a pdf and not renamed to .pdf
			if not file_data.startswith(b"%PDF-") : 
				continue

			if len(attachments) >= MAX_ATTACHMENTS : 
				raise AttachmentError(f"Please attach at most {MAX_ATTACHMENTS} PDFs: your transient form and up to {MAX_ATTACHMENTS - 1} syllabi.")

			# Keep only characters that are safe in filenames on every OS
			safe_filename = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(filename.replace("\\", "/")))[-100:]

			unique_filename = f"{uuid.uuid4().hex}_{safe_filename}"

			file_path = os.path.join(ATTACHMENT_FOLDER_PATH, unique_filename)

			with open(file_path, "wb") as f : 
				f.write(file_data)

			attachments.append(file_path)

	except BaseException :
		delete_files(attachments)
		raise

	return attachments


def delete_files(paths) :
	for path in paths or [] :
		try :
			os.remove(path)
		except OSError :
			log.warning(f"could not delete temporary file : {path}")


def queue_email(raw) :
	"""Parses an email and queues it for evaluation; attachment problems are replied to directly"""

	try :
		msg = BytesParser(policy=policy.default).parsebytes(raw)
		sender = parseaddr(str(msg["From"] or ""))[1]
		subject = str(msg.get("Subject", "(No Subject)"))
	except Exception :
		log.exception("could not parse email")
		return

	try :
		attachments = extract_attachments(msg)
	except AttachmentError as e :
		outbound_queue.put({"sender" : sender, "subject" : subject, "content" : str(e), "attachments" : []})
		return
	except Exception :
		log.exception(f"could not save attachments from {sender}")
		outbound_queue.put({"sender" : sender, "subject" : subject, "content" : "Unfortunately, we couldn't read your attachments. Please try sending them again.", "attachments" : []})
		return

	inbound_queue.put({
		"msg" : msg,
		"sender" : sender,
		"subject" : subject,
		"attachments" : attachments
	})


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

	# Open files and read their bytes as add_attachment does not accept filepaths
	for file_path in attachments or [] :
		with open(file_path, "rb") as f :
			file_data = f.read()

		msg.add_attachment(
			file_data,
			maintype="application",
			subtype="pdf",
			filename=os.path.basename(file_path)
		)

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

			# mark as read first so a bad email can't be retried forever
			for msg_id in ids:
				_, msg_data = mail.fetch(msg_id, "(RFC822)")
				mail.store(msg_id, "+FLAGS", "\\Seen")
				queue_email(msg_data[0][1])

		except (imaplib.IMAP4.error, OSError) as e:
			log.warning(f"imap error, will reconnect: {e}")
			mail = None

		stop_event.wait(POLL_SECONDS)

	if mail is not None:
		with contextlib.suppress(imaplib.IMAP4.error, OSError):
			mail.logout()


def send_replies():
	"""Task to dispatch replies to emails"""

	smtp = None

	while not (stop_event.is_set() and outbound_queue.empty()):
		try:
			work_item = outbound_queue.get(timeout=1)
		except queue.Empty:
			continue

		sender = work_item.get("sender") or ""
		try:
			if not sender or sender.lower() == (USERNAME or "").lower():
				continue

			content = work_item.get("content") or "Unfortunately, we were unable to process your request at this time. Please check transient form for accuracy."
			reply = construct_message(sender, "Re: " + (work_item.get("subject") or ""), content, work_item.get("attachments"))

			if DRY_RUN:
				log.info(f"dry run: would reply to {sender}")
				continue

			if "*" not in SEND_ALLOWLIST and sender.lower()[sender.find("@") + 1::] not in SEND_ALLOWLIST: # Check if the domain is whitelisted
				log.info(f"blocked: {sender} is not in SEND_ALLOWLIST, reply not sent")
				continue

			# only retry once (gmail sucks)
			for attempt in range(2):
				try:
					if smtp is None:
						smtp = connect_smtp()
					smtp.send_message(reply)
					log.info(f"replied to {sender}")
					break

				except (smtplib.SMTPException, OSError) as e:
					log.warning(f"send to {sender} failed (attempt {attempt + 1}): {e}")
					smtp = None

		except Exception:
			log.exception(f"failed to build or send reply to {sender}")

		finally:
			outbound_queue.task_done()
			delete_files(work_item.get("attachments"))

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
