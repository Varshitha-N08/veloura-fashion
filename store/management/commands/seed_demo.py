from django.core.management.base import BaseCommand
from django.utils.text import slugify
from store.models import Category, Product


class Command(BaseCommand):
    help = "Create or refresh the Veloura fashion and lifestyle demo catalog"

    def handle(self, *args, **kwargs):
        # Tech and Home are intentionally omitted from the storefront.
        # Existing legacy rows are left untouched to protect historical orders.
        names = ["Women", "Men", "Kids", "Footwear", "Accessories", "Beauty", "Indie Store"]
        cats = {
            name: Category.objects.get_or_create(
                name=name, defaults={"slug": slugify(name)}
            )[0]
            for name in names
        }

        # name, brand, category, price, sizes, color, Unsplash photo id
        products = [
            # Women
            ("Relaxed Cotton Shirt", "H&M", "Women", 1299, "S,M,L,XL", "Ivory", "1598554747436-c9293d6a588f"),
            ("Floral Midi Dress", "Veloura", "Women", 2199, "S,M,L,XL", "Floral", "1495385794356-15371f348c31"),
            ("Everyday Straight Jeans", "GAP", "Women", 1899, "26,28,30,32", "Blue", "1541099649105-f69ad21f3246"),
            ("Soft Knit Cardigan", "ASOS", "Women", 1799, "S,M,L,XL", "Beige", "1576566588028-4147f3842f27"),
            ("Printed Co-ord Set", "Veloura", "Women", 2499, "S,M,L,XL", "Multi", "1483985988355-763728e1935b"),

            # Men
            ("Classic Denim Jacket", "GAP", "Men", 2499, "S,M,L,XL", "Blue", "1516826957135-700dedea698c"),
            ("Oxford Casual Shirt", "H&M", "Men", 1499, "S,M,L,XL", "White", "1598033129183-c4f50c736f10"),
            ("Essential Crew Neck Tee", "Superdry", "Men", 899, "S,M,L,XL", "Black", "1521572163474-6864f9cf17ab"),
            ("Slim Fit Chinos", "Veloura", "Men", 1699, "30,32,34,36", "Olive", "1473966968600-fa801b869a1a"),
            ("Lightweight Hoodie", "Adidas", "Men", 1999, "S,M,L,XL", "Grey", "1556821840-3a63f95609a7"),

            # Kids
            ("Kids Graphic Tee", "Private Label", "Kids", 699, "2Y,4Y,6Y,8Y", "Yellow", "1503919005314-30d93d07d823"),
            ("Denim Dungarees", "Veloura Kids", "Kids", 1199, "2Y,4Y,6Y,8Y", "Blue", "1519238263530-99bdd11df2ea"),
            ("Printed Cotton Dress", "Mini Edit", "Kids", 999, "2Y,4Y,6Y,8Y", "Pink", "1518831959646-742c3a14ebf7"),
            ("Everyday Joggers", "Veloura Kids", "Kids", 799, "2Y,4Y,6Y,8Y", "Grey", "1503919005314-30d93d07d823"),

            # Footwear
            ("Everyday Sneakers", "Puma", "Footwear", 2999, "6,7,8,9,10", "White", "1542291026-7eec264c27ff"),
            ("Classic Court Trainers", "Adidas", "Footwear", 3499, "6,7,8,9,10", "White", "1552346154-21d32810aba3"),
            ("Minimal Leather Loafers", "Veloura", "Footwear", 2799, "6,7,8,9,10", "Tan", "1543163521-1bf539c55dd2"),
            ("Everyday Slides", "Nike", "Footwear", 1299, "6,7,8,9,10", "Black", "1543163521-1bf539c55dd2"),
            ("Retro Running Shoes", "Puma", "Footwear", 3199, "6,7,8,9,10", "Blue", "1461896836934-As"),

            # Accessories
            ("Minimal Crossbody Bag", "Veloura", "Accessories", 1599, "One Size", "Black", "1584917865442-de89df76afd3"),
            ("Classic Sunglasses", "Veloura", "Accessories", 999, "One Size", "Black", "1511499767150-a48a237f0083"),
            ("Everyday Leather Belt", "Veloura", "Accessories", 799, "One Size", "Brown", "1553062407-98eeb64c6a62"),
            ("Gold Tone Hoop Earrings", "Indie Store", "Accessories", 699, "One Size", "Gold", "1535632066927-ab7c9ab60908"),

            # Beauty
            ("Hydrating Face Serum", "Veloura Beauty", "Beauty", 899, "One Size", "", "1608248543803-ba4f8c70ae0b"),
            ("Daily Glow Moisturizer", "Veloura Beauty", "Beauty", 749, "One Size", "", "1608248543803-ba4f8c70ae0b"),
            ("Nourishing Lip Balm Set", "Veloura Beauty", "Beauty", 499, "One Size", "", "1580870069867-74c57ee1bb07"),
            ("Gentle Face Cleanser", "Veloura Beauty", "Beauty", 599, "One Size", "", "1556228720-195a672e8a03"),

            # Indie Store
            ("Printed Indie Kurta", "Indie Store", "Indie Store", 1899, "S,M,L,XL", "Rust", "1610030469983-98e550d6193c"),
            ("Handblock Cotton Dress", "Indie Store", "Indie Store", 2299, "S,M,L,XL", "Indigo", "1583391733956-6c78276477e4"),
            ("Artisan Print Shirt", "Indie Store", "Indie Store", 1599, "S,M,L,XL", "Multi", "1598033129183-c4f50c736f10"),
            ("Embroidered Tote Bag", "Indie Store", "Indie Store", 1099, "One Size", "Natural", "1584917865442-de89df76afd3"),
        ]

        for name, brand, category, price, sizes, color, photo in products:
            # Keep every demo image URL valid and consistently cropped.
            photo = photo.strip()
            if not photo.startswith("photo-"):
                photo = "photo-1542291026-7eec264c27ff"
            image_url = f"https://images.unsplash.com/{photo}?auto=format&fit=crop&w=900&q=85"
            Product.objects.update_or_create(
                name=name,
                defaults={
                    "brand": brand,
                    "category": cats[category],
                    "description": f"{name}. A versatile pick from the Veloura edit.",
                    "price": price,
                    "sizes": sizes,
                    "color": color,
                    "featured": True,
                    "stock": 20,
                    "image_url": image_url,
                },
            )

        self.stdout.write(self.style.SUCCESS("Veloura fashion categories and demo products are ready."))
