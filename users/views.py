from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.exceptions import ValidationError
from rest_framework.generics import CreateAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from users.models import Payments, User
from users.serializers import PaymentsSerializer, UserSerializer

from .services import (convert_rub_to_usd, create_stripe_price,
                       create_stripe_product, create_stripe_session)


class UserCreateAPIView(CreateAPIView):
    serializer_class = UserSerializer
    queryset = User.objects.all()
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        user = serializer.save(is_active=True)
        return user


class UserRetrieveUpdateAPIView(RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


class PaymentsViewSet(ModelViewSet):
    serializer_class = PaymentsSerializer
    queryset = Payments.objects.all()
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = (
        "paid_course",
        "paid_lesson",
        "payment_method",
    )
    ordering = ["-date_of_payment"]

    def perform_create(self, serializer):
        payment = serializer.save(user=self.request.user)
        if payment.paid_course is None and payment.paid_lesson is None:
            raise ValidationError("Нужно выбрать курс или урок")
        elif payment.paid_course and payment.paid_lesson:
            raise ValidationError("Нужно выбрать либо курс, либо урок")
        else:
            if payment.course:
                product = create_stripe_product(payment.paid_course)
            else:
                product = create_stripe_product(payment.paid_lesson)
        amount_in_usd = convert_rub_to_usd(
            stripe_product=product, amount=payment.payment_amount
        )
        price = create_stripe_price(amount_in_usd)
        session_id, session_url = create_stripe_session(price)
        payment.session_id = session_id
        payment.link = session_url
        payment.save()
