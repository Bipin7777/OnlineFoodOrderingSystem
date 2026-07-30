# Online Food Ordering System — College Canteen

A full-stack web application built with **Python (Django)** implementing the
SRS "Online Food Ordering System for College Canteen": student/staff
customers can browse the menu, order food, pay, and track orders; canteen
staff manage the menu and incoming orders; administrators manage users and
view sales reports.

## Tech Stack
- **Backend:** Python 3 + Django 5 (server-rendered MVC, Django ORM)
- **Frontend / UI:** Django templates + Bootstrap 5 (responsive, no separate
  JS build step needed)
- **Database:** SQLite by default (zero setup) — easy to switch to MySQL
  (see below), matching the SRS technical constraint.

## Features implemented (mapped to the SRS)
| SRS Requirement | Where it lives |
|---|---|
| FR1 Register / Login (college ID) | `canteen/views.py::register`, `CanteenLoginView` |
| FR2 View menu | `menu_list`, `food_detail` views + templates |
| FR3 Search food | `menu_list` (search box + category filter) |
| FR4 Cart management | `Cart`, `CartItem` models + `cart_view`, `add_to_cart`, `update_cart_item`, `remove_from_cart` |
| FR5 Place order | `checkout` view |
| FR6 Payment (digital / cash on pickup) | `Payment` model + `CheckoutForm` |
| FR7 Order status tracking | `Order.STATUS_CHOICES`, `order_detail` |
| FR8 Order history | `order_history` |
| FR9 Menu management (staff) | `staff_menu_list/form/delete/toggle` |
| FR10 Order management (staff) | `staff_orders`, `staff_take_order`, status update on `order_detail` |
| Canteen Management login | `CanteenStaffLoginView` (`/staff-login/`), `CanteenStaffLoginForm` |
| FR11 Reports (admin) | `admin_reports` (sales total, orders by status, popular items) |
| User management (admin) | `admin_users`, role & active-status toggles |

Three roles: **Customer** (student/staff), **Canteen Staff**, **Administrator**
— matching the use case diagram's three actors. Only customers self-register;
staff/admin accounts are created via Django admin or the seed script below.

## Project Structure
```
foodorder_system/
├── manage.py
├── requirements.txt
├── seed_data.py                 # optional demo data
├── foodorder_system/            # project settings/urls
└── canteen/                     # the app: models, views, forms, urls, templates
    ├── models.py                 # User, FoodItem, Cart, CartItem, Order, OrderItem, Payment
    ├── views.py
    ├── forms.py
    ├── urls.py
    ├── admin.py
    └── templates/canteen/        # all HTML pages (Bootstrap 5)
```

## Setup & Run (VS Code)

1. **Open the folder** `foodorder_system` in VS Code.

2. **Create and activate a virtual environment** (in the VS Code terminal):
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply migrations** (creates the SQLite database and tables):
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create an administrator account** (so you can access `/admin/` and the
   admin panel), or use the seed script instead:
   ```bash
   python manage.py createsuperuser
   ```
   After creating the superuser, promote it to the `admin` role from the
   Django admin site (`/admin/` → Users → set **role** to *Administrator*).

   **OR**, quickly populate demo staff/admin/customer accounts and sample
   menu items in one go:
   ```bash
   python manage.py shell < seed_data.py
   ```
   This creates:
   - `staff1` / `staffpass123` (Canteen Staff)
   - `admin1` / `adminpass123` (Administrator)
   - `student1` / `studentpass123` (Customer)
   - 63 sample food items across all categories

6. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

7. Open **http://127.0.0.1:8000/** in your browser.
   - Django admin: **http://127.0.0.1:8000/admin/**

## Using the app
- **As a customer:** Register (or log in as `student1`) → Menu → Add to Cart
  → Cart → Checkout → choose payment method → Place Order → track status
  under "My Orders".
- **As canteen staff:** Log in as `staff1` at the dedicated **Canteen
  Management Login** (link in the footer, `/staff-login/`) → "Staff Panel" to
  manage the menu, "Orders" to view student/staff orders. Click **Take
  Order** on a pending order to claim it (this records who is preparing it
  and moves it to "Accepted"), then use "Update Status" to move it through
  Preparing → Ready for Pickup → Completed. Staff can still use the regular
  `/login/` page too — `/staff-login/` simply rejects customer accounts.
- **As admin:** Log in as `admin1` → "Users" to manage accounts/roles,
  "Reports" for sales totals, order breakdown by status, and popular items.

## Switching to MySQL (optional, per SRS technical constraint)
Install the connector: `pip install mysqlclient`, then replace the
`DATABASES` section in `foodorder_system/settings.py` with:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'canteen_db',
        'USER': 'your_mysql_user',
        'PASSWORD': 'your_mysql_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```
Then run `python manage.py migrate` again against the new database.

## Notes
- `DEBUG = True` and a placeholder `SECRET_KEY` are set for local development
  only — change both before any real deployment.
- Uploaded food item images are stored in `media/food_items/`.
- Digital payments are simulated (marked "Paid" immediately); cash on pickup
  is marked "Pending" until the canteen collects payment. Plugging in a real
  payment gateway (e.g. eSewa/Khalti for Nepal) would replace the logic in
  `canteen/views.py::checkout`.
