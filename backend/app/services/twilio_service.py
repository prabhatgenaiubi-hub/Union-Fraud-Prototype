from twilio.rest import Client

from app.core.config import settings


def get_twilio_client() -> Client:
    """Get authenticated Twilio client"""
    return Client(settings.twilio_account_sid, settings.twilio_auth_token)


def send_sms(phone_number: str, message: str) -> dict:
    """
    Send SMS via Twilio
    
    Args:
        phone_number: Customer phone number (E.164 format, e.g., "+919876543210")
        message: SMS content
    
    Returns:
        dict with status and message SID
    """
    if not settings.twilio_account_sid or not settings.twilio_auth_token:
        return {
            "status": "error",
            "message": "Twilio credentials not configured",
            "sid": None,
        }
    
    try:
        client = get_twilio_client()
        msg = client.messages.create(
            body=message,
            from_=settings.twilio_phone_number,
            to=phone_number,
        )
        return {
            "status": "success",
            "message": "SMS sent successfully",
            "sid": msg.sid,
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to send SMS: {str(e)}",
            "sid": None,
        }


def send_whatsapp(phone_number: str, message: str) -> dict:
    """
    Send WhatsApp message via Twilio
    
    Args:
        phone_number: Customer phone number (E.164 format, e.g., "+919876543210")
        message: WhatsApp message content
    
    Returns:
        dict with status and message SID
    """
    if not settings.twilio_account_sid or not settings.twilio_auth_token:
        return {
            "status": "error",
            "message": "Twilio credentials not configured",
            "sid": None,
        }
    
    try:
        client = get_twilio_client()
        msg = client.messages.create(
            body=message,
            from_=f"whatsapp:{settings.twilio_whatsapp_number}",
            to=f"whatsapp:{phone_number}",
        )
        return {
            "status": "success",
            "message": "WhatsApp message sent successfully",
            "sid": msg.sid,
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to send WhatsApp message: {str(e)}",
            "sid": None,
        }


def send_customer_verification_sms(phone_number: str, message: str) -> dict:
    """Send verification SMS to customer"""
    return send_sms(phone_number, message)


def send_customer_verification_whatsapp(phone_number: str, message: str) -> dict:
    """Send verification WhatsApp to customer"""
    return send_whatsapp(phone_number, message)
