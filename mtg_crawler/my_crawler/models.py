from django.db import models

# Create your models here.
class CardsSets(models.Model):
    set_id = models.AutoField(primary_key=True)
    set_abbreviation = models.CharField(max_length=50)
    set_full_name = models.TextField()

    class Meta:
        managed = False
        db_table = 'cards_sets'