from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_model_creation(self):
        calculation = Calculation.objects.create(num1=5, num2=3, operation='add', result=8)
        self.assertEqual(calculation.num1, 5)
        self.assertEqual(calculation.num2, 3)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 8)

    def test_model_str_method(self):
        calculation = Calculation.objects.create(num1=5, num2=3, operation='add', result=8)
        self.assertEqual(str(calculation), "5.0 add 3.0 = 8.0")

    def test_model_validation(self):
        calculation = Calculation(num1=10, num2=2, operation='divide', result=5)
        try:
            calculation.full_clean()  # Triggers model validation
        except ValidationError as e:
            self.fail("ValidationError raised unexpectedly: {}".format(e))

    def test_model_methods(self):
        pass  # Placeholder for potential future method tests