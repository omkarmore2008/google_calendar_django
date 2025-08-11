from django.conf import settings
from rest_framework.routers import DefaultRouter
from rest_framework.routers import SimpleRouter

from google_calendar_django.users.api.views import CalendarServiceViewset

router = DefaultRouter() if settings.DEBUG else SimpleRouter()

router.register("calendar-service", CalendarServiceViewset, basename="calendar-service")

urlpatterns = router.urls
