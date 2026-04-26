from django.shortcuts import render,redirect,get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login,logout, get_user_model
from .forms import EventForm,EventCategoryForm,CustomUserCreationForm
from .models import StaffRequest,Event,EventCategory,Booking,SearchHistory,Notification
from django.contrib import messages
from django.utils.timezone import localtime, now
from datetime import date, datetime, time as dt_time
from django.db.models import Q
from django.utils.http import url_has_allowed_host_and_scheme
from calendar import monthrange
from django.utils.timezone import now
from django.shortcuts import render
from .models import Event
from datetime import date
from django.contrib.auth.views import PasswordChangeView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
import calendar
from django.core.paginator import Paginator
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum


from django.contrib.auth.decorators import login_required
from django.db.models import Sum


from django.shortcuts import render
from django.db.models import Sum, Count
from django.utils import timezone
from django.shortcuts import render
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from .models import Event, Booking, StaffRequest
from django.db.models import Q


from django.shortcuts import render, get_object_or_404
from django.utils.timezone import now
from django.db import transaction
import random

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import UserProfileForm
from django.db.models import Sum, Count
from django.utils.timezone import now, timedelta
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.shortcuts import redirect, render
# Create your views here.


from django.contrib.auth import login
def user_register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('app_1:user_dashboard')

        for field, errors in form.errors.items():
            label = "Form" if field == "__all__" else field.replace("_", " ").title()
            for err in errors:
                messages.error(request, f"{label}: {err}")

        request.session["open_auth_signup_modal"] = True
        return redirect("app_1:user_dashboard")

    return redirect("app_1:user_dashboard")

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_superuser:
                return redirect("app_1:admin_dashboard")
            elif user.is_staff:
                return redirect("app_1:staff_dashboard")
            else:
                return redirect("app_1:user_dashboard")
        else:
            messages.error(request, "Invalid Username or Password")
            request.session["open_auth_login_modal"] = True
            return redirect('app_1:user_dashboard')

    return redirect('app_1:user_dashboard')

def logout_view(request):
    logout(request)
    return redirect('app_1:user_dashboard')





def admin_dashboard(request):
    now = timezone.now()
    period = request.GET.get("period", "week")

    if period == "week":
        start_date = now - timedelta(days=7)
        prev_start_date = start_date - timedelta(days=7)
        label = "Last 7 Days"
        previous_label = "Previous 7 Days"
    elif period == "month":
        start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        prev_month_end = start_date - timedelta(days=1)
        prev_start_date = prev_month_end.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        label = "This Month"
        previous_label = "Last Month"
    elif period == "year":
        start_date = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        prev_start_date = start_date.replace(year=start_date.year - 1)
        label = "This Year"
        previous_label = "Last Year"
    else:
        start_date = now - timedelta(days=7)
        prev_start_date = start_date - timedelta(days=7)
        label = "Last 7 Days"
        previous_label = "Previous 7 Days"

    User = get_user_model()

    new_users_current = User.objects.filter(
        date_joined__gte=start_date,
        date_joined__lt=now,
        is_superuser=False
    ).count()
    new_users_previous = User.objects.filter(
        date_joined__gte=prev_start_date,
        date_joined__lt=start_date,
        is_superuser=False
    ).count()

    # Event model has no created timestamp; use event date as a lightweight activity metric.
    events_scheduled_current = Event.objects.filter(
        date__gte=start_date.date(),
        date__lt=now.date()
    ).count()
    events_scheduled_previous = Event.objects.filter(
        date__gte=prev_start_date.date(),
        date__lt=start_date.date()
    ).count()

    registrations_current = Booking.objects.filter(
        created_at__gte=start_date,
        created_at__lt=now
    ).count()
    registrations_previous = Booking.objects.filter(
        created_at__gte=prev_start_date,
        created_at__lt=start_date
    ).count()

    total_events = Event.objects.count()
    upcoming_count = Event.objects.filter(date__gte=now.date()).count()
    completed_count = Event.objects.filter(date__lt=now.date()).count()

    recent_sales_list = Booking.objects.select_related('user', 'event').order_by('-created_at')[:3]
    upcoming_events = Event.objects.filter(date__gte=now.date()).order_by('date')[:4]
    pending_requests = StaffRequest.objects.filter(status='pending').select_related('user')[:4]

    for req in pending_requests:
        latest_event = Event.objects.filter(organizer=req.user).order_by('-id').first()
        req.latest_event_name = latest_event.title if latest_event else "New Host"

    context = {
        'new_users_current': new_users_current,
        'new_users_previous': new_users_previous,
        'events_scheduled_current': events_scheduled_current,
        'events_scheduled_previous': events_scheduled_previous,
        'registrations_current': registrations_current,
        'registrations_previous': registrations_previous,
        'period': period,
        'label': label,
        'previous_label': previous_label,
        'total_events': total_events,
        'upcoming_count': upcoming_count,
        'completed_count': completed_count,
        'recent_sales': recent_sales_list,
        'upcoming_events': upcoming_events,
        'requests': pending_requests,
    }
    return render(request, 'admin_dashboard.html', context)






def request_staff_role(request):
    if request.method == "POST" and request.user.is_authenticated:

        staff_req, created = StaffRequest.objects.get_or_create(
            user=request.user
        )

        if not created:
            return HttpResponse(
                "You already requested. Waiting for admin approval."
            )

        return HttpResponse(
            "Request submitted! Waiting for admin approval."
        )

    return redirect("app_1:user_dashboard")





def add_event(request):
    next_url = request.POST.get("next") or request.GET.get("next")

    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            start_date = form.cleaned_data['date']
            end_date = form.cleaned_data.get('end_date') or start_date
            start_time = form.cleaned_data['start_time']
            end_time = form.cleaned_data['end_time']

            start_datetime = datetime.combine(start_date, start_time)
            end_datetime = datetime.combine(end_date, end_time)

            if start_datetime < datetime.now():
                messages.error(request, 'Event date and start time cannot be in the past!')
                return redirect('app_1:add_event')


            if start_datetime >= end_datetime:
                messages.error(request, 'Start time must be earlier than end time!')
                return redirect('app_1:add_event')

            event = form.save(commit=False)

            event.organizer = request.user
            if event.booking_type == "free":
                event.ticket_price = 0
            event.initial_seats = event.total_seats or 0
            event.end_date = end_date
            event.start_time = start_time
            event.end_time = end_time
            event.save()

            messages.success(request, 'Event added successfully!')

            if next_url and url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)

            return redirect('app_1:host_events_page')
    else:
        form = EventForm()

    return render(request, 'EventForm.html', {'form': form})






def add_EventCategoryForm(request):
    if request.method=='POST':
        form=EventCategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return HttpResponse('EventCategory added')

    else:
        form=EventCategoryForm()

    return render(request,'EventCategoryForm.html',{'form':form})


def view_events(request):
    events=Event.objects.all()

    return render(request,'view_events.html',{'events':events})

def view_eventcategory(request):
    eventcategory=EventCategory.objects.all()

    return render(request,'view_eventcategories.html',{'eventcategory':eventcategory})


def view_Venue(request):
    venu = Event.objects.values_list("venue", flat=True).distinct()
    return render(request, 'view_venu.html', {'venu': venu})


def event_detail(request,id):
    event_det=Event.objects.get(id=id)

    return render(request,'event_detail.html',{'event_det':event_det})


def event_list(request, filter_type):
    today = localtime(now()).date()
    current_time = localtime(now()).time()

    query = request.GET.get("q", "")
    selected_date=request.GET.get('event_date')

    # UPCOMING
    if filter_type == "upcoming":
        events = Event.objects.filter(
            Q(date__gt=today) |
            Q(date=today, start_time__gt=current_time)
        )
        title = "Upcoming Events"

    # ONGOING
    elif filter_type == "ongoing":
        events = Event.objects.filter(
            date=today,
            start_time__lte=current_time,
            end_time__gte=current_time
        )
        title = "Ongoing Events"

    # COMPLETED
    elif filter_type == "completed":
        events = Event.objects.filter(
            Q(date__lt=today) |
            Q(date=today, end_time__lt=current_time)
        )
        title = "Completed Events"


    else:  # ALL EVENTS
        events = Event.objects.all()
        title = "All Events"

    

    if query:
        events = events.filter(title__istartswith=query)

    if selected_date:
        events = events.filter(
            Q(date=selected_date, end_date__isnull=True) |
            Q(date__lte=selected_date, end_date__gte=selected_date)
        )

    # Pagination
    paginator = Paginator(events, 10)  # 10 events per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

 

    return render(request, "admin_event_dashboard.html", {
        "page_obj": page_obj,
        "title": title,
        "query": query,
        "selected_date": selected_date,
        "total_events": Event.objects.count(),
        "upcoming_events": Event.objects.filter(
            Q(date__gt=today) |
            Q(date=today, start_time__gt=current_time)
        ).count(),
        "ongoing_events": Event.objects.filter(
            date=today, start_time__lte=current_time, end_time__gte=current_time
        ).count(),
        "completed_events": Event.objects.filter(
            Q(date__lt=today) |
            Q(date=today, end_time__lt=current_time)
        ).count(),
    })



def calender_page(request):
    current_dt = localtime(now())
    today = current_dt.date()
    current_time = current_dt.time()

    year = int(request.GET.get("year", today.year))
    month = int(request.GET.get("month", today.month))
    selected_day = request.GET.get("date")

    # Calendar setup
    first_weekday, total_days = calendar.monthrange(year, month)
    days = range(1, total_days + 1)

    # CALENDAR: ALL events in the month (past + future)
    month_events = Event.objects.filter(
        date__year=year,
        date__month=month
    )

    event_days = month_events.values_list("date__day", flat=True)

    # LEFT PANEL LOGIC
    if selected_day:
        # Show events ONLY for clicked date (past or future)
        selected_date = date(year, month, int(selected_day))
        upcoming_events = Event.objects.filter(date=selected_date).order_by("start_time")
    else:
        # Default: ONLY upcoming events
        upcoming_events = Event.objects.filter(
            Q(date__gt=today) |
            Q(date=today, end_time__gte=current_time)
        ).order_by("date", "start_time")

    context = {
        "upcoming_events": upcoming_events,
        "days": days,
        "event_days": event_days,
        "range_first_day": range(first_weekday),
        "month": month,
        "year": year,
        "month_name": calendar.month_name[month],
        "prev_month": month - 1 if month > 1 else 12,
        "next_month": month + 1 if month < 12 else 1,
        "prev_year": year - 1 if month == 1 else year,
        "next_year": year + 1 if month == 12 else year,
    }

    return render(request, "calendar_page.html", context)


@login_required
def change_admin_password(request):
    if not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)

    if request.method == "POST":
        old_password = request.POST.get("old_password")
        new_password1 = request.POST.get("new_password1")
        new_password2 = request.POST.get("new_password2")

      

        if new_password1 != new_password2:
            messages.error(request, "Passwords do not match")
            return redirect("app_1:settings")

        request.user.set_password(new_password1)
        request.user.save()

        update_session_auth_hash(request, request.user)

        messages.success(request, "Password changed successfully")
        return redirect("app_1:settings")

    return render(request, "settings_page.html")

def notification_page(request):
    name=StaffRequest.objects.all().order_by('-requested_at')
    return render(request,'notification_page.html',{'key':name})

def host_requests(request):
    requests=StaffRequest.objects.filter(status='pending')
    return render(request,'Requests_page.html',{'pending_requests':requests})



def request_accept_btn(request,request_id):
    if request.method=='POST':
        staff_request=get_object_or_404(StaffRequest,id=request_id)
        user=staff_request.user

        user.is_staff = True
        user.save()

        staff_request.status='approved'
        staff_request.save()

    return render(request,'Requests_page.html')

def request_decline_btn(request,request_id):
    if request.method=='POST':
        staff_request=get_object_or_404(StaffRequest,id=request_id)
        staff_request.status='rejected'
        staff_request.save()

    return render(request,'Requests_page.html')


def _is_future_event(event):
    current_dt = localtime(now())
    today = current_dt.date()
    current_time = current_dt.time()
    return event.date > today or (event.date == today and event.start_time > current_time)


def _notify_booked_users(event, message):
    user_ids = Booking.objects.filter(event=event).exclude(status="cancelled").values_list("user_id", flat=True).distinct()
    notifications = [
        Notification(user_id=user_id, event=event, message=message)
        for user_id in user_ids
    ]
    if notifications:
        Notification.objects.bulk_create(notifications)


def _get_unread_notification_count(user):
    if not user.is_authenticated:
        return 0
    return Notification.objects.filter(user=user, is_read=False).count()


def host_events_page(request):
    today = localtime(now()).date()
    current_time = localtime(now()).time()

    status = request.GET.get('status')
    query = request.GET.get('q')

    events = Event.objects.filter(organizer=request.user)


    # STATUS FILTER
    if status == 'upcoming':
        events = events.filter(
            Q(date__gt=today) |
            Q(date=today, start_time__gt=current_time)
        ).filter(event_status="active")

    elif status == 'completed':
        events = events.filter(
            Q(date__lt=today) |
            Q(date=today, end_time__lt=current_time)
        ) | events.filter(event_status="cancelled")

    # SEARCH
    if query:
        events = events.filter(title__icontains=query)

    # COUNTS
    upcoming_count = Event.objects.filter(
        organizer=request.user).filter(
        Q(date__gt=today) |
        Q(date=today, start_time__gt=current_time)
    ).filter(event_status="active").count()

    completed_count = Event.objects.filter(
        organizer=request.user,).filter(
        Q(date__lt=today) |
        Q(date=today, end_time__lt=current_time)
    ).count() + Event.objects.filter(
        organizer=request.user,
        event_status="cancelled"
    ).count()

    context = {
        'events': events,
        'today': today,
        'upcoming_count': upcoming_count,
        'completed_count': completed_count,
    }

    return render(request, 'host_events.html', context)


@login_required
def host_edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id, organizer=request.user)
    if event.event_status == "cancelled":
        messages.error(request, "Cancelled events cannot be edited.")
        return redirect("app_1:host_events_page")

    if not _is_future_event(event):
        messages.error(request, "Only future events can be edited.")
        return redirect("app_1:staff_event_detail", id=event.id)

    old_date = event.date
    old_start_time = event.start_time
    old_end_time = event.end_time
    old_venue = event.venue

    if request.method == "POST":
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            start_date = form.cleaned_data["date"]
            end_date = form.cleaned_data.get("end_date") or start_date
            start_time = form.cleaned_data["start_time"]
            end_time = form.cleaned_data["end_time"]
            start_datetime = datetime.combine(start_date, start_time)
            end_datetime = datetime.combine(end_date, end_time)

            if start_datetime < datetime.now():
                messages.error(request, "Event date and start time cannot be in the past.")
                return redirect("app_1:host_edit_event", event_id=event.id)

            if start_datetime >= end_datetime:
                messages.error(request, "Start time must be earlier than end time.")
                return redirect("app_1:host_edit_event", event_id=event.id)

            updated_event = form.save(commit=False)
            if updated_event.booking_type == "free":
                updated_event.ticket_price = 0
            updated_event.end_date = end_date
            updated_event.start_time = start_time
            updated_event.end_time = end_time
            updated_event.host_updated_at = timezone.now()
            updated_event.save()

            major_change = (
                old_date != updated_event.date or
                old_start_time != updated_event.start_time or
                old_end_time != updated_event.end_time or
                old_venue != updated_event.venue
            )
            if major_change:
                _notify_booked_users(
                    updated_event,
                    f"Event '{updated_event.title}' details were updated by host. Please check the event page."
                )

            messages.success(request, "Event updated successfully.")
            return redirect("app_1:staff_event_detail", id=event.id)
    else:
        form = EventForm(instance=event)

    return render(request, "EventForm.html", {"form": form, "event": event, "is_edit": True})


@login_required
def host_cancel_event(request, event_id):
    if request.method != "POST":
        return redirect("app_1:host_events_page")

    event = get_object_or_404(Event, id=event_id, organizer=request.user)

    if event.event_status == "cancelled":
        messages.info(request, "This event is already cancelled.")
        return redirect("app_1:staff_event_detail", id=event.id)

    if not _is_future_event(event):
        messages.error(request, "Only future events can be cancelled.")
        return redirect("app_1:staff_event_detail", id=event.id)

    cancel_reason = request.POST.get("cancel_reason", "").strip()
    if not cancel_reason:
        messages.error(request, "Cancellation reason is required.")
        return redirect("app_1:staff_event_detail", id=event.id)

    with transaction.atomic():
        event = Event.objects.select_for_update().get(id=event.id, organizer=request.user)
        if event.event_status == "cancelled":
            messages.info(request, "This event is already cancelled.")
            return redirect("app_1:staff_event_detail", id=event.id)

        if not _is_future_event(event):
            messages.error(request, "Only future events can be cancelled.")
            return redirect("app_1:staff_event_detail", id=event.id)

        event.event_status = "cancelled"
        event.cancelled_reason = cancel_reason
        event.cancelled_at = timezone.now()
        event.host_updated_at = timezone.now()
        if event.total_seats is not None:
            event.total_seats = event.initial_seats
        event.save()

        Booking.objects.select_for_update().filter(event=event).exclude(status="cancelled").update(
            status="event_cancelled_by_host"
        )

    if event.booking_type == "ticket":
        message = (
            f"Event '{event.title}' has been cancelled by host. Reason: {cancel_reason}. "
            "Refund will be initiated by the host."
        )
    else:
        message = f"Event '{event.title}' has been cancelled by host. Reason: {cancel_reason}."
    _notify_booked_users(event, message)

    messages.success(request, "Event cancelled and attendees notified.")
    return redirect("app_1:host_events_page")


def host_calendar_page(request):
    current_dt = localtime(now())
    today = current_dt.date()
    current_time = current_dt.time()
    year = int(request.GET.get("year", today.year))
    month = int(request.GET.get("month", today.month))
    selected_day = request.GET.get("date")
    first_weekday, total_days = calendar.monthrange(year, month)
    days = range(1, total_days + 1)
    month_events = Event.objects.filter(
        organizer=request.user,
        date__year=year,
        date__month=month
    )
    event_days = month_events.values_list("date__day", flat=True)
    if selected_day:
        selected_date = date(year, month, int(selected_day))
        upcoming_events = Event.objects.filter(organizer=request.user,date=selected_date).order_by("start_time")
    else:
        upcoming_events = Event.objects.filter(
            organizer=request.user).filter(
            Q(date__gt=today) |
            Q(date=today, end_time__gte=current_time)
        ).order_by("date", "start_time")

    context = {
        "upcoming_events": upcoming_events,
        "days": days,
        "event_days": event_days,
        "range_first_day": range(first_weekday),
        "month": month,
        "year": year,
        "month_name": calendar.month_name[month],
        "prev_month": month - 1 if month > 1 else 12,
        "next_month": month + 1 if month < 12 else 1,
        "prev_year": year - 1 if month == 1 else year,
        "next_year": year + 1 if month == 12 else year,
    }

    return render(request, "host_calendar_page.html", context)





@login_required
def staff_dashboard(request):
    current_time = localtime(now()).time()

    today = now().date()
    start_of_month = today.replace(day=1)
    start_of_week = today - timedelta(days=today.weekday())

    period = request.GET.get("period", "week")

    if period == "week":
        start_date = today - timedelta(days=7)
    elif period == "month":
        start_date = today.replace(day=1)
    elif period == "year":
        start_date = today.replace(month=1, day=1)
    else:
        start_date = today - timedelta(days=7)

  

    total_revenue = Booking.objects.filter(
        event__organizer=request.user,
        created_at__date__gte=start_date
    ).aggregate(total=Sum("total_amount"))["total"] or 0

    # --------------------
    # 1. REVENUE
    # --------------------
    revenue_this_month = Booking.objects.filter(
        event__organizer=request.user,
        created_at__date__gte=start_of_month
    ).aggregate(total=Sum("total_amount"))["total"] or 0

    revenue_last_month = Booking.objects.filter(
        event__organizer=request.user,
        created_at__date__lt=start_of_month,
        created_at__date__gte=start_of_month - timedelta(days=30)
    ).aggregate(total=Sum("total_amount"))["total"] or 0

    # --------------------
    # 1.5 TODAY & MONTHLY BOOKINGS (ADD THIS)
    # --------------------
    todays_booking = Booking.objects.filter(
        event__organizer=request.user,
        created_at__date=today
    ).aggregate(total=Sum("total_amount"))["total"] or 0

    monthly_booking = Booking.objects.filter(
        event__organizer=request.user,
        created_at__date__gte=start_of_month
    ).aggregate(total=Sum("total_amount"))["total"] or 0

    # --------------------
    # 2. EVENT STATS
    # --------------------
    staff_events = Event.objects.filter(organizer=request.user)

    total_events = staff_events.count()

    upcoming_events = staff_events.filter(
        Q(date__gt=today) |
        Q(date=today, start_time__gt=current_time)
    ).count()

    completed_events = staff_events.filter(
        Q(date__lt=today) |
        Q(date=today, end_time__lt=current_time)
    ).count()

    recent_sales = Booking.objects.filter(
        event__organizer=request.user
    ).select_related("user", "event").order_by("-created_at")[:5]

    # --------------------
    # 3. STAFF REQUESTS
    # --------------------
    requests = StaffRequest.objects.order_by("-requested_at")[:4]

    # --------------------
    # 4. WEEKLY TICKETS (ADD THIS)
    # --------------------
    this_week_start = today - timedelta(days=7)
    prev_week_start = today - timedelta(days=14)
    prev_week_end = today - timedelta(days=7)

    this_week_tickets = Booking.objects.filter(
        event__organizer=request.user,
        created_at__date__gte=this_week_start
    ).aggregate(total=Sum("quantity"))["total"] or 0

    previous_week_tickets = Booking.objects.filter(
        event__organizer=request.user,
        created_at__date__gte=prev_week_start,
        created_at__date__lt=prev_week_end
    ).aggregate(total=Sum("quantity"))["total"] or 0


    # --------------------
    # 4. RECENT SALES
    # --------------------
    # recent_sales = Booking.objects.select_related("user", "event") \
    #     .order_by("-created_at")[:5]

    # --------------------
    # 5. UPCOMING EVENTS
    # --------------------
    upcoming_event_list = Event.objects.filter(
        organizer=request.user,
        date__gte=today
    ).order_by("date")[:4]

    context = {
        "revenue_this_month": revenue_this_month,
        "revenue_last_month": revenue_last_month,
        "total_events": total_events,
        "upcoming_events": upcoming_events,
        "completed_events": completed_events,
        "requests": requests,
        "recent_sales": recent_sales,
        "upcoming_event_list": upcoming_event_list,
        "this_week_tickets": this_week_tickets,
        "previous_week_tickets": previous_week_tickets,
        "todays_booking": todays_booking,
        "monthly_booking": monthly_booking,
        "total_revenue": total_revenue,
        "period": period,
    }

    return render(request, "staff_dashboard.html", context)



def user_dashboard(request):
    open_auth_login_modal = request.session.pop("open_auth_login_modal", False)
    open_auth_signup_modal = request.session.pop("open_auth_signup_modal", False)
    today = localtime(now()).date()
    current_time = localtime(now()).time()
    categories = EventCategory.objects.all()
    upcoming_events = Event.objects.filter(
        Q(date__gt=today) |
        Q(date=today, start_time__gt=current_time)
    ).filter(event_status="active").order_by('date', 'start_time')

    # Popular events: upcoming events with highest bookings
    popular_events = Event.objects.filter(
        Q(date__gt=today) |
        Q(date=today, start_time__gt=current_time)
    ).filter(event_status="active").exclude(total_seats=0).annotate(booking_count=Count('bookings')).order_by('-booking_count')[:6]

    suggestions = []
    recent_searches = []
    recent_bookings = []
    has_pending_request = False
    unread_notifications = 0
    if request.user.is_authenticated:
        # Check if the user already has a record in StaffRequest
        has_pending_request = StaffRequest.objects.filter(user=request.user).exists()
        suggestions = search_based_suggestions(request)
        recent_searches = SearchHistory.objects.filter(user=request.user).order_by('-searched_at')[:5]
        recent_bookings = Booking.objects.filter(user=request.user).select_related('event').order_by('-created_at')[:5]
        unread_notifications = _get_unread_notification_count(request.user)

    return render(request, 'user_dashboard.html', {
        'categories': categories,
        'upcoming_events': upcoming_events,
        'popular_events': popular_events,
        'suggestions': suggestions,
        'recent_searches': recent_searches,
        'recent_bookings': recent_bookings,
        'has_pending_request': has_pending_request,
        'unread_notifications': unread_notifications,
        'open_auth_login_modal': open_auth_login_modal,
        'open_auth_signup_modal': open_auth_signup_modal,
    })


def event_detail_user(request, id):
    event = get_object_or_404(Event, id=id)
    return render(request, 'event_detail_user.html', {'event': event})


@login_required
def ticket_selection(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    if event.event_status == "cancelled":
        messages.error(request, "This event has been cancelled by host.")
        return redirect("app_1:events_all")

    if request.method == "POST":
        quantity = int(request.POST.get("quantity", 1))

        # Free events should not go through checkout/payment.
        if event.booking_type == "free":
            if event.total_seats is not None and event.total_seats < quantity:
                messages.error(request, "Not enough seats available")
                return redirect("app_1:ticket_selection", event_id=event.id)

            with transaction.atomic():
                event = Event.objects.select_for_update().get(id=event.id)
                if event.total_seats is not None and event.total_seats < quantity:
                    messages.error(request, "Not enough seats available")
                    return redirect("app_1:ticket_selection", event_id=event.id)

                if event.total_seats is not None:
                    event.total_seats -= quantity
                    event.save()

                Booking.objects.create(
                    user=request.user,
                    event=event,
                    quantity=quantity,
                    price_per_ticket=0,
                    total_amount=0,
                    status="confirmed",
                )

            messages.success(request, "Registration successful. This is a free event.")
            return redirect("app_1:upcoming_events")

        total = float(quantity * event.ticket_price)  # ✅ FIX

        request.session["checkout_data"] = {
            "event_id": event.id,
            "quantity": quantity,
            "total": total
        }

        return redirect("app_1:checkout")

    return render(request, 'public_user_booking_page.html', {'event': event})


from django.contrib import messages

def checkout(request):
    data = request.session.get("checkout_data")

    if not data:
        return redirect("app_1:user_dashboard")

    event = get_object_or_404(Event, id=data["event_id"])
    if event.event_status == "cancelled":
        messages.error(request, "This event has been cancelled by host.")
        request.session.pop("checkout_data", None)
        return redirect("app_1:events_all")
    if event.booking_type == "free":
        messages.info(request, "This is a free event. No payment needed.")
        return redirect("app_1:ticket_selection", event_id=event.id)
    qty = data["quantity"]
    total = data["total"]

    # if event.audience_type == "college students" and not request.user.is_authenticated:
    #     messages.warning(
    #         request,
    #         "This event is only for college students. Please login to continue."
    #     )
    #     return redirect("app_1:user_login")

    return render(request, "checkout_page.html", {
        "event": event,
        "quantity": qty,
        "total": total
    })





from django.db import transaction
import random

from django.contrib.auth.decorators import login_required


def payment_success(request):
    data = request.session.get("checkout_data")

    if not data:
        return redirect("app_1:user_dashboard")

    event = get_object_or_404(Event, id=data["event_id"])
    if event.event_status == "cancelled":
        messages.error(request, "This event has been cancelled by host.")
        request.session.pop("checkout_data", None)
        return redirect("app_1:events_all")
    qty = data["quantity"]
    amount = data["total"]

    if event.total_seats is not None and event.total_seats < qty:
        return HttpResponse("Not enough seats available")

    with transaction.atomic():
        # Lock event row
        event = Event.objects.select_for_update().get(id=event.id)

        if event.total_seats is not None:
            event.total_seats -= qty
            event.save()

        # ✅ Booking MUST be inside transaction
        Booking.objects.create(
            user=request.user,
            event=event,
            quantity=qty,
            price_per_ticket=event.ticket_price,
            total_amount=amount,
            status="confirmed",
        )

    reference_no = random.randint(100000000, 999999999)

    # clear session after success
    del request.session["checkout_data"]

    return render(request, "payment_success.html", {
        "event": event,
        "amount": amount,
        "qty": qty,
        "reference": reference_no,
        "date_time": now(),
        "remaining_seats": event.total_seats
    })






from django.db.models import Q
from django.utils.timezone import localtime, now

def events_all(request):
    query = request.GET.get("q")
    category = request.GET.get("category")
    event_date = request.GET.get("event_date")

    today = localtime(now()).date()
    current_time = localtime(now()).time()

    # ✅ ONLY upcoming events
    events = Event.objects.filter(
        Q(date__gt=today) |
        Q(date=today, start_time__gt=current_time)
    ).filter(event_status="active")

    if query:
        events = events.filter(title__icontains=query)

    if category:
        events = events.filter(category_id=category)

    if event_date:
        events = events.filter(
            Q(date=event_date, end_date__isnull=True) |
            Q(date__lte=event_date, end_date__gte=event_date)
        )

    # Save search history
    if request.user.is_authenticated and query:
        SearchHistory.objects.create(
            user=request.user,
            query=query
        )

    categories = EventCategory.objects.all()

    return render(request, "events_all.html", {
        "events": events,
        "categories": categories,
        "query": query,
    })




from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from django.utils.timezone import localtime, now
from datetime import date

@login_required
def event_detail_user(request,id):
    event = get_object_or_404(Event, id=id)
    if event.event_status == "cancelled" and not Booking.objects.filter(event=event, user=request.user).exists():
        messages.error(request, "This event has been cancelled by host.")
        return redirect("app_1:events_all")

    today = localtime(now()).date()
    current_time = localtime(now()).time()

    # ✅ Similar events:
    similar_events = Event.objects.filter(
        category=event.category
    ).exclude(
        id=event.id
    ).filter(
        Q(date__gt=today) |
        Q(date=today, start_time__gt=current_time)
    ).filter(event_status="active")[:5]  # limit to 5

    return render(request, "event_detail_user.html", {
        "event": event,
        "similar_events": similar_events,
    })



from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.shortcuts import render, redirect

@login_required
def host_settings(request):
    if not request.user.is_staff:
        return redirect("app_1:user_dashboard")

    user = request.user
    if request.method == "POST":
        form = UserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("app_1:host_settings")
    else:
        form = UserProfileForm(instance=user)

    return render(request, "host_settings.html", {"form": form, "user": user})








from django.db.models import Sum, F, DecimalField, ExpressionWrapper

def host_revenue_page(request):
    events = Event.objects.filter(organizer=request.user)

    event_data = []
    total_revenue = 0
    total_expected = 0

    for event in events:
        bookings = event.bookings.all()

        actual_revenue = bookings.aggregate(
            total=Sum("total_amount")
        )["total"] or 0

        tickets_sold = bookings.aggregate(
            total=Sum("quantity")
        )["total"] or 0

        expected_revenue = (
            (event.ticket_price * event.initial_seats)
            if event.total_seats else 0
        )

        loss = expected_revenue - actual_revenue

        total_revenue += actual_revenue
        total_expected += expected_revenue

        event_data.append({
            "event": event,
            "actual_revenue": actual_revenue,
            "expected_revenue": expected_revenue,
            "loss": loss,
        })

    return render(request, "host_revenue_page.html", {
        "event_data": event_data,
        "total_revenue": total_revenue,
        "expected_revenue": total_expected,
        "loss": total_expected - total_revenue,
    })



def staff_event_detail(request,id):
    event_det = get_object_or_404(
        Event,
        id=id,
        organizer=request.user
    )

    return render(request, 'staff_event_detail.html', {'event_det': event_det})






def revenue_page(request):
    events = Event.objects.all()

    rows = []
    total_revenue = 0
    expected_revenue = 0
    total_loss = 0

    for event in events:
        actual = event.bookings.aggregate(
            total=Sum("total_amount")
        )["total"] or 0

        expected = (
            event.ticket_price * event.initial_seats
            if event.ticket_price
            else 0
        )

        loss = expected - actual

        total_revenue += actual
        expected_revenue += expected
        total_loss += loss

        rows.append({
            "event": event,
            "actual": actual,
            "expected": expected,
            "loss": loss
        })

    for event in events:
        actual = event.bookings.aggregate(total=Sum("total_amount"))["total"] or 0
        print(f"DEBUG: Event {event.title} - Revenue: {actual}")  # This shows in your terminal

    return render(request, "revenue_page.html", {
        "rows": rows,
        "total_revenue": total_revenue,
        "expected_revenue": expected_revenue,
        "total_loss": total_loss
    })







@login_required
def change_password(request):
    redirect_target = "app_1:host_settings" if request.user.is_staff else "app_1:profile_page"

    if request.method == "POST":
        old_password = request.POST.get("old_password")
        new_password1 = request.POST.get("new_password1")
        new_password2 = request.POST.get("new_password2")

        if not request.user.check_password(old_password):
            messages.error(request, "Old password is incorrect")
            return redirect("app_1:change_password")

        if new_password1 != new_password2:
            messages.error(request, "Passwords do not match")
            return redirect("app_1:change_password")

        request.user.set_password(new_password1)
        request.user.save()

        update_session_auth_hash(request, request.user)

        messages.success(request, "Password changed successfully")
        return redirect(redirect_target)

    return render(request, "change_password.html", {"redirect_target": redirect_target})





@login_required
def profile_page(request):
    user = request.user

    if request.method == "POST":
        form = UserProfileForm(request.POST, request.FILES, instance=user)

        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully")
            return redirect("app_1:profile_page")
    else:
        form = UserProfileForm(instance=user)

    return render(request, "profile_page.html", {
        "form": form,
        "user": user,
        "unread_notifications": _get_unread_notification_count(request.user),
    })




@login_required
def upcoming_events(request):
    today = localtime(now()).date()
    bookings = Booking.objects.filter(
        Q(user=request.user) & (
            Q(event__end_date__gte=today) |
            Q(event__end_date__isnull=True, event__date__gte=today)
        )
    ).exclude(
        status__in=["cancelled", "event_cancelled_by_host"]
    ).select_related('event')

    return render(request, 'user_upcoming_events.html', {
        'bookings': bookings,
        'unread_notifications': _get_unread_notification_count(request.user),
    })





@login_required
def completed_events(request):
    today = localtime(now()).date()
    bookings = Booking.objects.filter(
        Q(
            user=request.user,
            event__end_date__lt=today
        ) |
        Q(
            user=request.user,
            event__end_date__isnull=True,
            event__date__lt=today
        ) |
        Q(user=request.user, status="cancelled") |
        Q(user=request.user, status="event_cancelled_by_host")
    ).select_related('event')

    return render(request, 'user_completed_events.html', {
        'bookings': bookings,
        'unread_notifications': _get_unread_notification_count(request.user),
    })


@login_required
def user_notifications(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    notifications = Notification.objects.filter(user=request.user).select_related("event").order_by("-created_at")
    return render(request, "user_notifications.html", {
        "notifications": notifications,
        "unread_notifications": 0,
    })


@login_required
def request_booking_cancellation(request, booking_id):
    if request.method != "POST":
        return redirect("app_1:upcoming_events")

    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    event = booking.event
    user_reason = request.POST.get("cancellation_reason", "").strip()

    if booking.status == "cancelled":
        messages.info(request, "This booking is already cancelled.")
        return redirect("app_1:upcoming_events")
    if booking.status == "event_cancelled_by_host" or event.event_status == "cancelled":
        messages.info(request, "This event is already cancelled by host.")
        return redirect("app_1:completed_events")

    # Free events: immediate cancellation and seat release.
    if event.booking_type == "free":
        with transaction.atomic():
            booking = Booking.objects.select_for_update().get(id=booking.id)
            event = Event.objects.select_for_update().get(id=event.id)

            if booking.status == "cancelled":
                messages.info(request, "This booking is already cancelled.")
                return redirect("app_1:upcoming_events")

            booking.status = "cancelled"
            booking.cancellation_requested_at = timezone.now()
            booking.cancellation_user_reason = user_reason
            booking.save()

            if event.total_seats is not None:
                event.total_seats = min((event.total_seats or 0) + booking.quantity, event.initial_seats)
                event.save()

        messages.success(request, "Attendance cancelled and seat released.")
        return redirect("app_1:upcoming_events")

    # Paid events: host approval flow.
    if not event.cancellation_available:
        messages.error(request, "Cancellation is not available for this event.")
        return redirect("app_1:upcoming_events")

    if booking.status == "cancel_pending":
        messages.info(request, "Your cancellation request is already pending.")
        return redirect("app_1:upcoming_events")

    booking.status = "cancel_pending"
    booking.cancellation_requested_at = timezone.now()
    booking.cancellation_user_reason = user_reason
    booking.save()
    messages.success(request, "Cancellation request submitted. Waiting for host approval.")
    return redirect("app_1:upcoming_events")


@login_required
def host_cancellation_requests(request):
    pending_requests = Booking.objects.filter(
        event__organizer=request.user,
        status="cancel_pending",
    ).select_related("event", "user").order_by("-cancellation_requested_at")

    return render(request, "host_cancellation_requests.html", {
        "pending_requests": pending_requests,
    })


@login_required
def handle_cancellation_request(request, booking_id):
    if request.method != "POST":
        return redirect("app_1:host_cancellation_requests")

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        event__organizer=request.user,
        status="cancel_pending",
    )

    action = request.POST.get("action")
    host_reason = request.POST.get("host_reason", "").strip()

    if action == "approve":
        with transaction.atomic():
            booking = Booking.objects.select_for_update().select_related("event").get(id=booking.id)
            event = Event.objects.select_for_update().get(id=booking.event.id)

            if booking.status != "cancel_pending":
                messages.error(request, "This request was already processed.")
                return redirect("app_1:host_cancellation_requests")

            booking.status = "cancelled"
            booking.cancellation_host_reason = host_reason
            booking.save()

            if event.total_seats is not None:
                event.total_seats = min((event.total_seats or 0) + booking.quantity, event.initial_seats)
                event.save()

        messages.success(request, "Cancellation approved and seats released.")
        return redirect("app_1:host_cancellation_requests")

    if action == "reject":
        if not host_reason:
            messages.error(request, "Rejection reason is required.")
            return redirect("app_1:host_cancellation_requests")

        booking.status = "cancel_rejected"
        booking.cancellation_host_reason = host_reason
        booking.save()
        messages.success(request, "Cancellation request rejected.")
        return redirect("app_1:host_cancellation_requests")

    messages.error(request, "Invalid action.")
    return redirect("app_1:host_cancellation_requests")


@login_required
def search_based_suggestions(request):
    if not request.user.is_authenticated:
        return Event.objects.none()
    # Get categories from user's booked events
    booked_categories = Booking.objects.filter(
        user=request.user
    ).values_list('event__category', flat=True).distinct()

    # Get categories from user's search history
    search_queries = SearchHistory.objects.filter(
        user=request.user
    ).values_list('query', flat=True).distinct()

    search_categories = set()
    for query in search_queries:
        events = Event.objects.filter(title__icontains=query, event_status="active").values_list('category', flat=True)
        search_categories.update(events)

    # Combine categories
    all_categories = set(booked_categories) | search_categories

    if all_categories:
        today = localtime(now()).date()
        current_time = localtime(now()).time()

        # Suggest upcoming events in the same categories, not already booked by the user
        suggestions = Event.objects.filter(
            category__in=all_categories
        ).exclude(
            bookings__user=request.user
        ).filter(
            Q(date__gt=today) |
            Q(date=today, start_time__gt=current_time)
        ).filter(event_status="active").distinct()[:6]
    else:
        suggestions = Event.objects.none()

    return suggestions


#check for git

