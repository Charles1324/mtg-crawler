
def card_vendor_link_generator(url, card_name):
    vendor_link = url + "products/"
    carac_list = ["(", ")", "[", "]", ",", "'", ":", ";"]

    for carac in carac_list:
        card_name = card_name.replace(carac, "").strip()

    card_name = card_name.replace(" ", "-")

    vendor_link = vendor_link + "sheoldred-the-apocalypse-borderless-concept-preators-dominaria-united"

    print(vendor_link)
    return vendor_link



url_test = "https://cryptmtg.com/"
card_name_test = "Sheoldred, the Apocalypse (Borderless Concept Praetors) [Phyrexia: All Will Be One]"
card_variant_sku_test = "DMU-435-EN-NF-1"

if __name__ == "__main__":
    test = card_vendor_link_generator(url_test, card_name_test)