from rest_framework.test import APITestCase
from django.urls import reverse
from auctions.models import Auction

class AuctionTests(APITestCase):
    def test_create_auction_negative_stock(self):
        url = reverse('auction_list')  # /subastas/
        data = {
            "title": "Test Negative Stock",
            "description": "desc",
            "price": 100,
            "stock": 5,
            "brand": "TestBrand",
            "rating": 4,
            "thumbnail": "http://test.com/img.png",
            "status": "open",
            "category": 1,
            "closing_date": "2025-05-15T12:00:00Z"
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn("Stock must be positive", str(response.data))
