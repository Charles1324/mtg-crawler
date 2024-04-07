import json
from django.shortcuts import render
from .models import *

# Create your views here.
def home(request):
    return render(request, "home/index.html")

def import_sets(request):
    f = open('Sets.json')
    all_sets = json.load(f)
    for set in all_sets:
        cards_sets = CardsSets(
            set_full_name = set['Name'],
            set_abbreviation = set['code']
        )
        cards_sets.save()

    f.close()

    return render(request, "home/index.html")