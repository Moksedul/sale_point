import os
import sys
from io import BytesIO
from os.path import expanduser

from barcode import EAN13
from barcode.writer import SVGWriter

# # Write to a file-like object:
# rv = BytesIO()
# EAN13(str("100000902922"), writer=SVGWriter()).write(rv)

# Or to an actual file:
# with open("some_file.svg", "wb") as f:
#     EAN13(str(100000011111), writer=SVGWriter()).write(f)


def generate_barcode(number):
    root_dir = sys.path[1]
    directory = root_dir + '/media/barcodes/'
    file_name_init = 'b-' + str(number) + '.svg'
    file_name = directory + file_name_init
    with open(file_name, "wb") as f:
        EAN13(str(number), writer=SVGWriter()).write(f)

    barcode_url = 'barcodes/' + file_name_init

    return barcode_url

