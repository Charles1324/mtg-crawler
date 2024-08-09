from django.db import models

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


class Cards(models.Model):
    card_id = models.AutoField(primary_key=True)
    second_id = models.CharField(max_length=100, blank=True, null=True)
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


class CardsColors(models.Model):
    color_id = models.AutoField(primary_key=True)
    color_abbreviation = models.CharField(max_length=10)
    color_name = models.CharField(max_length=50)

    class Meta:
        managed = False
        db_table = 'cards_colors'


class CardsConditions(models.Model):
    condition_id = models.AutoField(primary_key=True)
    condition_abbreviation = models.CharField(max_length=5)
    condition = models.CharField(max_length=75)

    class Meta:
        managed = False
        db_table = 'cards_conditions'


class CardsInfos(models.Model):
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
    card_info_rarity_fk = models.ForeignKey('CardsRarity', models.DO_NOTHING, db_column='card_info_rarity_fk', blank=True, null=True)
    card_info_set_fk = models.ForeignKey('CardsSets', models.DO_NOTHING, db_column='card_info_set_fk', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'cards_infos'


class CardsRarity(models.Model):
    rarity_id = models.AutoField(primary_key=True)
    rarity = models.CharField(max_length=50)

    class Meta:
        managed = False
        db_table = 'cards_rarity'


class CardsSets(models.Model):
    set_id = models.AutoField(primary_key=True)
    set_abbreviation = models.CharField(max_length=50)
    set_full_name = models.TextField()

    class Meta:
        managed = False
        db_table = 'cards_sets'


class Language(models.Model):
    language_id = models.AutoField(primary_key=True)
    language_abbreviation = models.CharField(max_length=5)
    language = models.CharField(max_length=75)

    class Meta:
        managed = False
        db_table = 'language'


class Vendors(models.Model):
    vendor_id = models.AutoField(primary_key=True)
    vendor_name = models.TextField()
    vendor_web_site = models.TextField()

    class Meta:
        managed = False
        db_table = 'vendors'