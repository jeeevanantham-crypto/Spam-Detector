
import unittest
from unittest.mock import MagicMock, patch
from alert_email import ParentAlertSystem

class TestParentAlertSystem(unittest.TestCase):
    def setUp(self):
        self.sender = "sujikiru2006@gmail.com"
        self.password = "password"
        
    def test_single_string_recipient(self):
        parent_email = "sujikiru2006@gmail.com"
        alert = ParentAlertSystem(self.sender, self.password, parent_email)
        
        with patch('smtplib.SMTP') as mock_smtp:
            instance = mock_smtp.return_value
            instance.__enter__.return_value = instance
            
            alert.send_alert("test message", {}, "TestChild")
            
            # Check if send_message was called
            self.assertTrue(instance.send_message.called)
            args, _ = instance.send_message.call_args
            msg = args[0]
            self.assertEqual(msg['To'], "parent@example.com")

    def test_comma_separated_string(self):
        parent_email = "parent1@example.com, parent2@example.com"
        alert = ParentAlertSystem(self.sender, self.password, parent_email)
        
        with patch('smtplib.SMTP') as mock_smtp:
            instance = mock_smtp.return_value
            instance.__enter__.return_value = instance
            
            alert.send_alert("test message", {}, "TestChild")
            
            self.assertTrue(instance.send_message.called)
            args, _ = instance.send_message.call_args
            msg = args[0]
            self.assertEqual(msg['To'], "parent1@example.com, parent2@example.com")

    def test_list_recipients(self):
        parent_email = ["parent1@example.com", "parent2@example.com"]
        alert = ParentAlertSystem(self.sender, self.password, parent_email)
        
        with patch('smtplib.SMTP') as mock_smtp:
            instance = mock_smtp.return_value
            instance.__enter__.return_value = instance
            
            alert.send_alert("test message", {}, "TestChild")
            
            self.assertTrue(instance.send_message.called)
            args, _ = instance.send_message.call_args
            msg = args[0]
            self.assertEqual(msg['To'], "parent1@example.com, parent2@example.com")

if __name__ == '__main__':
    unittest.main()
