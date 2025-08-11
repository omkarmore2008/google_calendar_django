import json
import uuid

import pytz
from django.conf import settings
from google.auth.transport.requests import AuthorizedSession
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build


def generate_redirect_uri(request):
    hostname = request.META.get("HTTP_HOST")
    request_scheme = request.scheme
    return f"{request_scheme}s://{hostname}/api/calendar-service/callback/"


# Format start_time and end_time to RFC3339 with offset
def format_rfc3339(dt):
    if dt is None:
        return None
    if (
        hasattr(dt, "tzinfo")
        and dt.tzinfo is not None
        and dt.tzinfo.utcoffset(dt) is not None
    ):
        return dt.isoformat()
    # If naive, assume UTC
    return dt.replace(tzinfo=pytz.UTC).isoformat()


def is_token_valid(google_config):
    try:
        if isinstance(google_config, str):
            google_config = json.loads(google_config)
        creds = generate_token(google_config)
        if creds:
            return True
    except Exception:
        return False
    else:
        return False


def generate_token(google_config):
    if not google_config:
        msg = "google_config must be provided"
        raise ValueError(msg)

    try:
        if isinstance(google_config, str):
            google_config = json.loads(google_config)
        creds = Credentials.from_authorized_user_info(
            google_config,
            scopes=settings.GOOGLE_SCOPES,
        )
        if creds:
            if creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    return creds
                except:
                    return None
            else:
                return creds
    except Exception as e:
        print(e)
        return None
    else:
        return None


def subscribe_to_space(space_name, topic_name, creds):
    session = AuthorizedSession(creds)
    body = {
        "targetResource": f"//meet.googleapis.com/{space_name}",
        "eventTypes": [
            "google.workspace.meet.conference.v2.started",
            "google.workspace.meet.conference.v2.ended",
            "google.workspace.meet.participant.v2.joined",
            "google.workspace.meet.participant.v2.left",
            "google.workspace.meet.recording.v2.fileGenerated",
            "google.workspace.meet.transcript.v2.fileGenerated",
        ],
        "payloadOptions": {
            "includeResource": False,
        },
        "notificationEndpoint": {
            "pubsubTopic": topic_name,
        },
        "ttl": "86400s",
    }
    return session.post(
        "https://workspaceevents.googleapis.com/v1/subscriptions",
        json=body,
    )


def create_event(
    google_config,
    session_data,
):
    """
    Create a Google Calendar event.

    Args:
        session_data: Dictionary containing event details
        user_email: Email of the user whose calendar to use
        user: User object whose calendar to use (alternative to user_email)
    """
    try:
        creds = generate_token(google_config)
        if creds:
            service = build("calendar", "v3", credentials=creds)

            start_time = format_rfc3339(session_data["start_time"])
            end_time = format_rfc3339(session_data["end_time"])
            # Make the request
            event = {
                "summary": session_data["name"],
                "start": {
                    "dateTime": start_time,
                    "timeZone": "UTC",
                },
                "end": {
                    "dateTime": end_time,
                    "timeZone": "UTC",
                },
                "attendees": [
                    {"email": attendee} for attendee in session_data["attendee"]
                ],
                "reminders": {
                    "useDefault": True,
                },
                "sendNotifications": True,
                "location": (
                    session_data["location"]
                    if session_data["location"]
                    else ""
                ),
            }

            if session_data["session_type"] == "VIRTUAL":
                event["conferenceData"] = {
                    "createRequest": {
                        "requestId": str(uuid.uuid4()),
                        "conferenceSolutionKey": {"type": "hangoutsMeet"},
                    },
                }
            # Insert the event
            event = (
                service.events()
                .insert(calendarId="primary", body=event, conferenceDataVersion=1)
                .execute()
            )
            return {"event": event}
    except Exception as e:
        print(e)
        return None


def revoke_user_token(user):
    try:
        google_config = user.google_auth_token
        if google_config:
            # Try to revoke the token with Google
            try:
                creds = generate_token(google_config)
                if creds is not None:
                    user.google_auth_token = creds.to_json()
                    user.save()
                    return True
            except Exception:
                import traceback

                traceback.print_exc()
                return False
    except Exception:
        import traceback

        traceback.print_exc()
        return False
    else:
        return False


def update_event(
    session_data,
    google_config,
    cancel=None,
):
    try:
        creds = generate_token(google_config)
        event_id = session_data["event_id"]
        if not event_id:
            msg = "event_id is required for updating an event"
            raise ValueError(msg)  # noqa: TRY301
        if creds:
            service = build("calendar", "v3", credentials=creds)
            if cancel is not None:
                service.events().delete(
                    calendarId="primary",
                    eventId=event_id,
                ).execute()
                return {"event": "deleted"}
            event = (
                service.events().get(calendarId="primary", eventId=event_id).execute()
            )
            if event:
                # Update the event with the new data
                event["summary"] = session_data["name"]
                event["start"] = {
                    "dateTime": format_rfc3339(session_data["start_time"]),
                    "timeZone": "UTC",
                }
                event["end"] = {
                    "dateTime": format_rfc3339(session_data["end_time"]),
                    "timeZone": "UTC",
                }
                attendees = [
                    {"email": attendee} for attendee in session_data["attendee"]
                ]
                event["attendees"] = attendees
                event["location"] = (
                    session_data["location"]
                    if session_data["location"]
                    else ""
                )
                if session_data["session_type"] == "VIRTUAL":
                    event["conferenceData"] = {
                        "createRequest": {
                            "requestId": str(uuid.uuid4()),
                            "conferenceSolutionKey": {"type": "hangoutsMeet"},
                        },
                    }
                return (
                    service.events()
                    .update(calendarId="primary", eventId=event_id, body=event)
                    .execute()
                )
            return None
    except:
        return None
    else:
        return None
