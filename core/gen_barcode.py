import random
import string
from pathlib import Path

from barcode.upc import UniversalProductCodeA
from barcode.writer import SVGWriter
from django.conf import settings
from django.http import JsonResponse


def generate_barcode(number):
    directory = Path(settings.MEDIA_ROOT) / 'barcodes'
    directory.mkdir(parents=True, exist_ok=True)
    filename = f'b-{number}.svg'
    with (directory / filename).open('wb') as f:
        UniversalProductCodeA(str(number), writer=SVGWriter()).write(f)

    return f'barcodes/{filename}'


def gen_barcode_add_product(request):
    size = 12
    chars = string.digits
    barcode = ''.join(random.choice(chars) for _ in range(size))
    generate_barcode(barcode)
    return JsonResponse({"barcode_new": barcode})

