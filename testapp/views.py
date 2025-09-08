from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer

class CalculatorAPIView(APIView):
    """
    API endpoints for performing basic calculator operations.
    """

    result = 0.0  # Class-level variable to store the current result

    def get(self, request):
        """
        Returns the current result.
        """
        data = {'result': self.result}
        return Response(data)

    def post(self, request):
        """
        Performs a calculation based on the provided data.
        """
        operation = request.data.get('operation')
        num1 = request.data.get('num1')
        num2 = request.data.get('num2')
        clear = request.data.get('clear')

        if clear:
            self.result = 0.0
            return Response({'message': 'Calculator cleared', 'result': self.result})

        try:
            num1 = float(num1)
            num2 = float(num2)
        except (ValueError, TypeError):
            return Response({'error': 'Invalid number format'}, status=status.HTTP_400_BAD_REQUEST)

        if operation not in ['add', 'subtract', 'multiply', 'divide']:
            return Response({'error': 'Invalid operation'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            if operation == 'add':
                self.result = num1 + num2
                operator = "+"
            elif operation == 'subtract':
                self.result = num1 - num2
                operator = "-"
            elif operation == 'multiply':
                self.result = num1 * num2
                operator = "*"
            elif operation == 'divide':
                if num2 == 0:
                    return Response({'error': 'Cannot divide by zero'}, status=status.HTTP_400_BAD_REQUEST)
                self.result = num1 / num2
                operator = "/"

            calculation_data = {'num1': num1, 'num2': num2, 'operation': operation, 'result': self.result}
            serializer = CalculationSerializer(data=calculation_data)
            if serializer.is_valid():
                serializer.save()  # Save the calculation to the database

                output_string = f"{num1} {operator} {num2} = {self.result}"
                return Response({'result': self.result, 'message': output_string}, status=status.HTTP_200_OK)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def delete(self, request):
        """
        Resets the calculator to 0.0.
        """
        self.result = 0.0
        return Response({'message': 'Calculator reset', 'result': self.result})