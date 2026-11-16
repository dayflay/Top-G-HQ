import os
import time
import email
import queue
import smtplib
import imaplib
import logging
import threading
import contextlib

#from dotenv import load_dotenv
from email.message import EmailMessage
from email.utils import parseaddr

#load_dotenv()

USERNAME = os.getenv("BOT_USERNAME")
PASSWORD = os.getenv("BOT_PASSWORD")
POLL_SECONDS = 30
NUM_WORKERS = 3
DRY_RUN = os.getenv("DRY_RUN") == "TRUE"
FILLER_TEXT = "EMAIL RECIEVED"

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
				work_q.put(email.message_from_bytes(msg_data[0][1]))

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

	while not (stop_event.is_set() and work_q.empty()):
		try:
			incoming = work_q.get(timeout=1)
		except queue.Empty:
			continue

		try:
			sender = parseaddr(incoming["From"])[1]
			if not sender or sender.lower() == (USERNAME or "").lower():
				continue

			reply = construct_message(sender, "Re: " + (incoming["Subject"] or ""), FILLER_TEXT)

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
