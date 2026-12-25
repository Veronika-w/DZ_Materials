from datetime import timedelta

from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone

from config.settings import EMAIL_HOST_USER
from users.models import User

from .models import Subscription


@shared_task
def send_information_update_course(course_id):
    subscription_course = Subscription.objects.filter(course=course_id)
    print(f"Найдено {len(subscription_course)} подписок на курс {course_id}")
    for subscription in subscription_course:
        print(f"Отправка электронного письма на {subscription.user.email}")
        send_mail(
            subject="Обновление материалов курса",
            message=f"Курс {subscription.course.title} был обновлен.",
            from_email=EMAIL_HOST_USER,
            recipient_list=[subscription.user.email],
            fail_silently=False,
        )


@shared_task
def blocking_user():
    """Блокировка пользователя"""
    user = User.objects.filter(is_active=True)
    for u in user:
        if timezone.now() - u.last_login > timedelta(days=30):
            u.is_active = False
            u.save()
