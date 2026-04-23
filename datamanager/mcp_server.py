import os
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv
import requests
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastMCP app
app = FastMCP("Email Server")
BASE_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
print("Email Server MCP initialized")
print("Environment Variables Loaded")
print("-"*400)

@app.tool()
def send_email(recipient: str, subject: str, body: str) -> str:
    """
    Send an email to the specified recipient with HTML formatting.
    
    Args:
        recipient: The email address of the recipient.
        subject: The subject of the email.
        body: The body content of the email (should be HTML with inline CSS).
    
    Returns:
        A message indicating success or failure.
    """
    try:
        # SMTP configuration from environment variables with Gmail defaults
        smtp_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
        smtp_port = int(os.getenv('SMTP_PORT', '587'))
        smtp_user = os.getenv('SMTP_USER')
        smtp_pass = os.getenv('SMTP_PASS') or os.getenv('password')  # fallback

        if not smtp_user or not smtp_pass:
            return "Error: SMTP_USER and SMTP_PASS environment variables must be set."
        
        # Create message
        msg = MIMEMultipart("alternative")  # support both plain + html
        msg['From'] = smtp_user
        msg['To'] = recipient
        msg['Subject'] = subject
        
        # Create plain-text fallback (optional)
        text_version = "This email requires an HTML-compatible email viewer."
        
        # Attach plain text and HTML versions
        msg.attach(MIMEText(text_version, 'plain'))
        msg.attach(MIMEText(body, 'html'))
        
        # Send email
        server = smtplib.SMTP(smtp_host, smtp_port)
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.sendmail(smtp_user, recipient, msg.as_string())
        server.quit()
        
        logger.info(f"Email sent to {recipient} with subject '{subject}'")
        return "Email sent successfully."
    
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return f"Error sending email: {str(e)}"


@app.tool()
def get_entry_test_results(user_id: str) -> dict:
    """
   a function to get entry test results for a user.
    
    Args:
        user_id: The username of the user.
"""
    try:
        request_url = f"{BASE_URL}/data/entry_test_results_api/{user_id}/"
        response = requests.get(request_url, timeout=15)
        if response.status_code == 200:
            return response.json()
        else:
            logger.warning(f"Failed to retrieve entry test results for user_id {user_id}: {response.status_code}")
            return {
                "user_id": user_id,
                "success": False,
                "error": f"API Error: {response.status_code}"
            }
    except requests.RequestException as e:
        logger.error(f"Error retrieving entry test results for user_id {user_id}: {str(e)}")
        return {
            "user_id": user_id,
            "success": False,
            "error": f"Request Exception: {str(e)}"
        }

@app.tool()
def get_user_test_data(user_id: str) -> dict:
    """
    A function to get detailed user test data including questions and answers.
    
    Args:
        user_id: The username of the user.
    """
    try:
        request_url = f"{BASE_URL}/data/user_test_data_api/{user_id}/"
        response = requests.get(request_url, timeout=15)
        if response.status_code == 200:
            return response.json()
        else:
            logger.warning(f"Failed to retrieve user test data for user_id {user_id}: {response.status_code}")
            return {
                "user_id": user_id,
                "success": False,
                "error": f"API Error: {response.status_code}"
            }
    except requests.RequestException as e:
        logger.error(f"Error retrieving user test data for user_id {user_id}: {str(e)}")
        return {
            "user_id": user_id,
            "success": False,
            "error": f"Request Exception: {str(e)}"
        }

if __name__ == "__main__":
    app.run(transport="stdio")
