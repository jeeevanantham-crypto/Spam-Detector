import smtplib
from email.mime.text import MIMEText

def test_mail(pwd, label):
    sender = "sujikiru2006@gmail.com"
    receiver = "sujikiru2006@gmail.com"
    subject = f"Test Mail - {label}"
    body = "Test content"
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = receiver

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender, pwd)
        server.sendmail(sender, receiver, msg.as_string())
        server.quit()
        print(f"[{label}] SUCCESS")
        return True
    except Exception as e:
        print(f"[{label}] FAILED: {e}")
        return False

print("Testing passwords...")
test_mail("sujith321", "USER_PASSWORD")
test_mail("uofs xgwc pgmv gsnk", "APP_PASSWORD")
