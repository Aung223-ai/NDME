from django.db import migrations, models
from math import ceil


def forwards_func(apps, schema_editor):
    PlanSetting = apps.get_model('core', 'PlanSetting')
    for plan in PlanSetting.objects.all():
        days = plan.duration_days or 0
        if days == 30:
            months = 1
        elif days == 90:
            months = 3
        elif days == 180:
            months = 6
        elif days == 365:
            months = 12
        else:
            months = max(1, int(ceil(days / 30)))
        plan.duration_months = months
        plan.save(update_fields=['duration_months'])


def backwards_func(apps, schema_editor):
    PlanSetting = apps.get_model('core', 'PlanSetting')
    for plan in PlanSetting.objects.all():
        months = plan.duration_months or 0
        plan.duration_days = max(1, int(months) * 30) if months else 30
        plan.save(update_fields=['duration_days'])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0014_sitecontent_images'),
    ]

    operations = [
        migrations.AddField(
            model_name='plansetting',
            name='duration_months',
            field=models.PositiveIntegerField(default=1),
        ),
        migrations.RunPython(forwards_func, backwards_func),
        migrations.RemoveField(
            model_name='plansetting',
            name='duration_days',
        ),
    ]
