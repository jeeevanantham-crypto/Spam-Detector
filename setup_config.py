"""
Configuration Wizard
Interactive setup script for Child Mobile Safety System
"""

import os
import json
import getpass
from config import Config, EMAIL_TO_SMS_GATEWAYS

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    print("="*70)
    print("CHILD MOBILE SAFETY SYSTEM - CONFIGURATION WIZARD")
    print("="*70)

def setup_email():
    print("\n[EMAIL] CONFIGURATION")
    print("-" * 70)
    print("To send alerts, you need a Gmail account with an App Password.")
    print("If you don't have one, visit: https://myaccount.google.com/apppasswords")
    
    sender_email = input("\nEnter Sender Email (Gmail): ").strip()
    sender_password = getpass.getpass("Enter App Password: ").strip()
    
    return sender_email, sender_password

def setup_parent():
    print("\n[PARENT] PARENT CONTACT SETUP")
    print("-" * 70)
    
    name = input("Parent Name: ").strip()
    email = input("Parent Email: ").strip()
    
    setup_sms = input("\nEnable SMS Alerts? (y/n): ").lower().startswith('y')
    phone = ""
    carrier = ""
    
    if setup_sms:
        print("\nSupported Carriers for Free SMS:")
        careers_list = list(EMAIL_TO_SMS_GATEWAYS.keys())
        for i, c in enumerate(careers_list, 1):
            print(f"{i}. {c.capitalize()}")
            
        print("\nEnter phone number (10 digits only, e.g., 1234567890)")
        phone = input("Phone Number: ").strip()
        
        while True:
            carrier_input = input("Carrier Name (e.g., verizon): ").lower().strip()
            if carrier_input in EMAIL_TO_SMS_GATEWAYS:
                carrier = carrier_input
                break
            print("❌ Invalid carrier. Please try again.")
    
    return {
        "name": name,
        "email": email,
        "phone": phone,
        "carrier": carrier,
        "alert_preferences": {
            "email": True,
            "sms": setup_sms,
            "min_severity": "medium"
        }
    }

def main():
    clear_screen()
    print_header()
    
    config = Config()
    current_config = config.config
    
    print("\nThis wizard will help you set up:")
    print("1. Email Alerts")
    print("2. SMS Notifications (Free!)")
    print("3. Parent Contacts")
    print("\nPress Enter to start...")
    input()
    
    # 1. Email Setup
    sender_email, sender_password = setup_email()
    
    # 2. Parent Setup
    parents = []
    while True:
        parents.append(setup_parent())
        if input("\nAdd another parent? (y/n): ").lower() != 'y':
            break
    
    # 3. Save Configuration
    current_config['email']['sender_email'] = sender_email
    current_config['email']['sender_password'] = sender_password
    current_config['parents'] = parents
    
    # Save
    config.save_config(current_config)
    
    print("\n" + "="*70)
    print("[OK] CONFIGURATION SAVED SUCCESSFULLY!")
    print("="*70)
    print(f"\nSettings saved to: {config.config_file}")
    
    print("\n[NEXT] NEXT STEPS:")
    print("1. Run the server: python app.py")
    print("2. Open dashboard: http://127.0.0.1:5000/dashboard")
    print("\nPress Enter to exit.")
    input()

if __name__ == "__main__":
    main()
