import smtplib
from email.mime.text import MIMEText

def test_mail_ssl(pwd, label):
    sender = "sujikiru2006@gmail.com"
    receiver = "sujikiru2006@gmail.com"
    subject = f"Test Mail SSL - {label}"
    body = "Test content"
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = receiver

    try:
        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(sender, pwd)
        server.sendmail(sender, receiver, msg.as_string())
        server.quit()
        print(f"[{label}] SSL SUCCESS")
        return True
    except Exception as e:
        print(f"[{label}] SSL FAILED: {e}")
        return False

print("Testing passwords with SSL...")
test_mail_ssl("sujith321", "USER_PASSWORD")
test_mail_ssl("uofs xgwc pgmv gsnk", "APP_PASSWORD")
