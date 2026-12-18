from django.db import migrations, models


OLD_DEFAULT = 'default.jpg'
NEW_DEFAULT = 'business_logo/retail-shop.jpg'


def update_photo(apps, schema_editor):
    Business = apps.get_model('setting', 'Business')
    Business.objects.using(schema_editor.connection.alias).filter(
        business_logo=OLD_DEFAULT
    ).update(business_logo=NEW_DEFAULT)


def restore_photo(apps, schema_editor):
    Business = apps.get_model('setting', 'Business')
    Business.objects.using(schema_editor.connection.alias).filter(
        business_logo=NEW_DEFAULT
    ).update(business_logo=OLD_DEFAULT)


class Migration(migrations.Migration):
    dependencies = [
        ('setting', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='business',
            name='business_logo',
            field=models.ImageField(default=NEW_DEFAULT, upload_to='business_logo'),
        ),
        migrations.RunPython(update_photo, restore_photo),
    ]
