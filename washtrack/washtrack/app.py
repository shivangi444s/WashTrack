"""
app.py
WashTrack - Hostel Laundry Portal
A free laundry pickup/tracking web app for college hostellers.
"""

from flask import Flask, render_template, request, redirect, url_for, flash

import database as db

app = Flask(__name__)
app.secret_key = "washtrack-dev-secret-key"  # fine for a student project

# Standard item types offered on the order form
STANDARD_ITEMS = ["Shirts", "Pants", "Bedding", "Socks", "Others"]

# Map each status to the "next" status + button label for the admin panel
STATUS_TRANSITIONS = {
    "Pending Pickup": {"next": "Washing", "label": "Mark as Washing"},
    "Washing": {"next": "Ready for Collection", "label": "Mark as Ready"},
    "Ready for Collection": {"next": "Collected", "label": "Mark as Collected"},
}

# Badge color classes per status (Tailwind), used by templates
STATUS_BADGES = {
    "Pending Pickup": "bg-amber-100 text-amber-700 border border-amber-200",
    "Washing": "bg-indigo-100 text-indigo-700 border border-indigo-200",
    "Ready for Collection": "bg-teal-100 text-teal-700 border border-teal-200",
    "Collected": "bg-slate-100 text-slate-500 border border-slate-200",
}


@app.context_processor
def inject_globals():
    """Make helper data available in every template."""
    return {
        "status_badges": STATUS_BADGES,
        "pickup_slots": db.PICKUP_SLOTS,
    }


@app.route("/", methods=["GET"])
def index():
    """Student dashboard: order form + live status board."""
    active_orders = db.get_active_orders()
    return render_template(
        "index.html",
        active_orders=active_orders,
        standard_items=STANDARD_ITEMS,
    )


@app.route("/order/new", methods=["POST"])
def new_order():
    """Handle new laundry order submission from the student form."""
    student_name = request.form.get("student_name", "").strip()
    room_number = request.form.get("room_number", "").strip()
    phone = request.form.get("phone", "").strip()
    pickup_slot = request.form.get("pickup_slot", "").strip()

    # Basic validation
    if not student_name or not room_number or not phone or not pickup_slot:
        flash("Please fill in all fields before submitting your order.", "error")
        return redirect(url_for("index"))

    items = []
    total_qty = 0
    for item_type in STANDARD_ITEMS:
        raw_qty = request.form.get(f"qty_{item_type}", "0").strip()
        try:
            qty = int(raw_qty) if raw_qty else 0
        except ValueError:
            qty = 0
        if qty > 0:
            items.append((item_type, qty))
            total_qty += qty

    if total_qty == 0:
        flash("Please add at least one clothing item to your order.", "error")
        return redirect(url_for("index"))

    order_id = db.create_order(student_name, room_number, phone, pickup_slot, items)
    flash(
        f"Order #{order_id} placed successfully! We'll pick up your {total_qty} item(s) during {pickup_slot}.",
        "success",
    )
    return redirect(url_for("index"))


@app.route("/admin", methods=["GET"])
def admin():
    """Staff/committee management dashboard."""
    grouped_orders = db.get_orders_grouped_by_slot()
    stats = db.get_dashboard_stats()
    return render_template(
        "admin.html",
        grouped_orders=grouped_orders,
        stats=stats,
        status_transitions=STATUS_TRANSITIONS,
    )


@app.route("/admin/order/<int:order_id>/advance", methods=["POST"])
def advance_status(order_id):
    """Move an order to its next status in the laundry lifecycle."""
    order = db.get_order_by_id(order_id)
    if order is None:
        flash("Order not found.", "error")
        return redirect(url_for("admin"))

    transition = STATUS_TRANSITIONS.get(order["status"])
    if transition is None:
        flash(f"Order #{order_id} is already {order['status']}.", "error")
        return redirect(url_for("admin"))

    db.update_order_status(order_id, transition["next"])
    flash(f"Order #{order_id} moved to '{transition['next']}'.", "success")
    return redirect(url_for("admin"))


if __name__ == "__main__":
    db.ensure_db_exists()
    app.run(debug=True)
