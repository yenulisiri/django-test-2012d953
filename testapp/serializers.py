from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = '__all__'

    def validate(self, data):
        """
        Check that the divisor is not zero for division.
        """
        if data['operation'] == 'divide' and data['num2'] == 0:
            raise serializers.ValidationError("Cannot divide by zero.")
        return data