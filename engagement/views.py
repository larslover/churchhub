
from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import VisitorMessageForm


def submit_visitor_message(request):

    if request.method == "POST":
        form = VisitorMessageForm(request.POST)

        if form.is_valid():
            visitor_message = form.save(commit=False)
            visitor_message.is_approved = False
            visitor_message.save()

            messages.success(
                request,
                "Thank you! Your message has been submitted "
                "and will appear after approval."
            )

            return redirect("home")

    else:
        form = VisitorMessageForm()

    return render(
        request,
        "engagement/submit_message.html",
        {"form": form}
    )
