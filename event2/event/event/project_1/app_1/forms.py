from email.policy import default

from django import forms
from django.forms import ModelForm
from django.contrib.auth.forms import UserCreationForm
from .models import EventCategory,CustomUser,Event





class EventForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Required rules are handled conditionally in clean()
        self.fields['ticket_price'].required = False
        self.fields['total_seats'].required = False

    def clean(self):
        cleaned_data = super().clean()
        booking_type = cleaned_data.get('booking_type')
        ticket_price = cleaned_data.get('ticket_price')
        total_seats = cleaned_data.get('total_seats')
        start_date = cleaned_data.get('date')
        end_date = cleaned_data.get('end_date')

        if booking_type == 'free':
            cleaned_data['ticket_price'] = 0
        elif booking_type == 'ticket':
            if ticket_price is None or ticket_price <= 0:
                self.add_error('ticket_price', 'Ticket price must be greater than 0 for ticketed events.')
            if total_seats is None or total_seats <= 0:
                self.add_error('total_seats', 'Total seats must be greater than 0 for ticketed events.')

        cancellation_available = cleaned_data.get('cancellation_available')
        cancellation_guidelines = cleaned_data.get('cancellation_guidelines')
        if cancellation_available and not cancellation_guidelines:
            self.add_error('cancellation_guidelines', 'Please provide cancellation guidelines when cancellation is enabled.')
        if not cancellation_available:
            cleaned_data['cancellation_guidelines'] = ""

        if start_date and not end_date:
            cleaned_data['end_date'] = start_date
            end_date = start_date
        if start_date and end_date and end_date < start_date:
            self.add_error('end_date', 'End date cannot be earlier than start date.')

        return cleaned_data


    class Meta:
        model = Event
        fields = '__all__'
        exclude = ['initial_seats', 'organizer', 'event_status', 'cancelled_reason', 'cancelled_at', 'host_updated_at']


        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'venue': forms.TextInput(attrs={'class': 'form-control'}),
            'venue_type': forms.Select(attrs={'class': 'form-select'}),
            'audience_type':forms.Select(attrs={'class':'form-select'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'district': forms.Select(attrs={'class': 'form-select'}),

            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'ticket price':forms.TextInput(attrs={'class':'form-control'}),

            'organizer name':forms.TextInput(attrs={'class':'form-control'}),
            'company':forms.TextInput(attrs={'class':'form-control'}),
            'email':forms.EmailInput(attrs={'class':'form-control'}),
            'phone_number':forms.TextInput(attrs={'class':'form-control'}),
            'Special Instructions for Attendees (Optional)':forms.TextInput(attrs={'class':'form-control'}),


            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'total_seats': forms.NumberInput(attrs={'class': 'form-control'}),
            'cancellation_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'cancellation_guidelines': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

# class EventForm(forms.ModelForm):
#
#     class Meta:
#         model = Event
#         fields = '__all__'
#         exclude = ['initial_seats', 'organizer']
#
#         widgets = {
#             'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter event title'}),
#
#             'description': forms.Textarea(attrs={
#                 'class': 'form-control',
#                 'rows': 4,
#                 'placeholder': 'Describe your event'
#             }),
#
#             'category': forms.Select(attrs={'class': 'form-select'}),
#             'venue': forms.TextInput(attrs={'class': 'form-control'}),
#             'venue_type': forms.Select(attrs={'class': 'form-select'}),
#             'audience_type': forms.Select(attrs={'class': 'form-select'}),
#
#             'location': forms.TextInput(attrs={'class': 'form-control'}),
#             'district': forms.Select(attrs={'class': 'form-select'}),
#
#             'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
#             'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
#             'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
#
#             'ticket_price': forms.NumberInput(attrs={'class': 'form-control'}),
#
#             'organizer_name': forms.TextInput(attrs={'class': 'form-control'}),
#             'company': forms.TextInput(attrs={'class': 'form-control'}),
#
#             'email': forms.EmailInput(attrs={'class': 'form-control'}),
#             'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
#
#             'special_instructions': forms.Textarea(attrs={
#                 'class': 'form-control',
#                 'rows': 3
#             }),
#
#             'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
#             'total_seats': forms.NumberInput(attrs={'class': 'form-control'}),
#         }


# class VenueForm(ModelForm):
#     class Meta():
#         model=Venue
#         fields='__all__'
#
#         widgets={
#             'name':forms.TextInput(attrs={'class':'form-control'}),
#             'address':forms.Textarea(attrs={'class':'form-control'}),
#             'capacity':forms.NumberInput(attrs={'class':'form-control'}),
#         }



class EventCategoryForm(ModelForm):
    class Meta():
        model=EventCategory
        fields='__all__'

        widgets={
            'name':forms.TextInput(attrs={'class':'form-control'})
        }


class CustomUserCreationForm(UserCreationForm):
    email=forms.EmailField(required=True)
    phone_number=forms.CharField(max_length=10,required=True)
    class Meta():
        model=CustomUser
        fields = (
            'username',
            'email',
            'phone_number',
            'password1',
            'password2',
        )

from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone_number', 'profile_image']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'profile_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }
