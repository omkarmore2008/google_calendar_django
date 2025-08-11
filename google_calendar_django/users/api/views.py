import base64
import json

import google_auth_oauthlib.flow
from django.conf import settings
from django.shortcuts import redirect
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from google_calendar_django.users.api.serializers import (
    CalendarServiceAuthUrlSerializer,
)
from google_calendar_django.users.api.serializers import DeleteEventSerializer
from google_calendar_django.users.api.serializers import EventSerializer
from google_calendar_django.users.api.serializers import TokenStatusSerializer
from google_calendar_django.users.models import User
from google_calendar_django.utils.calendar_event_utility import create_event
from google_calendar_django.utils.calendar_event_utility import generate_redirect_uri
from google_calendar_django.utils.calendar_event_utility import is_token_valid
from google_calendar_django.utils.calendar_event_utility import update_event


class CalendarServiceViewset(viewsets.ViewSet):

    @extend_schema(
        responses={200: CalendarServiceAuthUrlSerializer},
    )
    @action(
        detail=False,
        methods=["post"],
        url_path="auth_url",
        permission_classes=[IsAuthenticated],
    )
    def post(self, request, *args, **kwargs):
        try:
            redirect_uri = generate_redirect_uri(request=request)
            user_info = {"user_id": request.user.id}
            redirect_url = request.headers.get("origin")
            user_info["redirect_url"] = redirect_url
            serialized_data = json.dumps(user_info).encode("utf-8")
            encoded_string = base64.b64encode(serialized_data).decode("utf-8")
            flow = google_auth_oauthlib.flow.Flow.from_client_config(
                settings.GCP_CONFIG,
                scopes=settings.GOOGLE_SCOPES,
                state=encoded_string,
                redirect_uri=redirect_uri,
            )
            authorization_url, _ = flow.authorization_url(
                access_type="offline",
                include_granted_scopes="true",
                login_hint=request.user.email,
                prompt="consent",
            )
            return Response({"auth_url": authorization_url}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(
        detail=False,
        methods=["get"],
        url_path="callback",
        permission_classes=[AllowAny],
    )
    def get(self, request, *args, **kwargs):
        try:
            redirect_uri = generate_redirect_uri(request=request)
            auth_code = request.GET.get("code")
            state = request.query_params.get("state")
            decoded_bytes = base64.b64decode(state)
            user_info = json.loads(decoded_bytes.decode("utf-8"))
            redirect_url = user_info.get("redirect_url")
            flow = google_auth_oauthlib.flow.Flow.from_client_config(
                settings.GCP_CONFIG,
                settings.GOOGLE_SCOPES,
                redirect_uri=redirect_uri,
            )
            flow.fetch_token(code=auth_code)
            credentials = flow.credentials
            user = User.objects.get(id=user_info.get("user_id"))
            user.google_auth_token = json.loads(credentials.to_json())
            user.save()
            return redirect(f"{redirect_url}")
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(responses=TokenStatusSerializer)
    @action(
        detail=False,
        methods=["get"],
        url_path="token-status",
        permission_classes=[IsAuthenticated],
    )
    def token_status(self, request, *args, **kwargs):
        """Check the status of the current user's Google Calendar token."""
        try:
            is_valid = is_token_valid(request.user.google_auth_token)

            if not is_valid:
                return Response(
                    {
                        "is_valid": False,
                        "message": "Token is invalid or expired",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            return Response(
                {"is_valid": True, "message": "Token is valid"},
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(request=EventSerializer)
    @action(
        detail=False,
        methods=["post"],
        url_path="create-event",
        permission_classes=[IsAuthenticated],
    )
    def create_event(self, request, *args, **kwargs):
        try:
            session_data = request.data
            serializer = EventSerializer(data=session_data)
            serializer.is_valid(raise_exception=True)
            google_config = request.user.google_auth_token
            event_data = create_event(serializer.data, google_config)
            return Response(event_data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(request=EventSerializer)
    @action(
        detail=False,
        methods=["put"],
        url_path="update-event",
        permission_classes=[IsAuthenticated],
    )
    def update_event(self, request, *args, **kwargs):
        try:
            session_data = request.data
            serializer = EventSerializer(data=session_data)
            serializer.is_valid(raise_exception=True)
            google_config = request.user.google_auth_token
            event_data = update_event(
                serializer.data, google_config, cancel=serializer.data.get("cancel"),
            )
            return Response(event_data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
