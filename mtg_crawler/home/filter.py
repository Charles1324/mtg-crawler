import django_filters
from home.models import Cards
from django import forms

class CardsFilter(django_filters.FilterSet):
    card_name = django_filters.CharFilter(
        field_name="card_fk__card_info_name", 
        lookup_expr="icontains",
        label="",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search by card name',
            'style': 'width: 100%;'
        })
    )
    price_min = django_filters.NumberFilter(
        field_name="card_price", 
        lookup_expr="gte",
        label="",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Min Price',
        })
    )
    price_max = django_filters.NumberFilter(
        field_name="card_price", 
        lookup_expr="lte",
        label="",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Max Price',
            'style': 'margin: 0 15px 0 15px'
        })
    )
    available = django_filters.BooleanFilter(
        field_name="card_available", 
        label="Available",
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'style': 'margin: 0 0 0 5px'
        })
    )
    color = django_filters.ChoiceFilter(
        field_name="card_fk__card_info_color_fk__color_name", 
        label="",
        widget=forms.Select(attrs={
            'class': 'form-select',
            'style': 'margin: 0 15px 0 0;'
        }),
        choices=[(color, color) for color in Cards.objects.values_list('card_fk__card_info_color_fk__color_name', flat=True).distinct()]
    )
    set_name = django_filters.ChoiceFilter(
        field_name="card_fk__card_info_set_fk__set_full_name", 
        label="",
        widget=forms.Select(attrs={
            'class': 'form-select',
            'style': 'margin: 0 15px 0 0;'
        }),
        choices=[(set, set) for set in Cards.objects.values_list('card_fk__card_info_set_fk__set_full_name', flat=True).distinct()]
    )
    type = django_filters.CharFilter(
        field_name="card_fk__card_info_type", 
        lookup_expr="icontains",
        label="",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search by type'
        })
    )
    cost = django_filters.NumberFilter(
        field_name="card_fk__card_info_cost", 
        lookup_expr="icontains",
        label="",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'CMC',
            'style': 'margin: 0 15px 0 0;'
        })
    )
    power = django_filters.NumberFilter(
        field_name="card_fk__card_info_power", 
        label="",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Power',
            'style': 'margin: 0 15px 0 0;'
        })
    )
    toughness = django_filters.NumberFilter(
        field_name="card_fk__card_info_toughness", 
        label="",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Toughness'
        })
    )

    class Meta:
        model = Cards
        fields = []

    def __init__(self, *args, **kwargs):
        super(CardsFilter, self).__init__(*args, **kwargs)
        self.filters['color'].extra.update({
            'empty_label': 'Any Color'
        })
        self.filters['set_name'].extra.update({
            'empty_label': 'Any Set'
        })