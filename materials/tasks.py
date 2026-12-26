from datetime import timedelta

from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone

from config.settings import EMAIL_HOST_USER
from users.models import User

from .models import Subscription


@shared_task
def send_information_update_course(course_id, title):
    recipient_list = list(
        Subscription.objects.filter(course=course_id).values_list(
            "user__email", flat=True
        )
    )
    if recipient_list:
        send_mail(
            subject="Новый материал по вашей подписке курса",
            message=f"новый урок: {title}",
            from_email=EMAIL_HOST_USER,
            recipient_list=recipient_list,
        )


@shared_task
def blocking_user():
    """Блокировка пользователя"""
    user = User.objects.filter(is_active=True)
    for u in user:
        if timezone.now() - u.last_login > timedelta(days=30):
            u.is_active = False
            u.save()
