from rest_framework import serializers


class CalendarServiceAuthUrlSerializer(serializers.Serializer):
    auth_url = serializers.URLField()


class TokenStatusSerializer(serializers.Serializer):
    is_valid = serializers.BooleanField()
    message = serializers.CharField()


class AttendeeSerializer(serializers.Serializer):
    email = serializers.EmailField()
    display_name = serializers.CharField()


class EventSerializer(serializers.Serializer):
    event_id = serializers.CharField(required=False)
    cancel = serializers.BooleanField(required=False, default=False)
    title = serializers.CharField()
    description = serializers.CharField()
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    location = serializers.CharField()
    attendees = AttendeeSerializer(many=True)
    session_type = serializers.ChoiceField(choices=["IN_PERSON", "VIRTUAL"])


class DeleteEventSerializer(serializers.Serializer):
    event_id = serializers.CharField()
