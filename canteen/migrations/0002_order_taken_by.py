import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('canteen', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='taken_by',
            field=models.ForeignKey(
                blank=True,
                null=True,
                help_text='The canteen staff member who took/accepted this order.',
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='taken_orders',
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
