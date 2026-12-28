import os
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from random import Random

from barcode.upc import UniversalProductCodeA
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management import BaseCommand, call_command
from django.core.management.base import CommandError
from django.db import transaction
from django.db.models import Max, Min

from crm.models import Customer
from finance.models import Expanse, Investment, Investor
from purchase.models import Purchase, PurchaseItem, Supplier
from sale.models import Order, OrderItem, OrderPayment, OrderRefund
from setting.models import (
    Attribute, AttributeValue, Business, Currency, DeliveryVendor, PaymentMethod,
    Product, ProductAttributeValue, ProductCategory, Unit,
)
from stock.models import StockEntry, StockInventory

from ._demo_catalog import PRODUCTS, SUPPLIERS
from ._demo_customers import customer_pool

SHOP = "Riverbend Home & Tech"
BUSINESS_APPS = ("crm", "finance", "purchase", "report", "sale", "setting", "stock")
PAYMENTS = ("Cash", "bKash", "Nagad", "Card", "Bank Transfer")
COURIERS = ("Pathao Courier", "Steadfast Courier", "RedX")


@dataclass
class Lot:
    stock: StockEntry
    free: int  # Units still offered in the order form after reservations.


class Command(BaseCommand):
    help = "Load a year of fictional Riverbend retail activity ending today."

    def add_arguments(self, parser):
        mode = parser.add_mutually_exclusive_group()
        mode.add_argument("--reset", action="store_true", help="Clear all database rows first.")
        mode.add_argument("--extend", action="store_true", help="Expand the original 12-product demo in place.")

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            call_command("flush", interactive=False, verbosity=0)
        elif options["extend"]:
            if not (
                Business.objects.count() == 1
                and set(Product.objects.values_list("barcode", flat=True)) == {f"DEMO-{n}" for n in range(100001, 100013)}
                and Order.objects.filter(comments="Demo order record.").count() == 13
                and Purchase.objects.filter(remarks__startswith="Demo stock replenishment").count() == 3
            ):
                raise CommandError("--extend requires the original starter products, orders and purchases.")
        elif any(model.objects.exists() for model in (Business, Product, Customer, Order)):
            raise CommandError("Database already populated. Use --extend for the starter demo or --reset to clear it.")

        self.rng = Random(20261219)
        self.now = datetime.now()
        self.today = self.now.date()
        self.start = self.today - timedelta(days=364)
        self.setup_shop(options["extend"])
        self.load_catalog()
        self.load_finances()
        self.load_year()

        self.stdout.write(self.style.SUCCESS(f"{Business.objects.get()} | {self.start} through {self.today}"))
        for model in (ProductCategory, Product, Customer, Supplier, Purchase, StockEntry,
                      Order, OrderItem, OrderPayment, OrderRefund, Expanse, Investment):
            self.stdout.write(f"  {model.__name__}: {model.objects.count()}")
        active = Order.objects.filter(confirmed=True, canceled=False, returned=False)
        self.stdout.write(
            f"  Net orders: {active.count()}, pending: {Order.objects.filter(confirmed=False, canceled=False).count()}, "
            f"canceled: {Order.objects.filter(canceled=True).count()}, returned: {Order.objects.filter(returned=True).count()}"
        )
        if not options["extend"]:
            self.stdout.write("Demo login: demo / DemoOnly-2026!")

    def at(self, day, hour=9, minute=0):
        return min(datetime.combine(day, time(hour, minute)), self.now)

    def setup_shop(self, extend):
        User = get_user_model()
        if extend:
            self.manager = User.objects.get(username="demo")
        else:
            self.manager = User.objects.create_superuser(
                username="demo", email="demo@riverbend.example", password="DemoOnly-2026!",
                first_name="Store", last_name="Manager",
            )
            Business.objects.create(
                business_name=SHOP, address="House 18, Road 7, Dhanmondi, Dhaka 1209, Bangladesh",
                phone_no="+880 2 5500 0100", email="hello@riverbend.example",
            )
        self.manager.date_joined = self.at(self.start, 8)
        self.manager.save(update_fields=["date_joined"])
        cashier = User.objects.create_user(
            username="cashier", password=os.getenv("DEMO_CASHIER_PASSWORD") or None, first_name="Cashier",
            date_joined=self.manager.date_joined, is_staff=False, is_superuser=False,
        )
        cashier.user_permissions.set(Permission.objects.filter(content_type__app_label__in=BUSINESS_APPS))

        # These inactive cashiers are only used for attribution.
        self.staff = [self.manager] + [
            User.objects.create_user(
                username=f"cashier.{first.lower()}", first_name=first, last_name=last,
                date_joined=self.manager.date_joined, is_active=False,
            )
            for first, last in (("Mahi", "Karim"), ("Rayan", "Khan"), ("Nila", "Saha"))
        ]
        self.methods = {name: PaymentMethod.objects.get_or_create(payment_method_name=name)[0]
                        for name in PAYMENTS}
        self.vendors = {name: DeliveryVendor.objects.get_or_create(vendor_name=name)[0]
                        for name in (*COURIERS, "Store Pickup")}
        self.suppliers = {}
        for n, (key, (contact, name, email, address)) in enumerate(SUPPLIERS.items(), start=101):
            self.suppliers[key], _ = Supplier.objects.get_or_create(
                supplier_business_name=name, supplier_phone=f"+880 1900 000 {n}",
                defaults=dict(supplier_name=contact, supplier_email=email, address=address),
            )
        self.customers = customer_pool(self.rng, self.manager)

    def load_catalog(self):
        currency, _ = Currency.objects.get_or_create(currency_name="BDT")
        units = {u: Unit.objects.get_or_create(unit_name=u)[0] for u in ("pcs", "set")}
        categories = {}
        values = {}
        self.products = {}
        rows = list(enumerate(PRODUCTS, start=1))
        self.rng.shuffle(rows)  # Show a variety of categories on the first inventory page.
        for n, item in rows:
            if item.category not in categories:
                categories[item.category], _ = ProductCategory.objects.get_or_create(category_name=item.category)
            category = categories[item.category]
            barcode = f"DEMO-{100000 + n}" if n <= 12 else str(UniversalProductCodeA(f"20000{n:06}"))
            product, created = Product.objects.get_or_create(
                barcode=barcode,
                defaults=dict(product_name=item.name, category=category, unit=units[item.unit], currency=currency),
            )
            self.products[item.key] = product
            if not created:
                continue
            for name, value in item.attributes.items():
                if (name, value) not in values:
                    attr, _ = Attribute.objects.get_or_create(attribute_name=name)
                    values[name, value], _ = AttributeValue.objects.get_or_create(attribute=attr, value=value)
                option = values[name, value]
                category.attributes.add(option.attribute)
                ProductAttributeValue.objects.create(
                    product=product, attribute_name=option.attribute, attribute_value=option,
                )

    def load_finances(self):
        owner, _ = Investor.objects.get_or_create(
            investor_name="Riverbend Retail Partners", phone_no="+880 1900 000 201",
        )
        partner, _ = Investor.objects.get_or_create(investor_name="Nadia Karim", phone_no="+880 1900 000 202")
        opening, _ = Investment.objects.get_or_create(
            invested_by=owner, remarks="Opening capital for shop fit-out and initial inventory.",
            defaults=dict(amount=650000, added_by=self.manager),
        )
        opening.date = self.start
        opening.save()
        Investment.objects.create(
            invested_by=owner, date=self.start, amount=1800000, added_by=self.manager,
            remarks="Inventory budget for electronics, homeware and accessories.",
        )
        Investment.objects.get_or_create(
            invested_by=partner, remarks="Additional working capital for the holiday season.",
            defaults=dict(date=self.today - timedelta(days=32), amount=120000, added_by=self.manager),
        )
        expenses = {
            2: ("Shop rent", 42000, 0, "Dhanmondi showroom"),
            6: ("Electricity", 6500, 3200, "Shop lighting and air conditioning"),
            9: ("Internet and phone", 2300, 500, "Broadband and order hotline"),
            13: ("Packaging supplies", 3600, 3000, "Mailers, bubble wrap and cartons"),
            17: ("Supplier transport", 2800, 1700, "Inbound freight to showroom"),
            21: ("Advertising", 6500, 4800, "Catalog photography and social ads"),
            25: ("Staff salaries", 56000, 0, "Three shop assistants"),
            28: ("Shop supplies", 850, 1200, "Receipt rolls, labels and stationery"),
        }
        existing = {(d.year, d.month, name) for d, name in Expanse.objects.values_list("date", "descriptions")}
        for offset in range(365):
            day = self.start + timedelta(days=offset)
            if day.day not in expenses:
                continue
            name, base, extra, note = expenses[day.day]
            if (day.year, day.month, name) not in existing:
                Expanse.objects.create(
                    descriptions=name, date=day, amount=base + self.rng.randrange(0, extra + 1, 50),
                    remarks=f"{note}, {day:%B %Y}", added_by=self.manager,
                )
        for model in (Expanse, Investment):
            records = list(model.objects.all())
            for record in records:
                record.added_time = record.updated_time = self.at(record.date, 8 if model is Investment else 14)
            model.objects.bulk_update(records, ["added_time", "updated_time"])

    def opening_stock(self):
        # Starter orders already consumed part of these lots. Reserve their lines
        # and move the original receipts ahead of all sales they supply.
        self.lots = defaultdict(list)
        for purchase in Purchase.objects.filter(remarks__startswith="Demo stock replenishment"):
            Purchase.objects.filter(pk=purchase.pk).update(
                date=self.start, added_time=self.at(self.start), updated_time=self.at(self.start),
                remarks="Opening stock for Dhanmondi showroom.",
            )
            for stock in StockEntry.objects.select_related("purchase_item").filter(purchase_item__purchase=purchase):
                self.lots[stock.purchase_item.product_id].append(Lot(stock, int(stock.real_time_quantity)))
                StockEntry.objects.filter(pk=stock.pk).update(
                    max_sale_rate=stock.min_sale_rate, min_sale_rate=round(stock.min_sale_rate * 0.95),
                )
        for order in Order.objects.filter(comments="Demo order record."):
            placed = self.at(order.order_date, 12, order.pk % 60)
            Order.objects.filter(pk=order.pk).update(time_stamp=placed, time_updated=placed, comments=None)

    def replenish(self, day):
        # Consolidate low stock into supplier orders every two weeks.
        restock = defaultdict(list)
        if day == self.today:
            return
        offset = (day - self.start).days
        delivery_days = {supplier for i, supplier in enumerate(SUPPLIERS) if offset % 14 == i}
        for item in PRODUCTS:
            if day not in (self.start, self.today - timedelta(days=1)) and item.supplier not in delivery_days:
                continue
            lots = self.lots[self.products[item.key].pk]
            if sum(lot.free for lot in lots) <= 2 + item.popularity // 2:
                restock[item.supplier].append(item)
        for key, items in restock.items():
            supplier = self.suppliers[key]
            received = self.at(day, 9, self.rng.randrange(50))
            purchase = Purchase.objects.create(
                supplier=supplier, date=day, added_by=self.manager, initial_payment=0,
                remarks=f"Delivery note {key.upper()}-{day:%y%m%d}",
            )
            total = 0
            for item in items:
                product = self.products[item.key]
                units = self.rng.randint(3, 6) + item.popularity
                cost = round(item.cost * self.rng.uniform(0.97, 1.03))
                line = PurchaseItem.objects.create(purchase=purchase, product=product, quantity=units, price=cost)
                stock = StockEntry.objects.create(
                    purchase_item=line, added_by=self.manager, remaining_qty=units,
                    min_sale_rate=round(item.retail * 0.95), max_sale_rate=item.retail,
                )
                self.lots[product.pk].append(Lot(stock, units))
                total += line.amount
            paid = total
            if (self.today - day).days < 21 and self.rng.random() < 0.65:
                paid = round(total * self.rng.choice((0.5, 0.75)))
            Purchase.objects.filter(pk=purchase.pk).update(
                initial_payment=paid, added_time=received, updated_time=received,
            )

    def basket(self, pool):
        # Most visitors buy one item. Add-ons tend to come from the same department.
        size = self.rng.choices((1, 2, 3, 4), weights=(48, 34, 14, 4))[0]
        available = [p for p in pool if self.lots[self.products[p.key].pk]]
        items = []
        while available and len(items) < size:
            choices = available
            if items and self.rng.random() < 0.6:
                choices = [p for p in available if p.category == items[0].category] or available
            item = self.rng.choice(choices)
            items.append(item)
            available = [p for p in available if p.key != item.key]
        lines = []
        for item in items:
            product = self.products[item.key]
            lots = self.lots[product.pk]
            lot = lots[0]
            count = 1
            if item.retail < 1500 and self.rng.random() < 0.2:
                count = min(lot.free, self.rng.choice((2, 2, 2, 3)))
            lot.free -= count
            if not lot.free:
                lots.pop(0)
            lines.append(OrderItem(product=product, product_stock=lot.stock, price=item.retail, quantity=count))
        return lines

    def load_year(self):
        self.opening_stock()
        regulars = 8
        for offset in range(365):
            day = self.start + timedelta(days=offset)
            self.replenish(day)
            summer = 4 <= day.month <= 9
            seasonal = {"Fans & Appliances", "Drinkware"} if summer else {"Home Textiles", "Cookware"}
            pool = [p for p in PRODUCTS for _ in range(p.popularity + (2 if p.category in seasonal else 0))]
            volume = self.rng.randint(4, 10) + offset // 100
            if day.weekday() in (4, 5):
                volume += self.rng.randint(2, 5)
            if day.month in (3, 11, 12):
                volume += self.rng.randint(2, 4)
            if day == self.today:
                volume = 4
            minutes = sorted(self.rng.sample(range(10 * 60, 21 * 60), volume))
            for index, minute in enumerate(minutes):
                if regulars < len(self.customers) and self.rng.random() < 0.27:
                    customer = self.customers[regulars]
                    regulars += 1
                else:
                    customer = self.customers[self.rng.randrange(regulars)]
                placed = self.at(day, *divmod(minute, 60))
                if day == self.today and self.now.hour < 10:
                    placed = datetime.combine(day, time.min) + (self.now - datetime.combine(day, time.min)) * (index + 1) / volume
                self.sale(placed, index, customer, self.basket(pool))
        self.date_records()

    def sale(self, placed, index, customer, lines):
        rng = self.rng
        day = placed.date()
        age = (self.today - day).days
        if age == 0:
            status = ("paid", "processing", "deposit", "pending")[index]
        elif age <= 3 and index == 0:
            status = {1: "pending", 2: "canceled", 3: "returned"}[age]
        else:
            status = rng.choices(("paid", "returned", "canceled"), weights=(96, 2, 2))[0]
            if status == "returned" and age < 3:
                status = "paid"
            if age < 3 and index in (2, 3):
                status = "processing"
        returned = status == "returned"
        canceled = status == "canceled"
        delivered = status in ("paid", "returned")
        local = "Dhaka" in customer.address
        pickup = local and delivered and rng.random() < 0.55
        vendor = "Store Pickup" if pickup else rng.choice(COURIERS)
        delivery = 0 if pickup or canceled else (70 if local else 130)
        subtotal = sum(line.amount for line in lines)
        discount = min(400, subtotal // 200 * 10) if subtotal >= 1000 and rng.random() < 0.23 else 0
        total = subtotal + delivery - discount
        paid = total if delivered else 0
        if status == "deposit" or (status == "processing" and rng.random() < 0.5):
            paid = total // 2
        seller = rng.choice(self.staff)
        order = Order.objects.create(
            customer=customer, added_by=seller, order_date=day,
            delivery_vendor=self.vendors[vendor], delivery_id=f"RB-{day:%y%m%d}-{index + 1:03d}",
            delivery_charge=delivery, delivery_charge_paid=max(0, delivery - 10) if delivered else 0,
            delivered=delivered, paid=paid == total, discount=discount,
            canceled=canceled, returned=returned,
            cancel_reason=rng.choice(("Duplicate order", "Customer requested cancellation")) if canceled else None,
            return_reason=rng.choice(("Unopened gift returned", "Incorrect model ordered")) if returned else None,
        )
        for line in lines:
            line.order_no = order
        OrderItem.objects.bulk_create(lines)
        if status != "pending":
            # Use the normal confirmation path so stock and inventory flags agree.
            order.confirmed = True
            order.save()
        updated = placed
        if paid:
            method = rng.choices(PAYMENTS, weights=(42, 30, 10, 15, 3))[0]
            if paid < total:
                method = "bKash"
            if not returned and paid == total and paid > 1500 and rng.random() < 0.09:
                deposit = paid // 500 * 100
                via = "Nagad" if method == "bKash" else "bKash"
                OrderPayment.objects.create(order=order, payment_method=self.methods[via], paid_amount=deposit)
                paid -= deposit
            OrderPayment.objects.create(order=order, payment_method=self.methods[method], paid_amount=paid)
            if returned:
                updated = placed + timedelta(days=rng.randint(1, min(age, 5)))
                updated = min(updated, self.now)
                refund = OrderRefund.objects.create(
                    order=order, refund_method=self.methods[method], refund_amount=paid,
                    refund_date=updated.date(), added_by=self.manager,
                )
                OrderRefund.objects.filter(pk=refund.pk).update(time_stamp=updated, time_updated=updated)
        Order.objects.filter(pk=order.pk).update(time_stamp=placed, time_updated=updated)

    def date_records(self):
        # Django sets auto_now[_add] at insertion time. Match the historical
        # timestamps shown in the shop's stock and customer screens.
        customers = list(Customer.objects.annotate(first=Min("order__time_stamp"), last=Max("order__time_stamp")))
        for customer in customers:
            customer.time_stamp = customer.first or self.now
            customer.updated_time = customer.last or self.now
        Customer.objects.bulk_update(customers, ["time_stamp", "updated_time"])

        stocks = list(StockEntry.objects.select_related("purchase_item__purchase").annotate(
            last_order=Max("orderitem__order_no__time_updated"),
        ))
        inventory = {row.product_id: row for row in StockInventory.objects.all()}
        for row in inventory.values():
            row.time_stamp = row.time_updated = self.at(self.start, 8)
        for stock in stocks:
            stock.time_stamp = stock.purchase_item.purchase.added_time
            stock.time_updated = stock.last_order or stock.time_stamp
            row = inventory[stock.purchase_item.product_id]
            row.time_updated = max(row.time_updated, stock.time_updated)
        StockEntry.objects.bulk_update(stocks, ["time_stamp", "time_updated"])
        StockInventory.objects.bulk_update(inventory.values(), ["time_stamp", "time_updated"])
