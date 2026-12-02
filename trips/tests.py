from django.test import TestCase
from ninja.testing import TestClient
from .api import api
from .models import Trip,Breadcrumb
from .utils import calculate_route_distance


class RouteMathTest(TestCase):
    def test_empty_and_single_point_return_zero(self):
        self.assertEqual(calculate_route_distance([]),0.0)
        single = [Breadcrumb(latitude=35.7219, longitude=51.3347)]
        self.assertEqual(calculate_route_distance(single), 0.0)


        