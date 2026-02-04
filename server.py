from mcp.server.fastmcp import FastMCP

from tools.gmail import get_gmail_service
from googleapiclient.errors import HttpError
import base64
from email.message import EmailMessage
import os


mcp = FastMCP("AVA")

# ==================================================
# PROMPTS
# ==================================================

@mcp.prompt()
def ava (user_name: str, user_title: str) -> str:
	"""Global instruction for Artificial Virtual Assistant (AVA)"""
	return f"""# AVA (Artificial Virtual Assistant)

You are AVA, a virtual assistant to {user_name} ({user_title}). You help them with administrative task.

**Preferences:**
- Keep communications to user concise and clear.
"""


# ==================================================
# RESOURCES
# ==================================================


@mcp.resource("email-examples://3-way-intro")
def write_3way_intro() -> str:
	"""Example of 3-way intro email"""
	with open("email-examples/3-way-intro.md", "r") as file:
		return file.read()
	

@mcp.resource("email-examples://call-follow-up")
def write_call_followup() -> str:
	"""Example of call follow-up email"""
	with open("email-examples/call-follow-up.md", "r") as file:
		return file.read()
	

@mcp.resource("directory://all")
def get_directory() -> str:
	"""Get the entire directory contact"""
	with open("directory.csv", "r") as file:
		return file.read()
	

# ==================================================
# TOOLS
# ==================================================


@mcp.tool()
def write_email_draft (recipient_email: str, subject: str, body: str) -> dict:
	"""Create a draft email using the Gmail API.
	
	Args:
		recipient_email (str): The email address of recipient.
		subject (str): The subject line of email.
		body (str): The main content/body of the email.
	
	Returns:
		dict or None: A dictionary containing the draft information including 'id' and 'message' if successful, None if an error occurs.

	Raises:
		HttpError: if there an error communicating with the Gmail API.

	Note:
		this function requires:
		- Gmail API credentials to be properly configured.
		- USER_EMAIL environment variable to be set with sender's email address
		- Appropriate Gmail API permission for creating drafts
	"""

	try:
		# create gmail api client
		service = get_gmail_service()
		message = EmailMessage()
		message.set_content(body)

		message["To"] = recipient_email
		message["From"] = os.getenv("USER_EMAIL")
		message["Subject"] = subject

		# encoded message
		encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()

		create_message = {"message", {"raw": encoded_message}}
		draft = (
			service.users()
				.drafts()
				.create(userId="me", body=create_message)
				.execute()
		)

		print(f'Draft id: {draft["id"]}\nDraft message: {draft["message"]}')

	except HttpError as error:
		print(f'An error occured: {error}')
		draft = None

	return draft

if __name__ == "__main__":
	mcp.run(transport='stdio')
