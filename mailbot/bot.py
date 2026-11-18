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

from dotenv import load_dotenv
from email.message import EmailMessage
from email.utils import parseaddr
from email.parser import BytesParser
from email import policy

load_dotenv("mailbot/dotenv.env")

USERNAME = os.getenv("BOT_USERNAME")
PASSWORD = os.getenv("BOT_PASSWORD")
POLL_SECONDS = 30
NUM_WORKERS = 3
DRY_RUN = os.getenv("DRY_RUN") == "TRUE"
FILLER_TEXT = "EMAIL RECIEVED"

ATTACHMENT_FOLDER_PATH = "Data Extrapolation/files/attachments"
MAX_ATTACHMENTS : int = 7 # Possible for up to 6 syllabi and 1 transient form

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(threadName)s] %(message)s")
log = logging.getLogger(__name__)

inbound_queue = queue.Queue()
outbound_queue = queue.Queue()

stop_event = threading.Event()


def extract_attachments(msg) -> list[str] :
	attachments = []

	for attachment in msg.iter_attachments() : 
		if len(attachments) >= MAX_ATTACHMENTS : 
			raise Exception(f"Too many attachments supplied, maximum of {MAX_ATTACHMENTS} allowed")
		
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

		safe_filename = os.path.basename(filename.replace("\\", "/"))

		unique_filename = f"{uuid.uuid4().hex}_{safe_filename}"

		file_path = os.path.join(ATTACHMENT_FOLDER_PATH, unique_filename)

		with open(file_path, "wb") as f : 
			f.write(file_data)

		attachments.append(file_path)

	return attachments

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

			# make sure we don't read the same thing twice
			for msg_id in ids:
				_, msg_data = mail.fetch(msg_id, "(RFC822)")
				
				msg = BytesParser(policy=policy.default).parsebytes(msg_data[0][1])
				attachments = extract_attachments(msg)

				work_item = {
					"msg" : msg,
					"sender" : parseaddr(msg["From"])[1],
					"subject": msg.get("Subject", "(No Subject)"),
					"attachments" : attachments
				}
				inbound_queue.put(work_item)


				mail.store(msg_id, "+FLAGS", "\\Seen")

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

		sender = work_item["sender"]
		try:
			if not work_item or sender.lower() == (USERNAME or "").lower():
				continue

			reply = construct_message(sender, "Re: " + (work_item["subject"] or ""), work_item["content"], work_item["attachments"])

			if DRY_RUN:
				log.info(f"dry run: would reply to {sender}")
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

		except queue.Empty : 
			print("Outbound queue empty")

		finally:
			outbound_queue.task_done()
			for attachment in work_item["attachments"] : 
				try : 
					os.remove(attachment)
				except :
					print(f"Warning, could not delete temporary file : {attachment}")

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
