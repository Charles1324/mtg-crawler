from django.db import models

# Create your models here.
class AuthGroup(models.Model):
    name = models.CharField(unique=True, max_length=150)

    class Meta:
        managed = False
        db_table = 'auth_group'


class AuthGroupPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    group_id = models.IntegerField()
    permission_id = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'auth_group_permissions'
        unique_together = (('group_id', 'permission_id'),)


class AuthPermission(models.Model):
    name = models.CharField(max_length=255)
    content_type_id = models.IntegerField()
    codename = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'auth_permission'
        unique_together = (('content_type_id', 'codename'),)


class AuthUser(models.Model):
    password = models.CharField(max_length=128)
    last_login = models.DateTimeField(blank=True, null=True)
    is_superuser = models.IntegerField()
    username = models.CharField(unique=True, max_length=150)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.CharField(max_length=254)
    is_staff = models.IntegerField()
    is_active = models.IntegerField()
    date_joined = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'auth_user'


class AuthUserGroups(models.Model):
    id = models.BigAutoField(primary_key=True)
    user_id = models.IntegerField()
    group_id = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'auth_user_groups'
        unique_together = (('user_id', 'group_id'),)


class AuthUserUserPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    user_id = models.IntegerField()
    permission_id = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'auth_user_user_permissions'
        unique_together = (('user_id', 'permission_id'),)


class CardsColors(models.Model):
    color_id = models.AutoField(primary_key=True)
    color_abbreviation = models.CharField(max_length=1, null=False)
    color_name = models.CharField(max_length=50, null=False)

    class Meta:
        managed = False
        db_table = 'cards_colors'


class CardsSets(models.Model):
    set_id = models.AutoField(primary_key=True)
    set_abbreviation = models.CharField(max_length=50, null=False)
    set_full_name = models.TextField(null=False)

    class Meta:
        managed = False
        db_table = 'cards_sets'


class Vendors(models.Model):
    vendor_id = models.AutoField(primary_key=True)
    vendor_name = models.TextField(null=False)
    vendor_web_site = models.TextField(null=False)
    
    class Meta:
        managed = False
        db_table = 'vendors'


class CardsConditions(models.Model):
    condition_id = models.AutoField(primary_key=True)
    condition_abbreviation = models.CharField(max_length=5, null=False)
    condition = models.CharField(max_length=75, null=False)

    class Meta:
        managed = False
        db_table = 'cards_conditions'


class DjangoAdminLog(models.Model):
    action_time = models.DateTimeField()
    object_id = models.TextField(blank=True, null=True)
    object_repr = models.CharField(max_length=200)
    action_flag = models.PositiveSmallIntegerField()
    change_message = models.TextField()
    content_type_id = models.IntegerField(blank=True, null=True)
    user_id = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'django_admin_log'


class DjangoContentType(models.Model):
    app_label = models.CharField(max_length=100)
    model = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'django_content_type'
        unique_together = (('app_label', 'model'),)


class DjangoMigrations(models.Model):
    id = models.BigAutoField(primary_key=True)
    app = models.CharField(max_length=255)
    name = models.CharField(max_length=255)
    applied = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_migrations'


class DjangoSession(models.Model):
    session_key = models.CharField(primary_key=True, max_length=40)
    session_data = models.TextField()
    expire_date = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_session'


class Language(models.Model):
    language_id = models.AutoField(primary_key=True)
    language_abbreviation = models.CharField(max_length=5, null=False)
    language = models.CharField(max_length=75, null=False)

    class Meta:
        managed = False
        db_table = 'language'


class CardsInfos(models.Model):
    card_info_id = models.AutoField(primary_key=True)
    card_info_name = models.TextField(null=False)
    card_info_image = models.TextField(null=True)
    card_info_cost = models.IntegerField(null=True, default=0)
    card_info_color_fk = models.ForeignKey(CardsColors, on_delete=models.SET_NULL, null=True)
    card_info_text = models.TextField(null=True)
    card_info_power = models.CharField(max_length=5, null=True)
    card_info_toughness = models.CharField(max_length=5, null=True)
    card_info_type = models.TextField(null=True)
    card_info_artist = models.TextField(null=True)
    card_info_collectors_number = models.CharField(max_length=25, null=True)

    class Meta:
        managed = False
        db_table = 'cards_infos'


class Cards(models.Model):
    card_id = models.AutoField(primary_key=True)
    card_fk = models.ForeignKey(CardsInfos, on_delete=models.CASCADE, null=False)
    card_langue_fk = models.ForeignKey(Language, on_delete=models.SET_NULL, null=True)
    card_info_set_fk = models.ForeignKey(CardsSets, on_delete=models.SET_NULL, null=True)
    card_foil = models.BooleanField(default=False)
    card_vendor_fk = models.ForeignKey(Vendors, on_delete=models.SET_NULL, null=True)
    card_vendor_link = models.TextField(null=True)
    card_available = models.BooleanField(default=False)
    card_price = models.FloatField(null=True)
    card_condition_fk = models.ForeignKey(CardsConditions, null=True, on_delete=models.SET_NULL)

    class Meta:
            managed = False
            db_table = 'cards'