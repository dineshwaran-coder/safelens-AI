"""
Alert Manager for SafeLens

Handles various alert mechanisms like email, webhooks (for SMS), and sound.
"""

import smtplib
import requests
import logging
import json
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from twilio.rest import Client
from config import EMAIL_CONFIG, WEBHOOK_CONFIG, SMS_CONFIG

class AlertManager:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.recipients_file = 'recipients.json'

        # Email Configuration
        self.email_enabled = EMAIL_CONFIG.get('enabled', False)
        self.smtp_server = EMAIL_CONFIG.get('smtp_server')
        self.smtp_port = EMAIL_CONFIG.get('smtp_port')
        self.smtp_username = EMAIL_CONFIG.get('smtp_username')
        self.smtp_password = EMAIL_CONFIG.get('smtp_password')
        self.sender_email = EMAIL_CONFIG.get('sender_email')
        self.receiver_email = EMAIL_CONFIG.get('receiver_email')

        # Webhook Configuration
        self.webhook_enabled = WEBHOOK_CONFIG.get('enabled', False)
        self.webhook_url = WEBHOOK_CONFIG.get('url')

        # Twilio SMS Configuration
        self.sms_enabled = SMS_CONFIG.get('enabled', False)
        if self.sms_enabled:
            try:
                self.twilio_client = Client(SMS_CONFIG['twilio_account_sid'], SMS_CONFIG['twilio_auth_token'])
                self.twilio_phone_number = SMS_CONFIG['twilio_phone_number']
                self.load_recipients()
            except Exception as e:
                self.logger.error(f"Failed to initialize Twilio client: {e}")
                self.sms_enabled = False

    def send_alert(self, alert_type, **kwargs):
        """Sends an alert based on the specified type."""
        if alert_type == 'email' and self.email_enabled:
            self._send_email_alert(kwargs.get('subject'), kwargs.get('body'))
        elif alert_type == 'webhook' and self.webhook_enabled:
            self._send_webhook_alert(kwargs.get('payload'))
        elif alert_type == 'sms' and self.sms_enabled:
            self._send_sms_alert(kwargs.get('body'))
        elif alert_type not in ['email', 'webhook', 'sms']:
            self.logger.warning(f"Unknown or disabled alert type: {alert_type}")

    def _send_email_alert(self, subject, body):
        """Sends an email alert."""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = self.receiver_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))

            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            server.send_message(msg)
            server.quit()
            self.logger.info("Email alert sent successfully.")
        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")

    def _send_sms_alert(self, body):
        """Send an SMS alert to all registered recipients via Twilio."""
        if not self.sms_enabled or not body:
            return

        for recipient in self.recipient_phone_numbers:
            try:
                message = self.twilio_client.messages.create(
                    body=body,
                    from_=self.twilio_phone_number,
                    to=recipient
                )
                self.logger.info(f"SMS sent to {recipient} (SID: {message.sid})")
            except Exception as e:
                self.logger.error(f"Failed to send SMS to {recipient}: {e}")

    def _send_webhook_alert(self, payload):
        """Sends a POST request to a configured webhook URL."""
        try:
            response = requests.post(self.webhook_url, json=payload)
            response.raise_for_status()  # Raise an exception for bad status codes
            self.logger.info("Webhook alert sent successfully.")
        except Exception as e:
            self.logger.error(f"Failed to send webhook: {e}")

    def load_recipients(self):
        """Load recipient phone numbers from the JSON file."""
        try:
            if os.path.exists(self.recipients_file):
                with open(self.recipients_file, 'r') as f:
                    data = json.load(f)
                    self.recipient_phone_numbers = data.get('phone_numbers', [])
            else:
                self.recipient_phone_numbers = []
                self.save_recipients()
        except Exception as e:
            self.logger.error(f"Error loading recipients file: {e}")
            self.recipient_phone_numbers = []

    def save_recipients(self):
        """Save the current list of recipients to the JSON file."""
        try:
            with open(self.recipients_file, 'w') as f:
                json.dump({'phone_numbers': self.recipient_phone_numbers}, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving recipients file: {e}")

    def add_recipient(self, phone_number):
        """Add a new phone number to the recipients list."""
        if phone_number and phone_number not in self.recipient_phone_numbers:
            self.recipient_phone_numbers.append(phone_number)
            self.save_recipients()
            self.logger.info(f"Added new recipient: {phone_number}")
            return True
        return False

    def remove_recipient(self, phone_number):
        """Remove a phone number from the recipients list."""
        if phone_number in self.recipient_phone_numbers:
            self.recipient_phone_numbers.remove(phone_number)
            self.save_recipients()
            self.logger.info(f"Removed recipient: {phone_number}")
            return True
        return False
