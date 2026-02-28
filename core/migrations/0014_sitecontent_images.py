from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0013_digitalboothprofile_product_1_price_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='sitecontent',
            name='about_us_image',
            field=models.ImageField(blank=True, null=True, upload_to='site_content/'),
        ),
        migrations.AddField(
            model_name='sitecontent',
            name='what_is_solar_expo_image',
            field=models.ImageField(blank=True, null=True, upload_to='site_content/'),
        ),
        migrations.AddField(
            model_name='sitecontent',
            name='why_choose_us_image',
            field=models.ImageField(blank=True, null=True, upload_to='site_content/'),
        ),
        migrations.AddField(
            model_name='sitecontent',
            name='our_plans_image',
            field=models.ImageField(blank=True, null=True, upload_to='site_content/'),
        ),
    ]
