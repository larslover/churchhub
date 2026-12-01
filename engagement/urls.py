
from django.urls import path
from . import views

app_name = "engagement"

urlpatterns = [
    path(
        "submit-message/",
        views.submit_visitor_message,
        name="submit_visitor_message"
    ),

]
