# 📱 Free SMS Alert Setup Guide

Your system uses **Email-to-SMS Gateways** to send free alerts. This requires a Gmail account with an **App Password**.

## 1. Get a Gmail App Password
(Regular passwords won't work!)

1.  Go to [Google Account Security](https://myaccount.google.com/security).
2.  Enable **2-Step Verification** if not already on.
3.  Search for **"App passwords"** in the search bar at the top (or look under 2-Step Verification).
4.  Create a new app password:
    - **App**: "Mail"
    - **Device**: "Other (Custom name)" → Name it "Spam Detector"
5.  Copy the **16-character password** (e.g., `abcd efgh ijkl mnop`).

## 2. Configure the System

You have two options:

### Option A: Let me configure it for you
Reply with:
- **Email**: `sujikiru2006@gmail.com`
- **App Password**: `uofs xgwc pgmv gsnk`
- **Phone**: `9025297394`
- **Carrier**: `verizon` (or att, tmobile, sprint, etc.)

### Option B: Edit manually
Open `config.json` and update these fields:
```json
"email": {
    "sender_email": "sujikiru2006@gmail.com",
    "sender_password": "uofs xgwc pgmv gsnk",
    ...
},
"parents": [
    {
        "phone": "9025297394",
        "carrier": "verizon",
        "alert_preferences": { 
            "email": true,
            "sms": true   <-- Set this to true!
        }
    }
]
```
