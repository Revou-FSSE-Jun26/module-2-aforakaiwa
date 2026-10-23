"""
Tests for the admin order overview behavior:
- Admin GET /orders returns every user's orders.
- Customer GET /orders returns only their own.
- Admin GET /orders/<id> can view another user's order.
- Customer GET /orders/<id> still gets 403 for another user's order.
"""


def make_user(client, email, role):
    client.post("/users", json={
        "username": email.split("@")[0],
        "full_name": "User " + email,
        "email": email,
        "password": "password123",
        "role": role,
    })
    resp = client.post("/auth/login", json={"email": email, "password": "password123"})
    return resp.get_json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def seed_product(client, admin_token):
    client.post("/categories", json={
        "category_name": "Cat", "description": "d",
    }, headers=auth(admin_token))
    resp = client.post("/products", json={
        "category_id": 1,
        "product_name": "Widget",
        "sku": "WID-001",
        "price": 1000,
        "stock_quantity": 100,
    }, headers=auth(admin_token))
    return resp.get_json()["product"]["product_id"]


def place_order(client, token, product_id):
    resp = client.post("/orders", json={
        "shipping_address": "Somewhere",
        "items": [{"product_id": product_id, "quantity": 1}],
    }, headers=auth(token))
    return resp.get_json()["order"]["order_id"]


class TestAdminOrderOverview:

    def test_admin_sees_all_orders(self, client):
        admin = make_user(client, "admin@test.com", "Admin")
        cust = make_user(client, "cust@test.com", "Customer")
        pid = seed_product(client, admin)

        place_order(client, cust, pid)   # customer order
        place_order(client, admin, pid)  # admin order

        resp = client.get("/orders", headers=auth(admin))
        assert resp.status_code == 200
        orders = resp.get_json()
        # Admin should see BOTH orders (across users)
        assert len(orders) == 2
        user_ids = {o["user_id"] for o in orders}
        assert len(user_ids) == 2

    def test_customer_sees_only_own(self, client):
        admin = make_user(client, "admin2@test.com", "Admin")
        cust = make_user(client, "cust2@test.com", "Customer")
        pid = seed_product(client, admin)

        place_order(client, cust, pid)
        place_order(client, admin, pid)

        resp = client.get("/orders", headers=auth(cust))
        assert resp.status_code == 200
        orders = resp.get_json()
        assert len(orders) == 1  # only the customer's own order

    def test_admin_can_view_another_users_order_detail(self, client):
        admin = make_user(client, "admin3@test.com", "Admin")
        cust = make_user(client, "cust3@test.com", "Customer")
        pid = seed_product(client, admin)
        order_id = place_order(client, cust, pid)

        resp = client.get(f"/orders/{order_id}", headers=auth(admin))
        assert resp.status_code == 200
        assert resp.get_json()["order_id"] == order_id

    def test_customer_cannot_view_another_users_order_detail(self, client):
        admin = make_user(client, "admin4@test.com", "Admin")
        cust_a = make_user(client, "custa@test.com", "Customer")
        cust_b = make_user(client, "custb@test.com", "Customer")
        pid = seed_product(client, admin)
        order_id = place_order(client, cust_a, pid)

        resp = client.get(f"/orders/{order_id}", headers=auth(cust_b))
        assert resp.status_code == 403
