from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
            
    def test_serializer_valid_data(self):
        data = {'num1': 5, 'num2': 3, 'operation': 'add', 'result': 8}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        if serializer.is_valid():
            calculation = serializer.save()
            self.assertEqual(calculation.num1, 5)
            self.assertEqual(calculation.num2, 3)
            self.assertEqual(calculation.operation, 'add')
            self.assertEqual(calculation.result, 8)

    def test_serializer_invalid_data(self):
        data = {'num1': 10, 'num2': 0, 'operation': 'divide', 'result': 0}
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("Cannot divide by zero.", serializer.errors['non_field_errors'])

    def test_serializer_invalid_operation(self):
        data = {'num1': 10, 'num2': 2, 'operation': 'invalid', 'result': 5}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid()) # passes serializer validation, the view will error
        if serializer.is_valid():
            calculation = serializer.save()
            self.assertEqual(calculation.num1, 10)
            self.assertEqual(calculation.num2, 2)
            self.assertEqual(calculation.operation, 'invalid')
            self.assertEqual(calculation.result, 5)