import smtplib
from email.message import EmailMessage

msg = EmailMessage()
msg["Subject"] = "Automated Python Report"
msg["From"] = "sender@example.com"
msg["To"] = "recipient@example.com"
msg.set_content("Hello! This email was generated and sent using Python.")

with smtplib.SMTP("localhost", 25) as server:
    server.starttls() # Uncomment and use if your server requires TLS encryption
    server.login("username", "password") # Uncomment if authentication is required
    server.send_message(msg)

print("Email sent successfully!")