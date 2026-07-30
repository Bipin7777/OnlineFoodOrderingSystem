"""
Optional helper: populate the database with a few demo food items and a
canteen staff / admin account so you can try the app immediately.

Run with:
    python manage.py shell < seed_data.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'foodorder_system.settings')
django.setup()

from canteen.models import Cart, FoodItem, User  # noqa: E402

# --- Staff account -----------------------------------------------------
if not User.objects.filter(username='staff1').exists():
    staff = User.objects.create_user(
        username='staff1', password='staffpass123',
        first_name='Canteen', last_name='Staff', email='staff1@college.edu',
        role=User.ROLE_STAFF, college_id='STAFF-001',
    )
    print('Created staff user: staff1 / staffpass123')

# --- Admin account -------------------------------------------------------
if not User.objects.filter(username='admin1').exists():
    admin = User.objects.create_user(
        username='admin1', password='adminpass123',
        first_name='Site', last_name='Admin', email='admin1@college.edu',
        role=User.ROLE_ADMIN, college_id='ADMIN-001',
    )
    print('Created admin user: admin1 / adminpass123')

# --- Demo customer ---------------------------------------------------------
if not User.objects.filter(username='student1').exists():
    student = User.objects.create_user(
        username='student1', password='studentpass123',
        first_name='Ram', last_name='Sharma', email='student1@college.edu',
        role=User.ROLE_CUSTOMER, college_id='ACE080BCT023',
    )
    Cart.objects.get_or_create(user=student)
    print('Created student user: student1 / studentpass123')

# --- Demo menu items ---------------------------------------------------
items = [
    # Breakfast
    ('Egg Sandwich', 'Grilled sandwich with boiled egg and veggies.', 80, 'breakfast'),
    ('Plain Paratha', 'Layered pan-fried flatbread served with pickle.', 45, 'breakfast'),
    ('Aloo Paratha', 'Stuffed potato flatbread with butter and curd.', 70, 'breakfast'),
    ('Poha', 'Flattened rice tossed with onion, peanuts and spices.', 55, 'breakfast'),
    ('Chana Sandwich', 'Toasted sandwich with spiced chickpea filling.', 75, 'breakfast'),
    ('Masala Omelette', 'Fluffy omelette with onion, tomato and chili.', 65, 'breakfast'),
    ('Cornflakes with Milk', 'Crunchy cornflakes served with cold milk.', 60, 'breakfast'),
    ('Puri Tarkari', 'Deep-fried puffed bread with potato curry.', 85, 'breakfast'),
    ('Sel Roti with Curd', 'Traditional rice ring bread with sweet curd.', 90, 'breakfast'),
    ('Bread Butter Jam', 'Toasted bread with butter and fruit jam.', 50, 'breakfast'),

    # Lunch / Main Course
    ('Chicken Momo', 'Steamed dumplings served with spicy tomato achar.', 150, 'lunch'),
    ('Veg Momo', 'Steamed vegetable dumplings with tomato achar.', 130, 'lunch'),
    ('Jhol Momo', 'Momo served in a tangy sesame-tomato soup.', 160, 'lunch'),
    ('Veg Chowmein', 'Stir-fried noodles with fresh vegetables.', 120, 'lunch'),
    ('Chicken Chowmein', 'Stir-fried noodles tossed with chicken and veggies.', 160, 'lunch'),
    ('Dal Bhat Tarkari', 'Steamed rice, lentil soup, seasonal vegetable curry and pickle.', 150, 'lunch'),
    ('Chicken Thali Set', 'Rice, chicken curry, dal, vegetable and salad.', 220, 'lunch'),
    ('Veg Thali Set', 'Rice, mixed vegetable curry, dal, papad and salad.', 170, 'lunch'),
    ('Buff Sekuwa', 'Grilled marinated buffalo meat.', 180, 'lunch'),
    ('Chicken Sekuwa', 'Skewered grilled chicken with Nepali spices.', 200, 'lunch'),
    ('Fried Rice (Veg)', 'Wok-tossed rice with vegetables and soy sauce.', 130, 'lunch'),
    ('Fried Rice (Chicken)', 'Wok-tossed rice with chicken, egg and vegetables.', 170, 'lunch'),
    ('Chicken Biryani', 'Fragrant spiced rice layered with tender chicken.', 220, 'lunch'),
    ('Veg Thukpa', 'Tibetan-style noodle soup with mixed vegetables.', 140, 'lunch'),
    ('Chicken Thukpa', 'Tibetan-style noodle soup with shredded chicken.', 170, 'lunch'),
    ('Paneer Butter Masala with Rice', 'Creamy tomato-based paneer curry with steamed rice.', 190, 'lunch'),
    ('Chicken Burger', 'Grilled chicken patty burger with lettuce and mayo.', 150, 'lunch'),
    ('Veg Burger', 'Crispy vegetable patty burger with fresh salad.', 110, 'lunch'),
    ('Cheese Pizza Slice', 'Wood-fired pizza slice topped with mozzarella.', 120, 'lunch'),
    ('Chicken Pizza Slice', 'Wood-fired pizza slice with chicken toppings.', 150, 'lunch'),
    ('Chowmein Chatpate', 'Spicy street-style noodles with a tangy twist.', 100, 'lunch'),

    # Snacks
    ('Samosa', 'Crispy fried pastry with spiced potato filling.', 25, 'snacks'),
    ('Chatpate', 'Puffed rice mixed with spicy tangy seasoning.', 40, 'snacks'),
    ('Pani Puri', 'Crispy hollow puris filled with spiced tangy water.', 60, 'snacks'),
    ('French Fries', 'Crispy golden fried potato sticks.', 90, 'snacks'),
    ('Chicken Pakoda', 'Deep-fried spiced chicken fritters.', 130, 'snacks'),
    ('Vegetable Pakoda', 'Deep-fried mixed vegetable fritters.', 70, 'snacks'),
    ('Chana Chatpate', 'Spiced boiled chickpeas with onion and lemon.', 45, 'snacks'),
    ('Spring Roll', 'Crispy rolls stuffed with vegetables.', 85, 'snacks'),
    ('Chicken Lollipop', 'Spicy fried chicken drumettes.', 160, 'snacks'),
    ('Buff Chhoila', 'Spiced grilled buffalo meat salad, Newari style.', 190, 'snacks'),
    ('Aloo Chop', 'Deep-fried spiced potato patties.', 40, 'snacks'),
    ('Popcorn (Salted)', 'Freshly popped salted popcorn.', 35, 'snacks'),

    # Beverages
    ('Masala Tea', 'Hot spiced milk tea.', 30, 'beverages'),
    ('Black Tea', 'Classic hot black tea.', 20, 'beverages'),
    ('Cold Coffee', 'Chilled coffee with milk and ice.', 90, 'beverages'),
    ('Hot Coffee', 'Freshly brewed hot coffee with milk.', 70, 'beverages'),
    ('Lemon Iced Tea', 'Refreshing chilled tea with lemon.', 60, 'beverages'),
    ('Fresh Lime Soda', 'Sparkling soda with fresh lime and mint.', 55, 'beverages'),
    ('Mango Lassi', 'Thick yogurt shake blended with mango pulp.', 80, 'beverages'),
    ('Plain Lassi', 'Sweetened chilled yogurt drink.', 65, 'beverages'),
    ('Mineral Water (1L)', 'Packaged drinking water, 1 litre bottle.', 25, 'beverages'),
    ('Soft Drink Can', 'Chilled carbonated soft drink, 330ml can.', 60, 'beverages'),
    ('Chocolate Milkshake', 'Creamy chilled milkshake with chocolate syrup.', 100, 'beverages'),
    ('Orange Juice', 'Freshly squeezed orange juice.', 75, 'beverages'),

    # Dessert
    ('Fruit Salad', 'Fresh seasonal fruit bowl.', 70, 'dessert'),
    ('Gulab Jamun (2 pcs)', 'Soft milk dumplings soaked in sugar syrup.', 60, 'dessert'),
    ('Chocolate Brownie', 'Warm fudgy brownie served with chocolate drizzle.', 90, 'dessert'),
    ('Vanilla Ice Cream', 'Two scoops of classic vanilla ice cream.', 80, 'dessert'),
    ('Chocolate Ice Cream', 'Two scoops of rich chocolate ice cream.', 85, 'dessert'),
    ('Rasbari (2 pcs)', 'Soft cheese balls soaked in cardamom syrup.', 65, 'dessert'),
    ('Kheer', 'Creamy rice pudding garnished with nuts.', 70, 'dessert'),
    ('Chocolate Donut', 'Soft donut glazed with chocolate frosting.', 55, 'dessert'),
]
for name, desc, price, category in items:
    FoodItem.objects.get_or_create(
        name=name,
        defaults={'description': desc, 'price': price, 'category': category, 'availability': True},
    )

print(f'Total food items in menu: {FoodItem.objects.count()}')
print('Seed data ready.')
