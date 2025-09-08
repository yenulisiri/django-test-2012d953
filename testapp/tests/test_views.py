from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json  # Import json module

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')  # Store the URL

    def test_get_endpoint(self):
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)  # Initial result should be 0.0

    def test_post_add(self):
        data = {'num1': 5, 'num2': 3, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 8.0)
        self.assertIn("5.0 + 3.0 = 8.0", response.data['message'])
        self.assertEqual(Calculation.objects.count(), 1) # Verify saved to DB

    def test_post_subtract(self):
        data = {'num1': 10, 'num2': 4, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 6.0)
        self.assertIn("10.0 - 4.0 = 6.0", response.data['message'])
        self.assertEqual(Calculation.objects.count(), 1) # Verify saved to DB

    def test_post_multiply(self):
        data = {'num1': 7, 'num2': 8, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 56.0)
        self.assertIn("7.0 * 8.0 = 56.0", response.data['message'])
        self.assertEqual(Calculation.objects.count(), 1) # Verify saved to DB

    def test_post_divide(self):
        data = {'num1': 15, 'num2': 3, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)
        self.assertIn("15.0 / 3.0 = 5.0", response.data['message'])
        self.assertEqual(Calculation.objects.count(), 1) # Verify saved to DB

    def test_post_divide_by_zero(self):
        data = {'num1': 10, 'num2': 0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Cannot divide by zero')
        self.assertEqual(Calculation.objects.count(), 0) # Verify not saved to DB

    def test_post_decimal_numbers(self):
        data = {'num1': 2.5, 'num2': 3.7, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 6.2)
        self.assertIn("2.5 + 3.7 = 6.2", response.data['message'])
        self.assertEqual(Calculation.objects.count(), 1) # Verify saved to DB

    def test_post_large_numbers(self):
        data = {'num1': 999999, 'num2': 1, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 1000000.0)
        self.assertIn("999999.0 + 1.0 = 1000000.0", response.data['message'])
        self.assertEqual(Calculation.objects.count(), 1) # Verify saved to DB

    def test_post_clear(self):
        data = {'clear': True}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)
        self.assertEqual(response.data['message'], 'Calculator cleared')

        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)


    def test_post_invalid_operation(self):
        data = {'num1': 5, 'num2': 3, 'operation': 'invalid'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid operation')
        self.assertEqual(Calculation.objects.count(), 0) # Verify not saved to DB

    def test_post_invalid_number_format(self):
        data = {'num1': 'abc', 'num2': 3, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid number format')
        self.assertEqual(Calculation.objects.count(), 0) # Verify not saved to DB

    def test_delete_endpoint(self):
        response = self.client.delete(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)
        self.assertEqual(response.data['message'], 'Calculator reset')

        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)


    def test_sequential_operations(self):
        data1 = {'num1': 5, 'num2': 3, 'operation': 'add'}
        response1 = self.client.post(self.calculate_url, data1, format='json')
        self.assertEqual(response1.status_code, status.HTTP_200_OK)
        self.assertEqual(response1.data['result'], 8.0)

        data2 = {'num1': 8, 'num2': 2, 'operation': 'subtract'} # The view holds the result, so we manually send 8-2
        response2 = self.client.post(self.calculate_url, data2, format='json')
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        self.assertEqual(response2.data['result'], 6.0) #Result should be 6.

    def test_negative_number_handling(self):
        data = {'num1': -5, 'num2': 3, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -2.0)
        self.assertIn("-5.0 + 3.0 = -2.0", response.data['message'])
        self.assertEqual(Calculation.objects.count(), 1) # Verify saved to DB