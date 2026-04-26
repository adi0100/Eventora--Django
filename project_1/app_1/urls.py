from django.urls import path, reverse_lazy
from . import views
from django.contrib.auth import views as auth_views

from .views import change_admin_password

app_name = "app_1"



urlpatterns=[
             path('user_register/',views.user_register,name='user_register'),
             path('user_login/',views.user_login,name='user_login'),
             path('logout_view/',views.logout_view,name='logout_view'),
             path('admin_dashboard/',views.admin_dashboard,name='admin_dashboard'),
             path('staff_dashboard/',views.staff_dashboard,name='staff_dashboard'),
             path("request-staff/", views.request_staff_role, name="request_staff"),
             path('add_event/',views.add_event,name='add_event'),
             # path('add_Venue/',views.add_Venue,name='add_Venue'),
             path('add_EventCategoryForm/',views.add_EventCategoryForm,name='add_EventCategoryForm'),
             path('view_events/',views.view_events,name='view_events'),
             path('eventcategory/',views.view_eventcategory,name='eventcategory'),
             path('view_Venue/',views.view_Venue,name='view_Venue'),
             path("admin_event_dashboard/", views.event_list, {'filter_type': 'all'}, name="admin_event_dashboard"),
             path('event_detail/<int:id>/',views.event_detail,name='event_detail'),
             path('events/all/', views.event_list, {'filter_type': 'all'}, name='event_list'),
             path('events/upcoming/', views.event_list, {'filter_type': 'upcoming'}, name='events_upcoming'),
             path('events/ongoing/', views.event_list, {'filter_type': 'ongoing'}, name='ongoing_events'),
             path('events/completed/', views.event_list, {'filter_type': 'completed'}, name='events_completed'),
             path('calender_page/',views.calender_page,name='calender_page'),
             path('revenue_page/',views.revenue_page,name='revenue_page'),
             path('settings/', views.change_admin_password, name='settings'),
             path('notification_page/',views.notification_page,name='notification_page'),
             path('host_requests/',views.host_requests,name='host_requests'),
             path('request_accept_btn/<int:request_id>',views.request_accept_btn,name='request_accept_btn'),
             path('request_decline_btn/<int:request_id>',views.request_decline_btn,name='request_decline_btn'),
             path('host_events_page/',views.host_events_page,name='host_events_page'),
             path('host/events/<int:event_id>/edit/', views.host_edit_event, name='host_edit_event'),
             path('host/events/<int:event_id>/cancel/', views.host_cancel_event, name='host_cancel_event'),
             path('host_calendar_page/',views.host_calendar_page,name='host_calendar_page'),
             path('',views.user_dashboard,name='user_dashboard'),
             path('event_detail_user/<int:id>/',views.event_detail_user, name='event_detail_user'),
             path('event/<int:event_id>/tickets/', views.ticket_selection, name='ticket_selection'),
             path("checkout/", views.checkout, name="checkout"),
             path('payment_success/',views.payment_success,name='payment_success'),
             path("events/", views.events_all, name="events_all"),
             path("host_revenue_page/",views.host_revenue_page,name='host_revenue_page'),
             path("host_settings/", views.host_settings, name="host_settings"),
             path('staff_event_detail/<int:id>',views.staff_event_detail,name='staff_event_detail'),
             path('profile_page/',views.profile_page,name='profile_page'),
             path("change-password/", views.change_password, name="change_password"),
             path(
                 "forgot-password/",
                 auth_views.PasswordResetView.as_view(
                     template_name="forgot_password.html",
                     email_template_name="forgot_password_email.html",
                     success_url=reverse_lazy("app_1:password_reset_done"),
                 ),
                 name="password_reset",
             ),
             path(
                 "forgot-password/done/",
                 auth_views.PasswordResetDoneView.as_view(template_name="forgot_password_done.html"),
                 name="password_reset_done",
             ),
             path(
                 "reset/<uidb64>/<token>/",
                 auth_views.PasswordResetConfirmView.as_view(
                     template_name="forgot_password_confirm.html",
                     success_url=reverse_lazy("app_1:password_reset_complete"),
                 ),
                 name="password_reset_confirm",
             ),
             path(
                 "reset/done/",
                 auth_views.PasswordResetCompleteView.as_view(template_name="forgot_password_complete.html"),
                 name="password_reset_complete",
             ),

             path('profile/', views.profile_page, name='profile_page'),
             path('upcoming-events/', views.upcoming_events, name='upcoming_events'),
             path('completed-events/', views.completed_events, name='completed_events'),
             path('notifications/', views.user_notifications, name='user_notifications'),
             path('booking/<int:booking_id>/request-cancellation/', views.request_booking_cancellation, name='request_booking_cancellation'),
             path('host/cancellation-requests/', views.host_cancellation_requests, name='host_cancellation_requests'),
             path('host/cancellation-requests/<int:booking_id>/action/', views.handle_cancellation_request, name='handle_cancellation_request'),
           





             ]







