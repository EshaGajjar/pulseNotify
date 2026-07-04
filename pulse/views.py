from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import NotificationLog, PriceAlert
from .permissions import IsAdminUser
from .serializers import PriceAlertSerializer
import random

MOCK_PRICES = {
    'DEL-BOM': (3000, 7000),
    'BLR-HYD': (1500, 4000),
    'DEL-BLR': (4000, 9000),
    'BOM-GOA': (2000, 5000),
}


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        email = request.data.get('email', '')

        if not username or not password:
            return Response(
                {'error': 'Username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {'error': 'Username already exists.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.create_user(
            username=username, password=password, email=email
        )
        refresh = RefreshToken.for_user(user)

        return Response(
            {
                'username': user.username,
                'access': str(refresh.access_token),
                'role': user.profile.role,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)
        if user is None:
            return Response(
                {'error': 'Invalid credentials.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        refresh = RefreshToken.for_user(user)
        return Response(
            {'access': str(refresh.access_token)},
            status=status.HTTP_200_OK,
        )


class PriceAlertListCreateView(generics.ListCreateAPIView):
    serializer_class = PriceAlertSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return PriceAlert.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PriceAlertDeactivateView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, id):
        alert = get_object_or_404(PriceAlert, id=id)
        if alert.user != request.user:
            return Response(status=status.HTTP_404_NOT_FOUND)

        alert.status = PriceAlert.Status.INACTIVE
        alert.save()
        return Response({'status': 'inactive'}, status=status.HTTP_200_OK)


def get_flight_price(request):
    route = request.GET.get('route', '')
    price_range = MOCK_PRICES.get(route)
    if not price_range:
        return JsonResponse({'error': 'Route not found'}, status=404)
    price = random.randint(*price_range)
    return JsonResponse({'route': route, 'price': price})


class AdminSummaryView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from django.db.models import Q

        alert_counts = PriceAlert.objects.aggregate(
            total_alerts=Count('id'),
            active_alerts=Count(
                'id', filter=Q(status=PriceAlert.Status.ACTIVE)
            ),
            triggered_alerts=Count(
                'id', filter=Q(status=PriceAlert.Status.TRIGGERED)
            ),
        )
        total_notifications = NotificationLog.objects.aggregate(
            total_notifications=Count('id')
        )['total_notifications']

        top_routes_qs = (
            PriceAlert.objects
            .values('origin', 'destination')
            .annotate(alert_count=Count('id'))
            .order_by('-alert_count')[:5]
        )
        top_routes = [
            {
                'route': f"{item['origin']}-{item['destination']}",
                'alert_count': item['alert_count'],
            }
            for item in top_routes_qs
        ]

        return Response({
            'total_alerts': alert_counts['total_alerts'],
            'active_alerts': alert_counts['active_alerts'],
            'triggered_alerts': alert_counts['triggered_alerts'],
            'total_notifications': total_notifications,
            'top_routes': top_routes,
        })
