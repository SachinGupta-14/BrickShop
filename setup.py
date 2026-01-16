#!/usr/bin/env python
"""
Setup script for BrickShop
Run: python setup.py
"""

import os
import sys
import django
from django.core.management import execute_from_command_line


def setup_project():
    """Main setup function"""
    print("🚀 Setting up BrickShop...")

    # Add project to Python path
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "brickshop.settings")

    try:
        django.setup()
        print("✓ Django setup successful")
    except Exception as e:
        print(f"✗ Django setup failed: {e}")
        return

    # Import models after Django setup
    from django.contrib.auth.models import User
    from store.models import Brick, UserProfile, Offer

    # 1. Run migrations
    print("\n📦 Running migrations...")
    try:
        os.system("python manage.py makemigrations")
        os.system("python manage.py migrate")
        print("✓ Migrations completed")
    except Exception as e:
        print(f"✗ Migration error: {e}")
        return

    # 2. Create superuser
    print("\n👑 Creating admin user...")
    if not User.objects.filter(username="admin").exists():
        try:
            admin = User.objects.create_superuser(
                username="admin", email="admin@brickshop.com", password="admin123"
            )
            UserProfile.objects.create(user=admin)
            print("✓ Created admin user:")
            print("  Username: admin")
            print("  Password: admin123")
            print("  Email: admin@brickshop.com")
        except Exception as e:
            print(f"✗ Failed to create admin: {e}")
    else:
        print("✓ Admin user already exists")

    # 3. Create test user
    print("\n👤 Creating test user...")
    if not User.objects.filter(username="test").exists():
        try:
            test_user = User.objects.create_user(
                username="test", email="test@brickshop.com", password="test123"
            )
            UserProfile.objects.create(user=test_user)
            print("✓ Created test user:")
            print("  Username: test")
            print("  Password: test123")
            print("  Email: test@brickshop.com")
        except Exception as e:
            print(f"✗ Failed to create test user: {e}")
    else:
        print("✓ Test user already exists")

    # 4. Create sample bricks
    print("\n🧱 Creating sample bricks...")
    bricks_data = [
        {
            "name": "Premium Clay Brick",
            "brick_type": "clay",
            "price_per_1000": 8500.00,
            "stock": 50000,
            "description": "High-quality clay bricks perfect for residential construction. Durable and weather-resistant.",
            "discount_percent": 10.00,
            "is_featured": True,
        },
        {
            "name": "Concrete Hollow Brick",
            "brick_type": "hollow",
            "price_per_1000": 7500.00,
            "stock": 30000,
            "description": "Lightweight concrete hollow bricks for partition walls. Excellent thermal insulation.",
            "discount_percent": 0,
            "is_featured": True,
        },
        {
            "name": "Fly Ash Brick",
            "brick_type": "fly_ash",
            "price_per_1000": 6800.00,
            "stock": 40000,
            "description": "Eco-friendly fly ash bricks with excellent strength. Made from industrial waste.",
            "discount_percent": 15.00,
            "is_featured": False,
        },
        {
            "name": "Paver Block",
            "brick_type": "paver",
            "price_per_1000": 12000.00,
            "stock": 20000,
            "description": "Decorative paver blocks for pathways and driveways. Various colors available.",
            "discount_percent": 5.00,
            "is_featured": True,
        },
        {
            "name": "Red Clay Brick",
            "brick_type": "clay",
            "price_per_1000": 7200.00,
            "stock": 35000,
            "description": "Traditional red clay bricks. Classic look with modern durability.",
            "discount_percent": 8.00,
            "is_featured": False,
        },
        {
            "name": "Solid Concrete Brick",
            "brick_type": "concrete",
            "price_per_1000": 9500.00,
            "stock": 25000,
            "description": "Solid concrete bricks for heavy construction. Maximum strength and durability.",
            "discount_percent": 12.00,
            "is_featured": True,
        },
    ]

    bricks_created = 0
    for brick_data in bricks_data:
        if not Brick.objects.filter(name=brick_data["name"]).exists():
            try:
                Brick.objects.create(**brick_data)
                bricks_created += 1
                print(f"  ✓ {brick_data['name']}")
            except Exception as e:
                print(f"  ✗ Failed to create {brick_data['name']}: {e}")
        else:
            print(f"  ⚡ {brick_data['name']} (already exists)")

    print(f"✓ Created {bricks_created} new bricks")

    # 5. Create sample offer
    print("\n🎁 Creating sample offers...")
    offers_data = [
        {
            "title": "Welcome Discount",
            "description": "Special welcome discount for new customers",
            "discount_percent": 15.00,
            "code": "WELCOME15",
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "is_active": True,
        },
        {
            "title": "Bulk Order Special",
            "description": "Special discount for orders above 50,000 bricks",
            "discount_percent": 20.00,
            "code": "BULK20",
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "is_active": True,
        },
    ]

    from datetime import datetime

    offers_created = 0
    for offer_data in offers_data:
        if not Offer.objects.filter(code=offer_data["code"]).exists():
            try:
                # Convert date strings to date objects
                offer_data["start_date"] = datetime.strptime(
                    offer_data["start_date"], "%Y-%m-%d"
                ).date()
                offer_data["end_date"] = datetime.strptime(
                    offer_data["end_date"], "%Y-%m-%d"
                ).date()

                offer = Offer.objects.create(**offer_data)

                # Add all bricks to this offer
                all_bricks = Brick.objects.all()
                offer.applicable_bricks.set(all_bricks)

                offers_created += 1
                print(f"  ✓ {offer_data['title']} ({offer_data['code']})")
            except Exception as e:
                print(f"  ✗ Failed to create {offer_data['title']}: {e}")
        else:
            print(f"  ⚡ {offer_data['title']} (already exists)")

    print(f"✓ Created {offers_created} new offers")

    # 6. Create static and media directories
    print("\n📁 Creating directories...")
    directories = ["static/images", "media/bricks", "media/profile_pics"]

    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"  ✓ Created {directory}/")
        except Exception as e:
            print(f"  ✗ Failed to create {directory}: {e}")

    # 7. Summary
    print("\n" + "=" * 50)
    print("✅ SETUP COMPLETED SUCCESSFULLY!")
    print("=" * 50)

    print("\n📊 SUMMARY:")
    print(f"  Users: {User.objects.count()}")
    print(f"  Bricks: {Brick.objects.count()}")
    print(f"  Offers: {Offer.objects.count()}")

    print("\n🔑 LOGIN CREDENTIALS:")
    print("  Admin Panel: http://127.0.0.1:8000/admin")
    print("    Username: admin")
    print("    Password: admin123")

    print("\n  Test User:")
    print("    Username: test")
    print("    Password: test123")

    print("\n🚀 NEXT STEPS:")
    print("  1. Start the server: python manage.py runserver")
    print("  2. Open browser: http://127.0.0.1:8000")
    print("  3. Login with test credentials")
    print("  4. Start adding bricks to wishlist!")

    print("\n💡 TIPS:")
    print("  - Check the admin panel at /admin for full control")
    print("  - Add more bricks through the admin panel")
    print("  - Test wishlist functionality by clicking heart icons")
    print("  - Test ordering system with the sample bricks")
    print("=" * 50)


if __name__ == "__main__":
    try:
        setup_project()
    except KeyboardInterrupt:
        print("\n\n⚠️ Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Setup failed with error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
