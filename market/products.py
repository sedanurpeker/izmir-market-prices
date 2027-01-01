"""The products of the app.

The market changed the names of some products over the years. Each product lists its names in order of time.
Every change was checked: the price continues from the last day of the old name.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    id: str
    name: str
    group: str
    names: tuple[str, ...]
    unit: str = "kg"


VEGETABLE, FRUIT, GREEN = "Sebze", "Meyve", "Yeşillik"
PRODUCTS = [
    Product("domates", "Domates", VEGETABLE, ("DOMATES SERA", "DOMATES (DIGER)")),
    Product("salkim-domates", "Salkım domates", VEGETABLE, ("DOMATES SALKIM",)),
    Product("salatalik", "Salatalık", VEGETABLE, ("SALATALIK KASA", "SALATALIK")),
    Product("sivri-biber", "Sivri biber", VEGETABLE, ("BIBER SIVRI",)),
    Product("dolma-biber", "Dolma biber", VEGETABLE, ("BIBER DOLMA",)),
    Product("carliston-biber", "Çarliston biber", VEGETABLE, ("BIBER TATLI(CARLISTON)", "BIBER CARLISTON")),
    Product("kirmizi-biber", "Kırmızı biber", VEGETABLE, ("BIBER KIRMIZI",)),
    Product("patlican", "Patlıcan", VEGETABLE, ("PATLICAN UZUN",)),
    Product("kabak", "Kabak", VEGETABLE, ("KABAK TAZE",)),
    Product("taze-fasulye", "Taze fasulye", VEGETABLE, ("FASULYE AYSE",)),
    Product("patates", "Patates", VEGETABLE, ("PATATES", "PATATES TAZE(YIKANMIS)", "PATATES TAZE", "PATATES DIGER")),
    Product("kuru-sogan", "Kuru soğan", VEGETABLE, ("SOGAN KURU",)),
    Product("sarimsak", "Sarımsak", VEGETABLE, ("SARIMSAK KURU",)),
    Product("havuc", "Havuç", VEGETABLE, ("HAVUC",)),
    Product("ispanak", "Ispanak", VEGETABLE, ("ISPANAK",)),
    Product("pirasa", "Pırasa", VEGETABLE, ("PIRASA",)),
    Product("beyaz-lahana", "Beyaz lahana", VEGETABLE, ("LAHANA BEYAZ",)),
    Product("karnabahar", "Karnabahar", VEGETABLE, ("KARNABAHAR",)),
    Product("brokoli", "Brokoli", VEGETABLE, ("BROKOLI",)),
    Product("mantar", "Mantar", VEGETABLE, ("MANTAR",)),
    Product("marul", "Marul", GREEN, ("MARUL",), "adet"),
    Product("taze-sogan", "Taze soğan", GREEN, ("SOGAN TAZE",)),
    Product("maydanoz", "Maydanoz", GREEN, ("Y.MAYDONOZ",), "bağ"),
    Product("dereotu", "Dereotu", GREEN, ("Y.DEREOTU",), "bağ"),
    Product("roka", "Roka", GREEN, ("Y.ROKA",), "bağ"),
    Product("nane", "Nane", GREEN, ("Y.NANE",), "bağ"),
    Product("starking-elma", "Starking elma", FRUIT, ("ELMA STARKING",)),
    Product("golden-elma", "Golden elma", FRUIT, ("ELMA GOLDEN",)),
    Product("deveci-armut", "Deveci armut", FRUIT, ("ARMUT DEVECI",)),
    Product("yerli-muz", "Yerli muz", FRUIT, ("MUZ YERLI",)),
    Product("ithal-muz", "İthal muz", FRUIT, ("MUZ ITHAL",)),
    Product("portakal", "Portakal", FRUIT, ("PORTAKAL MUHT", "PORTAKAL")),
    Product("mandalina", "Mandalina", FRUIT, ("MANDALINA",)),
    Product("limon", "Limon", FRUIT, ("LIMON DOKME", "LIMON", "LIMON DIGER")),
    Product("greyfurt", "Greyfurt", FRUIT, ("GREYFURT",)),
    Product("kivi", "Kivi", FRUIT, ("KIVI YERLI", "KIVI")),
    Product("nar", "Nar", FRUIT, ("NAR",)),
    Product("ayva", "Ayva", FRUIT, ("AYVA",)),
    Product("cilek", "Çilek", FRUIT, ("CILEK",)),
    Product("karpuz", "Karpuz", FRUIT, ("KARPUZ",)),
    Product("kavun", "Kavun", FRUIT, ("KAVUN TARLA", "KAVUN DIGER")),
    Product("seftali", "Şeftali", FRUIT, ("SEFTALI",)),
    Product("kiraz", "Kiraz", FRUIT, ("KIRAZ MUHT", "KIRAZ")),
    Product("kayisi", "Kayısı", FRUIT, ("KAYISI MUHT", "KAYISI")),
]
