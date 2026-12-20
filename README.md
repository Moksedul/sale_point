# Sale Point

## Run the client demo

SQLite files stay on your machine. To create a fresh local demo, run these commands in the project's Python environment.

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Open [Sale Point](http://127.0.0.1:8000/) and sign in as `demo` with password `DemoOnly-2026!`. The seed command creates 168 products across 15 categories, 850 fictional customers, 8 suppliers, purchases, expenses and 365 days of orders in BDT.

## Walkthrough

1. Open [Dashboard](http://127.0.0.1:8000/dashboard/) and select **Last 12 months** to see sales, purchases, expenses and profit.
2. In **Sales → New Order**, enter `01999000101` and leave the phone field to load Samira Chowdhury. Add `DEMO-100001` (Nova X5 smartphone) and `DEMO-100008` (Volt USB-C cable) using the barcode field.
3. In **Sales → Orders List**, open an order to show payment details. Choose a pending order and note the product quantities.
4. Compare **Stock → Inventory (History)** before and after confirming the pending order.

To regenerate the demo, run `python manage.py seed_demo_data --reset`. This clears all rows, including accounts and business settings, before loading the new sample data.
