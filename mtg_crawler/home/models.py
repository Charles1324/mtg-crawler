from django_meili.models import IndexMixin # type: ignore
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
    set_abbreviation = models.CharField(max_length=50)
    set_full_name = models.TextField()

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


class Language(models.Model):
    language_id = models.AutoField(primary_key=True)
    language_abbreviation = models.CharField(max_length=5, null=False)
    language = models.CharField(max_length=75, null=False)

    class Meta:
            managed = False
            db_table = 'language'


class CardsRarity(models.Model):
    rarity_id = models.AutoField(primary_key=True)
    rarity = models.CharField(max_length=50)

    class Meta:
        managed = False
        db_table = 'cards_rarity'


class CardsInfos(IndexMixin, models.Model):
    card_info_id = models.AutoField(primary_key=True)
    scryfall_id = models.TextField(blank=True, null=True)
    card_info_name = models.TextField()
    card_info_image = models.TextField(blank=True, null=True)
    card_info_cost = models.TextField(blank=True, null=True)
    card_info_text = models.TextField(blank=True, null=True)
    card_info_power = models.CharField(max_length=5, blank=True, null=True)
    card_info_toughness = models.CharField(max_length=5, blank=True, null=True)
    card_info_type = models.TextField(blank=True, null=True)
    card_info_artist = models.TextField(blank=True, null=True)
    card_info_collectors_number = models.CharField(max_length=25, blank=True, null=True)
    card_info_color_fk = models.ForeignKey(CardsColors, models.DO_NOTHING, db_column='card_info_color_fk', blank=True, null=True)
    card_info_rarity_fk = models.ForeignKey(CardsRarity, models.DO_NOTHING, db_column='card_info_rarity_fk', blank=True, null=True)
    card_info_set_fk = models.ForeignKey(CardsSets, models.DO_NOTHING, db_column='card_info_set_fk', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'cards_infos'
        
        verbose_name = "CardsInfos"
        verbose_name_plural = "CardsInfoss"

    class MeiliMeta:
        filterable_fields = ("card_info_name",)
        searchable_fields = ("card_info_id", "id", "scryfall_id", "card_info_name", "card_info_image", 
                            "card_info_cost", "card_info_power", "card_info_toughness", 
                            "card_info_type", "card_info_color_fk", "card_info_rarity_fk", "card_info_set_fk")
        displayed_fields = ("card_info_id", "id", "scryfall_id", "card_info_name", "card_info_image", 
                            "card_info_cost", "card_info_power", "card_info_toughness", 
                            "card_info_type", "card_info_color_fk", "card_info_rarity_fk", "card_info_set_fk")


class Cards(models.Model):
    card_id = models.AutoField(primary_key=True)
    card_foil = models.IntegerField()
    card_serialized = models.IntegerField()
    card_textured = models.IntegerField()
    card_promo = models.IntegerField()
    card_prerelease_promo = models.IntegerField()
    card_vendor_link = models.TextField(blank=True, null=True)
    card_available = models.IntegerField()
    card_price = models.FloatField(blank=True, null=True)
    card_condition_fk = models.ForeignKey('CardsConditions', models.DO_NOTHING, db_column='card_condition_fk', blank=True, null=True)
    card_fk = models.ForeignKey('CardsInfos', models.DO_NOTHING, db_column='card_fk')
    card_langue_fk = models.ForeignKey('Language', models.DO_NOTHING, db_column='card_langue_fk', blank=True, null=True)
    card_vendor_fk = models.ForeignKey('Vendors', models.DO_NOTHING, db_column='card_vendor_fk', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'cards'


class CardsAlerts(models.Model):
    user_fk = models.ForeignKey(AuthUser, models.DO_NOTHING, db_column='user_fk')
    card_fk = models.ForeignKey(Cards, models.DO_NOTHING, db_column='card_fk')
    card_info_fk = models.ForeignKey(CardsInfos, models.DO_NOTHING, db_column='card_info_fk')
    creation_date = models.DateTimeField(blank=True, null=True)
    is_active = models.IntegerField()
    is_foil = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'cards_alerts'


class Formats(models.Model):
    format_id = models.AutoField(primary_key=True)
    format_name = models.CharField(max_length=200)

    class Meta:
        managed = False
        db_table = 'formats'


class DecksUser(models.Model):
    deck_id = models.AutoField(primary_key=True)
    deck = models.JSONField()
    deck_name = models.CharField(max_length=255)
    is_private = models.IntegerField(blank=True, null=True)
    user_fk = models.ForeignKey(AuthUser, models.DO_NOTHING, db_column='user_fk')
    format_fk = models.ForeignKey('Formats', models.DO_NOTHING, db_column='format_fk')

    class Meta:
        managed = False
        db_table = 'decks_user'