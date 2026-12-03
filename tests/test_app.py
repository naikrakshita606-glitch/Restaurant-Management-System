"""Focused tests for order billing and input validation."""

import os
import tempfile
import unittest

from app import create_app


class RestaurantAppTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        database_path = os.path.join(self.temporary_directory.name, "test.sqlite")
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-key",
                "DATABASE": database_path,
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temporary_directory.cleanup()

    def add_customer(self):
        return self.client.post(
            "/customers",
            data={"name": "Alex Example", "phone": "555-0101", "email": ""},
            follow_redirects=True,
        )

    def add_food(self, price="12.50"):
        return self.client.post(
            "/foods",
            data={
                "name": "Pasta",
                "category": "Main course",
                "price": price,
                "description": "",
            },
            follow_redirects=True,
        )

    def test_main_pages_render_with_empty_database(self):
        for path in ("/", "/foods", "/menu", "/customers", "/orders", "/orders/new", "/reports"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)

    def test_order_total_uses_menu_price_and_persists_item(self):
        self.add_customer()
        self.add_food()

        response = self.client.post(
            "/orders/new",
            data={
                "customer_id": "1",
                "food_id": ["1"],
                "quantity": ["2"],
                "unit_price": "0.01",
            },
        )

        self.assertEqual(response.status_code, 302)
        bill = self.client.get(response.headers["Location"])
        self.assertIn(b"$25.00", bill.data)
        self.assertIn(b"Pasta", bill.data)

    def test_invalid_food_price_is_rejected(self):
        response = self.client.post(
            "/foods",
            data={"name": "Soup", "category": "Starter", "price": "-5"},
            follow_redirects=True,
        )

        self.assertIn(b"Price must be a non-negative number.", response.data)
        self.assertIn(b"Your menu is waiting", response.data)

    def test_ordered_food_cannot_be_deleted(self):
        self.add_customer()
        self.add_food()
        self.client.post(
            "/orders/new",
            data={"customer_id": "1", "food_id": ["1"], "quantity": ["1"]},
        )

        response = self.client.post("/foods/1/delete", follow_redirects=True)

        self.assertIn(b"cannot be deleted", response.data)
        self.assertIn(b"Pasta", response.data)


if __name__ == "__main__":
    unittest.main()
