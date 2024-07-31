# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

from scrapy_djangoitem import DjangoItem
from home.models import CardsInfos, Cards, CardsSets, Vendors, Language, CardsConditions, CardsColors, CardsRarity


class CardsInfosItem(DjangoItem):
    django_model = CardsInfos

class VendorsItem(DjangoItem):
    django_model = Vendors

class CardsItem(DjangoItem):
    django_model = Cards

class CardsSetsItem(DjangoItem):
    django_model = CardsSets

class LanguageItem(DjangoItem):
    django_model = Language

class CardsConditionsItem(DjangoItem):
    django_model = CardsConditions

class CardsColorsItem(DjangoItem):
    django_model = CardsColors

class CardsRarityItem(DjangoItem):
    django_model = CardsRarity