import json
import uuid
from pathlib import Path

SESSIONS_FOLDER = Path("sessions")
DEFAULT_TITLE = "New Chat"


def ensure_sessions_folder():
    """Create the sessions/ folder if it does not exist yet."""
    SESSIONS_FOLDER.mkdir(exist_ok=True)


def generate_session_id():
    """Create a unique ID for a new conversation, e.g. '3f2b0c1e-....'."""
    return str(uuid.uuid4())


def make_title(first_message, max_length=40):
    """Build a short title from the user's first message (no AI needed)."""
    title = first_message.strip().splitlines()[0] if first_message.strip() else ""
    if not title:
        return DEFAULT_TITLE
    if len(title) > max_length:
        title = title[:max_length].rstrip() + "..."
    return title


def get_session_path(session_id):
    """Return the file path where a conversation is stored."""
    return SESSIONS_FOLDER / f"{session_id}.json"


def save_session(session):
    """Write one conversation to its JSON file."""
    ensure_sessions_folder()
    file_path = get_session_path(session["session_id"])
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(session, file, ensure_ascii=False, indent=2)


def create_session():
    """Create a new empty conversation, save it, and return it."""
    session = {
        "session_id": generate_session_id(),
        "title": DEFAULT_TITLE,
        "messages": [],
    }
    save_session(session)
    return session


def read_session_file(file_path):
    """
    Read one conversation file.
    Returns the conversation (a dictionary), or None if the file is empty or invalid.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            session = json.load(file)
    except (json.JSONDecodeError, UnicodeDecodeError, OSError):
        return None

    # Check that the file has the shape we expect
    if not isinstance(session, dict):
        return None
    if "session_id" not in session or not isinstance(session.get("messages"), list):
        return None

    # Give a title to files that are missing one
    if not session.get("title"):
        session["title"] = DEFAULT_TITLE

    return session


def load_all_sessions():
    """
    Load every conversation from the sessions/ folder.

    Returns two things:
      - sessions: a list of conversations, most recently updated first
      - invalid_files: names of files that could not be read
    """
    ensure_sessions_folder()

    # Newest file first, so the chat you used last is at the top of the sidebar
    files = sorted(
        SESSIONS_FOLDER.glob("*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )

    sessions = []
    invalid_files = []
    for file_path in files:
        session = read_session_file(file_path)
        if session is None:
            invalid_files.append(file_path.name)
        else:
            sessions.append(session)

    return sessions, invalid_files