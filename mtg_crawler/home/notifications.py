from .models import *

def notifications(user_id):
    alerts = CardsAlerts.objects.filter(user_fk=user_id, is_active=True)
    notification = False

    for alert in alerts:
        cards = Cards.objects.filter(card_fk=alert.card_info_fk)

        for card in cards:
            if card.card_available:
                alert.is_active = False
                alert.save()
                notification = {"message" : f"{card.card_fk.card_info_name} was found", "link" : f"/carddetail/{alert.card_fk.card_id}"}
                break
        
        if notification:
            break

    return notification
