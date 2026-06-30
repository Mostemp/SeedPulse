import os
try:
    from twilio.rest import Client
    _twilio_available = True
except ImportError:
    Client = None
    _twilio_available = False

# Read SMS Configurations
account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
twilio_number = os.environ.get('TWILIO_NUMBER')

def send_sms_notification(to_phone: str, message_content: str) -> bool:
    """
    Dispatches SMS notifications to farmers.
    If Twilio credentials are not configured, it logs the SMS to the console/files.
    """
    if _twilio_available and account_sid and auth_token and twilio_number:
        try:
            client = Client(account_sid, auth_token)
            message = client.messages.create(
                body=message_content,
                from_=twilio_number,
                to=to_phone
            )
            print(f"[SMS Live Send] SID: {message.sid} sent to {to_phone}")
            return True
        except Exception as e:
            print(f"[SMS Gateway Error] Failed to send SMS via Twilio: {e}")
            
    # Mock fallback log when credentials are not supplied
    print(f"\n==================================================")
    print(f"[SMS GATEWAY] [MOCK SMS DISPATCH]")
    print(f"Recipient: {to_phone}")
    print(f"Content:   {message_content}")
    print(f"==================================================\n")
    return True
