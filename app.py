from flask import Flask, flash, redirect, render_template, request, session, url_for

from database import create_order, get_product, init_db, list_categories, list_products


app = Flask(__name__)
app.config["SECRET_KEY"] = "replace-this-secret-key-in-production"

database_ready = False

@app.before_request
def prepare_database():
    global database_ready
    if not database_ready:
        init_db()
        database_ready = True


def cart_count():
    return sum(session.get("cart", {}).values())


def get_cart_items():
    cart = session.get("cart", {})
    items = []
    total = 0

    for product_id, quantity in cart.items():
        product = get_product(int(product_id))
        if not product:
            continue

        subtotal = product["price"] * quantity
        total += subtotal
        items.append(
            {
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal,
            }
        )

    return items, total


@app.context_processor
def inject_cart_count():
    return {"cart_count": cart_count()}


@app.route("/")
def index():
    query = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    products = list_products(query=query, category=category)
    categories = list_categories()

    return render_template(
        "index.html",
        products=products,
        categories=categories,
        selected_category=category,
        query=query,
    )


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = get_product(product_id)
    if not product:
        flash("Product not found.")
        return redirect(url_for("index"))

    return render_template("product_detail.html", product=product)


@app.post("/cart/add/<int:product_id>")
def add_to_cart(product_id):
    product = get_product(product_id)
    if not product:
        flash("Product not found.")
        return redirect(url_for("index"))

    quantity = max(1, int(request.form.get("quantity", 1)))
    cart = session.get("cart", {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + quantity
    session["cart"] = cart
    flash(f"Added {product['name']} to your cart.")
    return redirect(request.referrer or url_for("index"))


@app.route("/cart")
def view_cart():
    items, total = get_cart_items()
    return render_template("cart.html", items=items, total=total)


@app.post("/cart/update/<int:product_id>")
def update_cart(product_id):
    quantity = max(0, int(request.form.get("quantity", 0)))
    cart = session.get("cart", {})

    if quantity == 0:
        cart.pop(str(product_id), None)
    else:
        cart[str(product_id)] = quantity

    session["cart"] = cart
    return redirect(url_for("view_cart"))


@app.post("/cart/remove/<int:product_id>")
def remove_from_cart(product_id):
    cart = session.get("cart", {})
    cart.pop(str(product_id), None)
    session["cart"] = cart
    return redirect(url_for("view_cart"))


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    items, total = get_cart_items()

    if not items:
        flash("Your cart is empty.")
        return redirect(url_for("index"))

    if request.method == "POST":
        customer_name = request.form.get("customer_name", "").strip()
        email = request.form.get("email", "").strip()
        address = request.form.get("address", "").strip()

        if not customer_name or not email or not address:
            flash("Please fill in all checkout fields.")
            return render_template("checkout.html", items=items, total=total)

        order_id = create_order(customer_name, email, address, items, total)
        session["cart"] = {}
        return render_template("order_success.html", order_id=order_id, total=total)

    return render_template("checkout.html", items=items, total=total)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
