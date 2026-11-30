from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from .forms import RegisterForm, CheckoutForm, ReturnForm
from .models import Category, Product, WishlistItem, Order, OrderItem, ReturnRequest

def home(request):
    category_images = {
        "women": "https://images.unsplash.com/photo-1485230895905-ec40ba36b9bc?auto=format&fit=crop&w=900&q=85",
        "men": "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?auto=format&fit=crop&w=900&q=85",
        "kids": "https://images.unsplash.com/photo-1503919005314-30d93d07d823?auto=format&fit=crop&w=900&q=85",
        "footwear": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=900&q=85",
        "accessories": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?auto=format&fit=crop&w=900&q=85",
        "beauty": "https://images.unsplash.com/photo-1596462502278-27bfdc403348?auto=format&fit=crop&w=900&q=85",
        "indie-store": "https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=900&q=85",
    }
    hidden_categories = ["tech", "home"]
    categories = Category.objects.exclude(slug__in=hidden_categories).prefetch_related("products").all()
    for category in categories:
        category.tile_image = category_images.get(category.slug, category_images["women"])
    return render(request, "store/home.html", {"categories": categories})

def catalog(request):
    products = Product.objects.select_related("category").exclude(category__slug__in=["tech", "home"])
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    brand = request.GET.get("brand", "")
    size = request.GET.get("size", "")
    color = request.GET.get("color", "")
    if q: products = products.filter(name__icontains=q) | products.filter(brand__icontains=q)
    if category: products = products.filter(category__slug=category)
    if brand: products = products.filter(brand__icontains=brand)
    if size: products = products.filter(sizes__icontains=size)
    if color: products = products.filter(color__icontains=color)
    return render(request, "store/catalog.html", {"products": products.distinct(), "categories": Category.objects.exclude(slug__in=["tech", "home"]), "q": q})

def product_detail(request, pk):
    return render(request, "store/product.html", {"product": get_object_or_404(Product, pk=pk)})

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your Veloura account is ready.")
            return redirect("home")
    else: form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})

def _cart_products(request):
    cart = request.session.get("cart", {})
    rows, total = [], Decimal("0.00")
    for key, item in cart.items():
        product = Product.objects.filter(pk=key).first()
        if product:
            qty = max(1, int(item.get("qty", 1)))
            line = product.price * qty
            rows.append({"product": product, "qty": qty, "size": item.get("size",""), "line": line})
            total += line
    return rows, total

@require_POST
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get("cart", {})
    cart[str(pk)] = {"qty": min(10, int(cart.get(str(pk), {}).get("qty", 0)) + 1), "size": request.POST.get("size", "")}
    request.session["cart"] = cart
    messages.success(request, f"{product.name} added to your bag.")
    return redirect("cart")

def cart(request):
    rows, total = _cart_products(request)
    return render(request, "store/cart.html", {"rows": rows, "total": total})

@require_POST
def remove_from_cart(request, pk):
    cart = request.session.get("cart", {})
    cart.pop(str(pk), None)
    request.session["cart"] = cart
    return redirect("cart")

@login_required
def wishlist(request):
    return render(request, "store/wishlist.html", {"items": WishlistItem.objects.filter(user=request.user).select_related("product")})

@login_required
@require_POST
def toggle_wishlist(request, pk):
    product = get_object_or_404(Product, pk=pk)
    item, created = WishlistItem.objects.get_or_create(user=request.user, product=product)
    if not created: item.delete()
    return redirect(request.POST.get("next") or "wishlist")

@login_required
def checkout(request):
    rows, total = _cart_products(request)
    if not rows:
        messages.info(request, "Your bag is empty.")
        return redirect("catalog")
    initial = {"email": request.user.email, "full_name": request.user.get_full_name() or request.user.username}
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            order = Order.objects.create(user=request.user, email=data["email"], full_name=data["full_name"],
                phone=data["phone"], address=data["address"], payment_method=data["payment_method"], total=total)
            for row in rows:
                OrderItem.objects.create(order=order, product=row["product"], product_name=row["product"].name,
                    size=row["size"], quantity=row["qty"], unit_price=row["product"].price)
            request.session["cart"] = {}
            subject = f"Veloura order confirmed — {order.order_number}"
            body = (f"Hi {order.full_name},\\n\\nYour order {order.order_number} has been placed.\\n"
                    f"Total: ₹{order.total}\\nPayment: {order.get_payment_method_display()}\\n"
                    f"Delivery address: {order.address}\\n\\nThank you for shopping with Veloura.")
            try:
                send_mail(subject, body, None, [order.email], fail_silently=False)
                messages.success(request, "Order placed. Confirmation email sent.")
            except Exception:
                messages.warning(request, "Order placed, but the confirmation email could not be sent. Check email settings.")
            return redirect("order_detail", pk=order.pk)
    else: form = CheckoutForm(initial=initial)
    return render(request, "store/checkout.html", {"form": form, "rows": rows, "total": total})

@login_required
def orders(request):
    return render(request, "store/orders.html", {"orders": Order.objects.filter(user=request.user).order_by("-created_at")})

@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, "store/order_detail.html", {"order": order})

@login_required
def request_return(request, item_pk):
    item = get_object_or_404(OrderItem, pk=item_pk, order__user=request.user)
    if request.method == "POST":
        form = ReturnForm(request.POST)
        if form.is_valid():
            ReturnRequest.objects.create(order_item=item, user=request.user, reason=form.cleaned_data["reason"])
            messages.success(request, "Return request submitted. Our support team will review it.")
            return redirect("order_detail", pk=item.order_id)
    else: form = ReturnForm()
    return render(request, "store/return.html", {"form": form, "item": item})
