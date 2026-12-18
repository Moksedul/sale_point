from crm.models import Customer


_ORIGINAL = (
    ("Samira Chowdhury", "01999000101", "samira@sample.test", "House 24, Road 3, Mirpur 10, Dhaka 1216"),
    ("Tanvir Hasan", "01999000102", "tanvir@sample.test", "House 11, Road 8A, Dhanmondi, Dhaka 1209"),
    ("Nusrat Jahan", "01999000103", "nusrat@sample.test", "Sector 4, Uttara, Dhaka 1230"),
    ("Mahmud Rahman", "01999000104", "mahmud@sample.test", "Block C, Banasree, Dhaka 1219"),
    ("Farzana Islam", "01999000105", "farzana@sample.test", "East Nasirabad, Chattogram 4000"),
    ("Imran Hossain", "01999000106", "imran@sample.test", "West Kazipara, Mirpur, Dhaka 1216"),
    ("Tania Sultana", "01999000107", "tania@sample.test", "Shibbari More, Khulna 9100"),
    ("Rafi Ahmed", "01999000108", "rafi@sample.test", "Zindabazar, Sylhet 3100"),
)

_DHAKA = (
    "Kalabagan, Dhaka 1205", "Dhanmondi, Dhaka 1209", "Shyamoli, Dhaka 1207",
    "Mohammadpur, Dhaka 1207", "Kallyanpur, Dhaka 1207", "Lalmatia, Dhaka 1207",
    "Mirpur 11, Dhaka 1216", "Shewrapara, Dhaka 1216", "Pallabi, Dhaka 1216",
    "Banani, Dhaka 1213", "Gulshan 1, Dhaka 1212", "Badda, Dhaka 1212",
    "Sector 7, Uttara, Dhaka 1230", "Sector 12, Uttara, Dhaka 1230",
    "Block D, Bashundhara R/A, Dhaka 1229", "Rampura, Dhaka 1219",
    "Khilgaon, Dhaka 1219", "Shantinagar, Dhaka 1217", "Wari, Dhaka 1203",
)
_REGIONAL = (
    "Agrabad, Chattogram", "Panchlaish, Chattogram", "Chawkbazar, Chattogram",
    "Uposhohor, Sylhet", "Amberkhana, Sylhet", "Sonadanga, Khulna",
    "Boalia, Rajshahi", "Shaheb Bazar, Rajshahi", "Kandirpar, Cumilla",
    "Jhautola, Cumilla", "Chashara, Narayanganj", "Tongi, Gazipur",
    "Chowrasta, Gazipur", "Bogra Road, Barishal", "Jahaj Company More, Rangpur",
    "Charpara, Mymensingh", "Churamonkathi, Jashore", "Thanapara, Kushtia",
)


def customer_pool(rng, manager):
    """Return the eight familiar shoppers followed by 842 new fictional contacts."""
    first_names = (
        "Afsana Aisha Anika Ayesha Bushra Diba Elma Fahmida Faria Farhin Fariha Ishrat "
        "Jannat Lamia Lubna Mahira Maliha Meher Mim Mitu Munira Nadia Nahida Naima "
        "Nazia Nabila Nishi Rafia Raisa Rima Sabrina Sadia Safa Sanjida Sharmin "
        "Sharmeen Sumaiya Tahmina Tasnim Tumpa Zarin Ahsan Adnan Amin Anis Arif Asif "
        "Ashik Bilal Fahim Farhan Faisal Habib Hasan Hridoy Irfan Kamal Khaled "
        "Mahin Masud Mehedi Miraj Mizan Moin Nafis Naim Nasir Nayeem Omar Parvez "
        "Rahat Rakib Rashed Ridwan Rifat Saad Sajid Sakib Salman Shamim Sohel "
        "Tamim Tareq Tuhin Yasin Zubair"
    ).split()
    last_names = (
        "Ahmed Alam Ali Anwar Aziz Bashar Chowdhury Faruque Haque Hasan Hossain "
        "Imam Islam Kabir Kamal Karim Khan Mahmud Malik Mirza Naser Nawaz Noor "
        "Osman Rahman Rashid Reza Siddique Talukder Zaman"
    ).split()
    names = [f"{first} {last}" for first in first_names for last in last_names if first != last]
    count = 850 - len(_ORIGINAL)
    phones = rng.sample(range(1000, 100000), count)
    contacts = list(_ORIGINAL)
    for name, suffix in zip(rng.sample(names, count), phones):
        phone = f"01{rng.choice('3456789')}990{suffix:05d}"
        email = name.lower().replace(" ", ".") + "@riverbend.test"
        area = rng.choice(_DHAKA if rng.random() < 0.7 else _REGIONAL)
        house = rng.randint(1, 125)
        road = rng.randint(1, 22)
        flat = f"Flat {rng.randint(2, 9)}{rng.choice('ABCD')}, " if rng.random() < 0.4 else ""
        contacts.append((name, phone, email, f"{flat}House {house}, Road {road}, {area}"))

    existing = Customer.objects.in_bulk([row[1] for row in contacts], field_name="phone_no")
    customers = [
        existing.get(phone) or Customer(
            name=name, phone_no=phone, email=email, address=f"{address}, Bangladesh", added_by=manager,
        )
        for name, phone, email, address in contacts
    ]
    Customer.objects.bulk_create([customer for customer in customers if customer.pk is None])
    return customers
