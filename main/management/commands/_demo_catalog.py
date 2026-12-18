"""Fictional Riverbend catalog. Prices are in whole Bangladeshi taka."""

from typing import NamedTuple


class DemoProduct(NamedTuple):
    key: str
    name: str
    category: str
    unit: str
    cost: int
    retail: int
    attributes: dict[str, str]
    supplier: str
    popularity: int


SUPPLIERS = {
    "orbit": (
        "Farhan Rahman", "Orbit Distribution Ltd.", "sales@orbitdist.example",
        "Elephant Road, Dhaka 1205, Bangladesh",
    ),
    "home": (
        "Maliha Noor", "Bengal Homeware Supply", "orders@bengalhome.example",
        "Chawkbazar, Dhaka 1211, Bangladesh",
    ),
    "bytewave": (
        "Arif Hasan", "ByteWave Imports", "wholesale@bytewave.example",
        "Agrabad Commercial Area, Chattogram 4100, Bangladesh",
    ),
    "bridge": (
        "Nabil Hossain", "Bridgeway Computer Systems", "orders@bridgeway.example",
        "IDB Bhaban, Agargaon, Dhaka 1207, Bangladesh",
    ),
    "copper": (
        "Sharmila Roy", "Copper Leaf Electricals", "trade@copperleaf.example",
        "Nawabpur Road, Dhaka 1100, Bangladesh",
    ),
    "meadow": (
        "Salma Akter", "Meadow Kitchen Products", "orders@meadowkitchen.example",
        "Station Road, Tongi, Gazipur 1710, Bangladesh",
    ),
    "eastbay": (
        "Asif Chowdhury", "East Bay Lifestyle", "sales@eastbay.example",
        "Khatunganj, Chattogram 4000, Bangladesh",
    ),
    "loom": (
        "Rumana Haque", "Shitalakshya Loom House", "trade@loomhouse.example",
        "B. B. Road, Narayanganj 1400, Bangladesh",
    ),
}


def _group(supplier, category, feature, *rows):
    """Each row carries one category-specific detail alongside brand and color."""
    for key, name, cost, retail, popularity, brand, color, detail, unit in rows:
        attributes = {"Brand": brand, "Color": color}
        if feature:
            attributes[feature] = detail
        yield DemoProduct(key, name, category, unit, cost, retail, attributes, supplier, popularity)


# Position determines the barcode. Keep the original twelve items first.
PRODUCTS = (
    *_group(
        "orbit", "Electronics", None,
        ("nova_x5", "Nova X5 Android Smartphone", 18500, 22990, 1, "Orion", "Midnight Blue", None, "pcs"),
        ("wireless_mouse", "Orbit Wireless Mouse", 650, 1190, 6, "Keyline", "Black", None, "pcs"),
        ("speaker", "Pulse Bluetooth Speaker", 1850, 2790, 3, "SoundNest", "Charcoal", None, "pcs"),
        ("charger", "Swift 20W USB-C Charger", 420, 790, 8, "Volt", "White", None, "pcs"),
    ),
    *_group(
        "home", "Home & Kitchen", "Material",
        ("flask", "EverSip Thermal Flask 500ml", 680, 1150, 6, "EverSip", "Sage", "Stainless steel", "pcs"),
        ("mug_set", "Clayhouse Ceramic Mug Set (2 pcs)", 520, 950, 5, "Clayhouse", "White", "Ceramic", "set"),
        ("desk_lamp", "Luma LED Desk Lamp", 980, 1590, 4, "Luma", "White", "ABS", "pcs"),
    ),
    *_group(
        "bytewave", "Accessories", "Compatibility",
        ("usb_cable", "Volt Braided USB-C Cable, 1m", 160, 350, 8, "Volt", "Black", "USB-C", "pcs"),
        ("laptop_sleeve", "Carrywell Laptop Sleeve, 14-inch", 450, 890, 4, "Carrywell", "Navy", "14-inch laptop", "pcs"),
        ("earbuds", "SoundNest Wireless Earbuds", 2250, 3290, 3, "SoundNest", "White", "Bluetooth", "pcs"),
        ("power_bank", "Volt Power Bank, 10000mAh", 1250, 1890, 5, "Volt", "Black", "USB-C", "pcs"),
        ("usb_drive", "Keyline USB Flash Drive, 64GB", 390, 650, 6, "Keyline", "Silver", "USB-A", "pcs"),
    ),
    *_group(
        "orbit", "Electronics", None,
        ("nova_lite", "Orion Nova Lite Smartphone 4GB/64GB", 9250, 11490, 1, "Orion", "Graphite", None, "pcs"),
        ("nova_tab", "Orion Nova Tab 10.1-inch Wi-Fi 128GB", 15100, 18990, 1, "Orion", "Silver", None, "pcs"),
        ("fit_band", "Stride Fit Activity Band", 1150, 1690, 3, "Stride", "Plum", None, "pcs"),
        ("fit_watch", "Stride Pace Smartwatch 1.8-inch", 2450, 3390, 2, "Stride", "Black", None, "pcs"),
    ),
    *_group(
        "home", "Home & Kitchen", "Material",
        ("dish_rack", "Hearth Two-Tier Dish Rack", 1250, 1890, 3, "Hearth", "Silver", "Stainless steel", "pcs"),
        ("cutlery_tray", "Hearth Cutlery Tray, 5 Compartments", 215, 390, 5, "Hearth", "Grey", "Polypropylene", "pcs"),
        ("soap_pump", "Clayhouse Ribbed Soap Dispenser", 320, 550, 4, "Clayhouse", "Ivory", "Ceramic", "pcs"),
        ("fruit_basket", "Hearth Wire Fruit Basket, 28cm", 370, 650, 3, "Hearth", "Black", "Powder-coated steel", "pcs"),
    ),
    *_group(
        "bytewave", "Accessories", "Compatibility",
        ("phone_stand", "Volt Folding Phone Stand", 145, 290, 6, "Volt", "Black", "4 to 7-inch phones", "pcs"),
        ("tablet_stand", "Keyline Adjustable Tablet Stand", 470, 790, 3, "Keyline", "Silver", "7 to 12-inch tablets", "pcs"),
        ("camera_tripod", "Orion Compact Phone Tripod, 1.2m", 525, 890, 3, "Orion", "Black", "Universal phone clamp", "pcs"),
        ("sleeve_156", "Carrywell Laptop Sleeve, 15.6-inch", 520, 950, 4, "Carrywell", "Grey", "15.6-inch laptop", "pcs"),
    ),
    *_group(
        "orbit", "Audio", "Connection",
        ("wired_buds", "SoundNest Solo Wired Earphones", 185, 350, 8, "SoundNest", "Black", "3.5mm", "pcs"),
        ("type_c_buds", "SoundNest Solo USB-C Earphones", 410, 690, 6, "SoundNest", "White", "USB-C", "pcs"),
        ("neckband", "Stride Run Flex Sports Neckband", 780, 1290, 4, "Stride", "Teal", "Bluetooth", "pcs"),
        ("anc_buds", "SoundNest Air ANC Earbuds", 2850, 3990, 2, "SoundNest", "Graphite", "Bluetooth", "pcs"),
        ("studio_cans", "SoundNest Studio Over-Ear Headphones", 1900, 2790, 2, "SoundNest", "Black", "Bluetooth / 3.5mm", "pcs"),
        ("gaming_headset", "Keyline Arena Gaming Headset", 1210, 1790, 3, "Keyline", "Red", "USB-A", "pcs"),
        ("call_headset", "Keyline Meet Office Headset", 790, 1250, 3, "Keyline", "Black", "USB-A", "pcs"),
        ("mini_speaker", "SoundNest Pebble Pocket Speaker", 635, 990, 5, "SoundNest", "Blue", "Bluetooth", "pcs"),
        ("soundbar", "SoundNest Cinema Mini Soundbar, 30W", 3150, 4390, 1, "SoundNest", "Charcoal", "Optical / Bluetooth", "pcs"),
        ("pc_speakers", "Keyline Desktop Stereo Speakers", 595, 950, 3, "Keyline", "Black", "3.5mm", "set"),
        ("clip_mic", "SoundNest Clip-On Lavalier Microphone", 380, 650, 4, "SoundNest", "Black", "3.5mm", "pcs"),
        ("stream_mic", "SoundNest Stream USB Microphone Kit", 1990, 2890, 2, "SoundNest", "Silver", "USB-C", "set"),
    ),
    *_group(
        "bridge", "Computer Peripherals", "Compatibility",
        ("wired_mouse", "Keyline Basic Optical Mouse", 205, 350, 7, "Keyline", "Black", "USB-A", "pcs"),
        ("silent_mouse", "Keyline Quiet Click Bluetooth Mouse", 800, 1290, 4, "Keyline", "Ivory", "Bluetooth", "pcs"),
        ("arena_mouse", "Keyline Arena Gaming Mouse, 6400 DPI", 690, 1090, 3, "Keyline", "Black", "USB-A", "pcs"),
        ("mouse_pad", "Keyline Non-Slip Mouse Pad, 25 x 21cm", 90, 190, 8, "Keyline", "Navy", "Universal", "pcs"),
        ("desk_mat", "Carrywell Felt Desk Mat, 80 x 40cm", 340, 590, 5, "Carrywell", "Charcoal", "Universal", "pcs"),
        ("wired_keyboard", "Keyline Bangla & English USB Keyboard", 480, 790, 5, "Keyline", "Black", "USB-A", "pcs"),
        ("mech_keyboard", "Keyline Tactile Mechanical Keyboard, 87 Keys", 2250, 3190, 2, "Keyline", "Grey", "USB-C", "pcs"),
        ("key_combo", "Keyline Wireless Keyboard & Mouse Combo", 1290, 1890, 4, "Keyline", "Black", "USB receiver", "set"),
        ("numpad", "Keyline Compact Numeric Keypad", 340, 590, 3, "Keyline", "Black", "USB-A", "pcs"),
        ("webcam", "Orion Meet Full HD Webcam", 1550, 2290, 2, "Orion", "Black", "USB-A", "pcs"),
        ("laptop_stand", "Carrywell Folding Aluminium Laptop Stand", 640, 1090, 5, "Carrywell", "Silver", "11 to 16-inch laptops", "pcs"),
        ("usb_hub", "Keyline 4-Port USB 3.0 Hub", 475, 790, 5, "Keyline", "Grey", "USB-A", "pcs"),
    ),
    *_group(
        "bridge", "Networking & Storage", "Specification",
        ("drive_32", "Keyline USB Flash Drive, 32GB", 275, 450, 5, "Keyline", "Black", "USB 3.0", "pcs"),
        ("drive_128", "Keyline USB Flash Drive, 128GB", 700, 1050, 4, "Keyline", "Silver", "USB 3.0", "pcs"),
        ("dual_drive", "Keyline Duo USB-C Flash Drive, 64GB", 590, 890, 4, "Keyline", "Grey", "USB-A / USB-C", "pcs"),
        ("sd_64", "Orion microSD Card, 64GB", 485, 750, 5, "Orion", "Red", "Class 10 U1", "pcs"),
        ("sd_128", "Orion microSD Card, 128GB", 855, 1290, 4, "Orion", "Red", "Class 10 U3", "pcs"),
        ("card_reader", "Keyline SD & microSD Card Reader", 195, 350, 5, "Keyline", "Black", "USB 3.0", "pcs"),
        ("portable_ssd", "Orion Pocket Portable SSD, 512GB", 4190, 5590, 1, "Orion", "Blue", "USB-C 10Gbps", "pcs"),
        ("router_ac", "NetArc Dual-Band Wi-Fi Router AC1200", 1750, 2490, 3, "NetArc", "White", "Wi-Fi 5", "pcs"),
        ("router_ax", "NetArc Gigabit Wi-Fi Router AX1800", 3190, 4290, 2, "NetArc", "Black", "Wi-Fi 6", "pcs"),
        ("repeater", "NetArc Wi-Fi Range Extender N300", 1040, 1590, 3, "NetArc", "White", "2.4GHz", "pcs"),
        ("switch_5", "NetArc 5-Port Gigabit Network Switch", 990, 1450, 2, "NetArc", "Charcoal", "1000Mbps", "pcs"),
        ("lan_cable", "NetArc Cat6 Ethernet Cable, 5m", 155, 290, 6, "NetArc", "Blue", "RJ45", "pcs"),
    ),
    *_group(
        "bytewave", "Power & Charging", "Rating",
        ("cable_2m", "Volt Braided USB-C Cable, 2m", 220, 450, 7, "Volt", "Navy", "60W", "pcs"),
        ("cable_pd", "Volt USB-C to USB-C Laptop Cable, 1.5m", 375, 650, 5, "Volt", "Grey", "100W", "pcs"),
        ("micro_cable", "Volt Micro USB Cable, 1m", 85, 190, 6, "Volt", "White", "2A", "pcs"),
        ("car_charger", "Volt Dual-Port USB Car Charger", 390, 690, 4, "Volt", "Black", "30W", "pcs"),
        ("gan_33", "Volt Swift Mini GaN Charger, 33W", 795, 1250, 5, "Volt", "White", "33W", "pcs"),
        ("gan_65", "Volt Trio GaN Laptop Charger, 65W", 1750, 2590, 3, "Volt", "Graphite", "65W", "pcs"),
        ("wireless_pad", "Volt Wireless Charging Pad", 670, 1090, 3, "Volt", "Black", "15W", "pcs"),
        ("power_20k", "Volt Travel Power Bank, 20000mAh", 1980, 2890, 4, "Volt", "Navy", "22.5W", "pcs"),
        ("router_ups", "NetArc Mini UPS for Router & ONU", 1550, 2250, 4, "NetArc", "Black", "5V / 9V / 12V", "pcs"),
        ("power_strip", "Volt Surge Protector, 4 Sockets, 2m", 540, 890, 6, "Volt", "White", "10A", "pcs"),
        ("extension", "Volt Heavy Duty Extension Board, 5m", 890, 1390, 4, "Volt", "Grey", "13A", "pcs"),
        ("travel_plug", "Volt Universal Travel Plug Adapter", 285, 490, 5, "Volt", "White", "6A", "pcs"),
    ),
    *_group(
        "copper", "Lighting", "Power",
        ("led_7", "Luma LED Bulb, Warm White, 7W", 105, 175, 7, "Luma", "Warm White", "7W", "pcs"),
        ("led_12", "Luma LED Bulb, Daylight, 12W", 140, 225, 8, "Luma", "Daylight", "12W", "pcs"),
        ("led_18", "Luma LED Bulb, Daylight, 18W", 210, 340, 6, "Luma", "Daylight", "18W", "pcs"),
        ("led_backup", "Luma Emergency LED Bulb, 12W", 390, 625, 5, "Luma", "Daylight", "12W", "pcs"),
        ("tube_light", "Luma LED Batten Light, 4ft", 320, 510, 4, "Luma", "Cool White", "20W", "pcs"),
        ("sensor_light", "Luma Motion Sensor Night Light", 260, 450, 4, "Luma", "Warm White", "2W", "pcs"),
        ("reading_light", "Luma Clip-On Reading Light", 310, 550, 5, "Luma", "Mint", "3W", "pcs"),
        ("study_lamp", "Luma Rechargeable Study Lamp", 850, 1350, 4, "Luma", "Navy", "6W", "pcs"),
        ("lantern", "Luma Rechargeable Camping Lantern", 745, 1190, 3, "Luma", "Olive", "8W", "pcs"),
        ("flashlight", "Luma Pocket LED Torch", 340, 560, 5, "Luma", "Black", "5W", "pcs"),
        ("led_strip", "Luma RGB LED Strip Kit, 5m", 520, 890, 3, "Luma", "Multicolor", "24W", "set"),
        ("ring_light", "Luma 10-inch Ring Light with Tripod", 940, 1490, 3, "Luma", "Black", "12W", "set"),
    ),
    *_group(
        "copper", "Fans & Appliances", "Power",
        ("pocket_fan", "Monsoon Rechargeable Hand Fan", 495, 790, 6, "Monsoon", "Mint", "4W", "pcs"),
        ("clip_fan", "Monsoon USB Clip Fan, 6-inch", 795, 1250, 4, "Monsoon", "White", "6W", "pcs"),
        ("desk_fan", "Monsoon Rechargeable Table Fan, 12-inch", 2350, 3290, 3, "Monsoon", "Blue", "22W", "pcs"),
        ("stand_fan", "Monsoon Pedestal Fan, 16-inch", 2890, 3790, 2, "Monsoon", "Black", "55W", "pcs"),
        ("dry_iron", "Hearth Non-Stick Dry Iron", 880, 1290, 3, "Hearth", "Blue", "1000W", "pcs"),
        ("steam_iron", "Hearth Steam Iron with Ceramic Soleplate", 1450, 2090, 2, "Hearth", "Purple", "1600W", "pcs"),
        ("kettle", "Hearth Electric Kettle, 1.8L", 860, 1290, 5, "Hearth", "Silver", "1500W", "pcs"),
        ("rice_cooker", "Hearth Automatic Rice Cooker, 1.8L", 2150, 2990, 3, "Hearth", "White", "700W", "pcs"),
        ("sandwich", "Hearth Sandwich Maker, 2 Slice", 1210, 1790, 3, "Hearth", "Black", "750W", "pcs"),
        ("blender", "Hearth Blender & Grinder, 3 Jars", 2750, 3790, 2, "Hearth", "Silver", "550W", "set"),
        ("air_fryer", "Hearth Digital Air Fryer, 4.5L", 5650, 7490, 1, "Hearth", "Black", "1400W", "pcs"),
        ("induction", "Hearth Single Induction Cooktop", 2650, 3590, 2, "Hearth", "Black", "2000W", "pcs"),
    ),
    *_group(
        "home", "Cookware", "Material",
        ("fry_pan_20", "Hearth Non-Stick Fry Pan, 20cm", 630, 990, 5, "Hearth", "Black", "Aluminium", "pcs"),
        ("fry_pan_26", "Hearth Non-Stick Fry Pan, 26cm", 880, 1350, 4, "Hearth", "Black", "Aluminium", "pcs"),
        ("roti_tawa", "Hearth Flat Roti Tawa, 28cm", 655, 990, 4, "Hearth", "Grey", "Cast iron", "pcs"),
        ("kadai", "Hearth Deep Kadai with Glass Lid, 26cm", 1290, 1890, 4, "Hearth", "Maroon", "Aluminium", "pcs"),
        ("saucepan", "Hearth Milk Pan, 1.5L", 495, 750, 5, "Hearth", "Silver", "Stainless steel", "pcs"),
        ("stockpot", "Hearth Stock Pot with Lid, 5L", 1450, 2090, 2, "Hearth", "Silver", "Stainless steel", "pcs"),
        ("pressure_3", "Hearth Pressure Cooker, 3L", 1690, 2390, 3, "Hearth", "Silver", "Aluminium", "pcs"),
        ("pressure_5", "Hearth Pressure Cooker, 5L", 2090, 2890, 2, "Hearth", "Silver", "Aluminium", "pcs"),
        ("bake_tray", "Hearth Non-Stick Baking Tray, 32cm", 325, 550, 4, "Hearth", "Grey", "Carbon steel", "pcs"),
        ("cake_tin", "Hearth Round Cake Tin, 8-inch", 240, 390, 4, "Hearth", "Silver", "Aluminium", "pcs"),
        ("baking_dish", "Clayhouse Oval Baking Dish, 1.8L", 750, 1190, 3, "Clayhouse", "Ivory", "Stoneware", "pcs"),
        ("soup_pot", "Clayhouse Lidded Casserole, 2.5L", 1160, 1690, 2, "Clayhouse", "Teal", "Ceramic", "pcs"),
    ),
    *_group(
        "meadow", "Kitchen Tools", "Material",
        ("knife", "Leaf & Ladle Chef Knife, 8-inch", 340, 590, 4, "Leaf & Ladle", "Black", "Stainless steel", "pcs"),
        ("peeler", "Leaf & Ladle Swivel Vegetable Peeler", 85, 160, 7, "Leaf & Ladle", "Green", "Stainless steel", "pcs"),
        ("grater", "Leaf & Ladle Four-Sided Box Grater", 225, 375, 4, "Leaf & Ladle", "Silver", "Stainless steel", "pcs"),
        ("chopper", "Leaf & Ladle Manual Pull Chopper, 500ml", 285, 490, 6, "Leaf & Ladle", "Mint", "ABS", "pcs"),
        ("cut_board", "Leaf & Ladle Chopping Board, 35cm", 320, 525, 5, "Leaf & Ladle", "Natural", "Bamboo", "pcs"),
        ("spatula", "Leaf & Ladle Silicone Spatula", 120, 225, 6, "Leaf & Ladle", "Red", "Silicone", "pcs"),
        ("spoon_set", "Leaf & Ladle Cooking Spoon Set (4 pcs)", 290, 490, 4, "Leaf & Ladle", "Natural", "Beech wood", "set"),
        ("whisk", "Leaf & Ladle Balloon Whisk, 25cm", 125, 230, 4, "Leaf & Ladle", "Silver", "Stainless steel", "pcs"),
        ("strainer", "Leaf & Ladle Fine Mesh Tea Strainer", 75, 140, 7, "Leaf & Ladle", "Silver", "Stainless steel", "pcs"),
        ("colander", "Leaf & Ladle Rice Washing Colander", 155, 275, 5, "Leaf & Ladle", "Sage", "Polypropylene", "pcs"),
        ("measure_set", "Leaf & Ladle Measuring Cups & Spoons (8 pcs)", 195, 345, 4, "Leaf & Ladle", "Blue", "Polypropylene", "set"),
        ("kitchen_scale", "Hearth Digital Kitchen Scale, 5kg", 475, 790, 3, "Hearth", "White", "Tempered glass", "pcs"),
    ),
    *_group(
        "meadow", "Food Storage", "Material",
        ("jar_500", "Pantry Clear Airtight Jar, 500ml", 105, 190, 8, "Pantry", "Clear", "PET", "pcs"),
        ("jar_1000", "Pantry Clear Airtight Jar, 1L", 145, 250, 7, "Pantry", "Clear", "PET", "pcs"),
        ("jar_2000", "Pantry Clear Airtight Jar, 2L", 215, 355, 6, "Pantry", "Clear", "PET", "pcs"),
        ("spice_set", "Pantry Spice Jars with Rack (6 pcs)", 460, 790, 5, "Pantry", "Black", "Glass", "set"),
        ("oil_pourer", "Pantry Oil Dispenser, 750ml", 230, 395, 5, "Pantry", "Clear", "Glass", "pcs"),
        ("rice_bin", "Pantry Rice Storage Bin, 10kg", 520, 890, 3, "Pantry", "Cream", "Polypropylene", "pcs"),
        ("fridge_bins", "Pantry Fridge Organizer Bins (3 pcs)", 385, 650, 4, "Pantry", "Clear", "PET", "set"),
        ("freezer_set", "Pantry Stackable Freezer Boxes (5 pcs)", 350, 590, 5, "Pantry", "Teal", "Polypropylene", "set"),
        ("meal_box", "Pantry Glass Meal Prep Box, 840ml", 345, 590, 5, "Pantry", "Clear", "Borosilicate glass", "pcs"),
        ("tiffin", "EverSip Double-Tier Tiffin Carrier, 1.2L", 625, 990, 4, "EverSip", "Silver", "Stainless steel", "pcs"),
        ("lunchbox", "Pantry Kids Lunch Box, 3 Compartments", 230, 390, 5, "Pantry", "Yellow", "Polypropylene", "pcs"),
        ("bag_clips", "Pantry Reusable Bag Clips (10 pcs)", 65, 125, 7, "Pantry", "Multicolor", "Polypropylene", "set"),
    ),
    *_group(
        "eastbay", "Drinkware", "Material",
        ("sport_bottle", "EverSip Flip-Top Sports Bottle, 750ml", 295, 490, 6, "EverSip", "Blue", "Tritan", "pcs"),
        ("water_bottle", "EverSip Carry Bottle, 1L", 190, 320, 7, "EverSip", "Aqua", "Polypropylene", "pcs"),
        ("kids_bottle", "EverSip Kids Straw Bottle, 400ml", 260, 430, 5, "EverSip", "Coral", "Tritan", "pcs"),
        ("steel_bottle", "EverSip Steel Water Bottle, 1L", 455, 725, 5, "EverSip", "Silver", "Stainless steel", "pcs"),
        ("flask_750", "EverSip Thermal Flask, 750ml", 820, 1290, 4, "EverSip", "Navy", "Stainless steel", "pcs"),
        ("travel_mug", "EverSip Insulated Travel Mug, 380ml", 490, 790, 4, "EverSip", "Black", "Stainless steel", "pcs"),
        ("tumbler", "EverSip Handle Tumbler with Straw, 1.2L", 750, 1190, 4, "EverSip", "Rose", "Stainless steel", "pcs"),
        ("tea_cups", "Clayhouse Tea Cups & Saucers (6 pairs)", 1110, 1690, 2, "Clayhouse", "Ivory", "Porcelain", "set"),
        ("coffee_mug", "Clayhouse Speckled Coffee Mug, 350ml", 165, 290, 6, "Clayhouse", "Sage", "Stoneware", "pcs"),
        ("juice_glass", "Clearbrook Juice Glasses, 280ml (6 pcs)", 385, 650, 4, "Clearbrook", "Clear", "Glass", "set"),
        ("pitcher", "Clearbrook Water Jug with Lid, 1.6L", 410, 690, 4, "Clearbrook", "Clear", "Glass", "pcs"),
        ("tea_pot", "Clearbrook Infuser Teapot, 800ml", 540, 890, 3, "Clearbrook", "Clear", "Borosilicate glass", "pcs"),
    ),
    *_group(
        "eastbay", "Bags & Travel", "Material",
        ("daypack", "Carrywell Campus Backpack, 20L", 790, 1290, 4, "Carrywell", "Navy", "Polyester", "pcs"),
        ("work_bag", "Carrywell Office Laptop Backpack, 15.6-inch", 1325, 1990, 3, "Carrywell", "Charcoal", "Polyester", "pcs"),
        ("tote", "Carrywell Market Tote with Zip", 215, 390, 6, "Carrywell", "Natural", "Jute", "pcs"),
        ("sling", "Carrywell Crossbody Sling Bag, 3L", 440, 750, 4, "Carrywell", "Olive", "Nylon", "pcs"),
        ("duffel", "Carrywell Weekend Duffel Bag, 35L", 995, 1490, 3, "Carrywell", "Black", "Polyester", "pcs"),
        ("cable_pouch", "Carrywell Cable Organizer Pouch", 235, 425, 5, "Carrywell", "Grey", "Nylon", "pcs"),
        ("lunch_bag", "Carrywell Insulated Lunch Bag, 6L", 325, 550, 5, "Carrywell", "Mint", "Polyester", "pcs"),
        ("packing_cubes", "Carrywell Travel Packing Cubes (4 pcs)", 485, 790, 3, "Carrywell", "Navy", "Ripstop nylon", "set"),
        ("passport", "Carrywell Passport Wallet", 285, 490, 3, "Carrywell", "Tan", "Synthetic leather", "pcs"),
        ("neck_pillow", "Carrywell Memory Foam Neck Pillow", 490, 790, 3, "Carrywell", "Grey", "Memory foam", "pcs"),
        ("umbrella", "Monsoon Compact Folding Umbrella", 370, 625, 5, "Monsoon", "Navy", "Pongee", "pcs"),
        ("rain_cover", "Monsoon Backpack Rain Cover, 30L", 170, 290, 4, "Monsoon", "Black", "Coated polyester", "pcs"),
    ),
    *_group(
        "loom", "Home Textiles", "Material",
        ("hand_towel", "Loomfield Hand Towel, 16 x 28 inches", 125, 225, 7, "Loomfield", "Sage", "Cotton terry", "pcs"),
        ("bath_towel", "Loomfield Bath Towel, 30 x 60 inches", 420, 690, 5, "Loomfield", "Ivory", "Cotton terry", "pcs"),
        ("tea_towels", "Loomfield Check Tea Towels (3 pcs)", 205, 350, 5, "Loomfield", "Blue", "Cotton", "set"),
        ("cloth_set", "Loomfield Microfiber Cleaning Cloths (4 pcs)", 135, 250, 7, "Loomfield", "Multicolor", "Microfiber", "set"),
        ("apron", "Loomfield Striped Kitchen Apron", 235, 390, 4, "Loomfield", "Navy", "Cotton canvas", "pcs"),
        ("oven_gloves", "Loomfield Quilted Oven Mitts (1 pair)", 190, 325, 4, "Loomfield", "Maroon", "Cotton", "set"),
        ("placemats", "Loomfield Woven Placemats (4 pcs)", 355, 590, 4, "Loomfield", "Natural", "Jute", "set"),
        ("runner", "Loomfield Woven Table Runner, 72-inch", 410, 690, 3, "Loomfield", "Terracotta", "Cotton", "pcs"),
        ("cushion_covers", "Loomfield Block Print Cushion Covers (2 pcs)", 360, 590, 4, "Loomfield", "Indigo", "Cotton", "set"),
        ("pillow_cases", "Loomfield Standard Pillowcases (2 pcs)", 285, 490, 4, "Loomfield", "White", "Cotton", "set"),
        ("queen_sheet", "Loomfield Queen Bedsheet with Pillowcases", 1090, 1690, 3, "Loomfield", "Teal", "Cotton", "set"),
        ("throw", "Loomfield Soft Fleece Throw, 50 x 60 inches", 645, 990, 3, "Loomfield", "Grey", "Polar fleece", "pcs"),
    ),
)
