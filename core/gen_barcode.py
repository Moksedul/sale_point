import os
import random
import string
import sys
from io import BytesIO
from os.path import expanduser

from barcode import EAN13
from barcode.upc import UniversalProductCodeA
from barcode.writer import SVGWriter

# # Write to a file-like object:
# rv = BytesIO()
# EAN13(str("100000902922"), writer=SVGWriter()).write(rv)

# Or to an actual file:
# with open("some_file.svg", "wb") as f:
#     EAN13(str(100000011111), writer=SVGWriter()).write(f)
from django.http import JsonResponse


def generate_barcode(number):
    root_dir = os.path.abspath(os.path.dirname(__name__))
    directory = root_dir + '/media/barcodes/'
    file_name_init = 'b-' + str(number) + '.svg'
    file_name = directory + file_name_init
    with open(file_name, "wb") as f:
        UniversalProductCodeA(str(number), writer=SVGWriter()).write(f)

    barcode_url = 'barcodes/' + file_name_init

    return barcode_url


def gen_barcode_add_product(request):
    size = 12
    chars = string.digits
    barcode = ''.join(random.choice(chars) for _ in range(size))
    generate_barcode(barcode)
    return JsonResponse({"barcode_new": barcode})

