from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("app_1", "0020_event_cancellation_fields_and_booking_status"),
    ]

    operations = [
        migrations.AddField(
            model_name="event",
            name="end_date",
            field=models.DateField(blank=True, null=True),
        ),
    ]
