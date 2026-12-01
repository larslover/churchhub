from django.shortcuts import render, get_object_or_404
from django.db.models import Q, Sum
from django.utils import timezone
from .models import DailyDevotion
from django.contrib import messages
from django.shortcuts import redirect

from engagement.forms import VisitorMessageForm
from engagement.models import VisitorMessage
from .models import (
    Topic,
    Series,
    Teaching,
    BibleBook,
    Church,
    ChurchUpdate,
    Baptism,
    Ellenbarrie,
    EllenbarrieUpdate,
)

from .models import Church
from django.views.generic import ListView
def series_list(request):

    series = (
        Series.objects
        .filter(teachings__is_published=True)
        .distinct()
        .order_by("title")
    )

    return render(
        request,
        "content/series_list.html",
        {
            "series": series,
        },
    )


def series_detail(request, slug):

    series = get_object_or_404(
        Series,
        slug=slug,
    )

    teachings = (
        series.teachings
        .filter(is_published=True)
        .order_by("series_order", "published_at")
    )

    return render(
        request,
        "content/series_detail.html",
        {
            "series": series,
            "teachings": teachings,
        },
    )
def contact(request):
    return render(
        request,
        "content/contact.html",
    )
from .models import Church
def church_detail(request, pk):
    church = get_object_or_404(
        Church,
        pk=pk,
        is_active=True,
    )

    return render(
        request,
        "content/church_detail.html",
        {
            "church": church,
        },
    )

def church_list(request):
    churches = Church.objects.filter(
        is_active=True
    )

    churches_count = churches.count()

    countries_count = churches.values(
        "country"
    ).distinct().count()

    total_members = churches.aggregate(
        total=Sum("member_count")
    )["total"] or 0

    average_membership = (
        round(total_members / churches_count, 1)
        if churches_count
        else 0
    )

    current_year = timezone.now().year

    total_baptisms = Baptism.objects.filter(
        church__is_active=True,
        date__year=current_year,
    ).aggregate(
        total=Sum("number_baptized")
    )["total"] or 0

    for church in churches:
        church.baptisms_this_year = (
            Baptism.objects.filter(
                church=church,
                date__year=current_year,
            ).aggregate(
                total=Sum("number_baptized")
            )["total"] or 0
        )

    latest_church = churches.order_by(
        "-created_at"
    ).first()

    return render(
        request,
        "content/church_list.html",
        {
            "churches": churches,
            "churches_count": churches_count,
            "countries_count": countries_count,
            "total_members": total_members,
            "average_membership": average_membership,
            "total_baptisms": total_baptisms,
            "current_year": current_year,
            "latest_church": latest_church,
        },
    )
def biblebook_list(request):

    old_testament = BibleBook.objects.filter(
        testament="OT"
    ).order_by("order")

    new_testament = BibleBook.objects.filter(
        testament="NT"
    ).order_by("order")

    return render(
        request,
        "content/biblebook_list.html",
        {
            "old_testament": old_testament,
            "new_testament": new_testament,
        },
    )
def biblebook_detail(request, pk):

    bible_book = get_object_or_404(BibleBook, pk=pk)

    teachings = bible_book.teachings.filter(
        is_published=True
    ).order_by("-published_at")

    return render(
        request,
        "content/biblebook_detail.html",
        {
            "bible_book": bible_book,
            "teachings": teachings,
        },
    )



def home(request):

    # VISITOR MESSAGE FORM
    if request.method == "POST":
        visitor_message_form = VisitorMessageForm(request.POST)

        if visitor_message_form.is_valid():
            visitor_message = visitor_message_form.save(commit=False)
            visitor_message.is_approved = False
            visitor_message.save()

            messages.success(
                request,
                "Thank you for your message! "
                "It will appear after approval."
            )

            return redirect("home")

    else:
        visitor_message_form = VisitorMessageForm()

    teachings = (
        Teaching.objects
        .filter(is_published=True)
        .order_by("-published_at")
    )

    churches = Church.objects.filter(
        is_active=True
    ).order_by("-id")

    # WHAT HAPPENED THIS MONTH
    today = timezone.localdate()

    church_updates = (
        ChurchUpdate.objects
        .filter(
            is_published=True,
            date__year=today.year,
            date__month=today.month,
        )
        .select_related("church")
        .order_by("-date")
    )

    # DAILY DEVOTION
    todays_devotion = DailyDevotion.objects.filter(
        is_published=True,
        devotion_date__lte=today
    ).order_by("-devotion_date").first()

    current_year = today.year

    # CHURCH STATISTICS
    churches_count = churches.count()

    countries_count = churches.values(
        "country"
    ).distinct().count()

    total_members = churches.aggregate(
        total=Sum("member_count")
    )["total"] or 0

    average_membership = (
        round(total_members / churches_count, 1)
        if churches_count
        else 0
    )

    total_baptisms = Baptism.objects.filter(
        church__is_active=True,
        date__year=current_year,
    ).aggregate(
        total=Sum("number_baptized")
    )["total"] or 0

    # APPROVED VISITOR MESSAGES
    visitor_messages = VisitorMessage.objects.filter(
        is_approved=True
    ).order_by("-created_at")[:5]

    context = {

        # Daily devotion
        "todays_devotion": todays_devotion,

        # Latest items
        "latest_teaching": teachings.first(),
        "latest_church": churches.first(),

        # Monthly updates
        "latest_updates": church_updates[:6],
        "current_month": today,

        # Recent items
        "teachings": teachings[:5],
        "churches": churches[:5],

        # Visitor engagement
        "visitor_messages": visitor_messages,
        "visitor_message_form": visitor_message_form,

        # Lists
        "topics": Topic.objects.all(),

        # Statistics
        "teachings_count": teachings.count(),
        "topics_count": Topic.objects.count(),
        "churches_count": churches_count,
        "countries_count": countries_count,
        "total_members": total_members,
        "average_membership": average_membership,
        "total_baptisms": total_baptisms,
        "current_year": current_year,
        "series_count": Series.objects.count(),
    }

    return render(
        request,
        "content/home.html",
        context,
    )

def topic_list(request):
    topics = Topic.objects.all()

    return render(
        request,
        "content/topic_list.html",
        {
            "topics": topics
        }
    )
from .models import Teaching
def teaching_list(request):

    q = request.GET.get("q", "").strip()

    teachings = Teaching.objects.filter(
        is_published=True,
        bible_book__isnull=True,
    ).order_by("title")

    if q:
        teachings = teachings.filter(
            Q(title__icontains=q) |
            Q(summary__icontains=q) |
            Q(content__icontains=q)
        )

    return render(request, "content/teaching_list.html", {
        "teachings": teachings,
        "q": q,
    })


def topic_detail(request, pk):
    topic = get_object_or_404(Topic, pk=pk)

    teachings = topic.teachings.filter(
        is_published=True
    ).order_by("-published_at")

    return render(request, "content/topic_detail.html", {
        "topic": topic,
        "teachings": teachings,
    })

def teaching_detail(request, pk):
    teaching = get_object_or_404(Teaching, pk=pk)
    return render(request, "content/teaching_detail.html", {
        "teaching": teaching
    })

def series_list(request):
    series = Series.objects.all()

    return render(
        request,
        "content/series_list.html",
        {
            "series": series
        }
    )

from django.shortcuts import render, get_object_or_404

from .models import (
    EllenbarrieUpdate,
)


# =====================================================
# ELLENBARRIE
# =====================================================

def ellenbarrie(request):
    ellenbarrie = Ellenbarrie.objects.first()

    updates = EllenbarrieUpdate.objects.filter(
        is_published=True
    )

    featured_update = updates.filter(
        is_featured=True
    ).first()

    return render(
        request,
        "content/ellenbarrie.html",
        {
            "ellenbarrie": ellenbarrie,
            "updates": updates,
            "featured_update": featured_update,
        }
    )

def ellenbarrie_detail(request, pk):
    update = get_object_or_404(
        EllenbarrieUpdate,
        pk=pk,
        is_published=True
    )

    return render(
        request,
        "content/ellenbarrie_detail.html",
        {
            "update": update,
        }
    )

# =========================
# DAILY DEVOTIONS
# =========================

def devotion_list(request):

    devotions = DailyDevotion.objects.filter(
        is_published=True,
        devotion_date__lte=timezone.localdate()
    ).order_by("-devotion_date")

    return render(
        request,
        "content/devotion_list.html",
        {
            "devotions": devotions,
        }
    )

def devotion_detail(request, slug):
    devotion = get_object_or_404(
        DailyDevotion,
        slug=slug,
        is_published=True,
        devotion_date__lte=timezone.localdate()
    )

    share_url = request.build_absolute_uri()

    context = {
        "devotion": devotion,
        "share_url": share_url,
        "share_text": f"{devotion.title}\n\nRead this daily devotion:\n{share_url}",
    }

    return render(
        request,
        "content/devotion_detail.html",
        context
    )