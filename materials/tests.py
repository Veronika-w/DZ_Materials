from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from unittest.mock import patch

from users.models import User

from .models import Course, Lesson, Subscription


class CourseTestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create(email="test@sky.pro")
        self.course = Course.objects.create(
            title="Введение в программирование",
            description="Введение в профессию",
            owner=self.user,
        )
        self.lesson = Lesson.objects.create(
            title="Погружение в Python-разработку",
            description="Урок о профессии Python-разработчик.",
            course=self.course,
            owner=self.user,
        )
        self.client.force_authenticate(user=self.user)

    def test_course_retrieve(self):
        url = reverse("materials:course-detail", args=(self.course.pk,))
        response = self.client.get(url)
        data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data.get("title"), self.course.title)

    def test_course_create(self):
        url = reverse("materials:course-list")
        data = {"title": "Введение в программирование"}
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Course.objects.all().count(), 2)

    def test_course_update(self):
        url = reverse("materials:course-detail", args=(self.course.pk,))
        data = {"title": "Введение в программирование"}
        response = self.client.patch(url, data)
        data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data.get("title"), "Введение в программирование")

    def test_course_delete(self):
        url = reverse("materials:course-detail", args=(self.course.pk,))
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Course.objects.all().count(), 1)

    # def test_course_list(self):
    #     url = reverse("materials:course-list")
    #     response = self.client.get(url)
    #     # data = response.json()
    #     # result = {
    #     #     "count": 1,
    #     #     "next": None,
    #     #     "previous": None,
    #     #     "results": [
    #     #         {
    #     #             "id": self.course.pk,
    #     #             "title": self.course.title,
    #     #             "image": None,
    #     #             "description": self.course.description,
    #     #             "lessons": [],
    #     #             "owner": self.user.pk,
    #     #             "subscriptions": [],
    #     #         }
    #     #     ],
    #     # }
    #
    #     self.assertEqual(response.status_code, status.HTTP_200_OK)
    #     # self.assertEqual(data, result)


class LessonTestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create(email="test@sky.pro")
        self.course = Course.objects.create(
            title="Введение в программирование",
            description="Введение в профессию",
            owner=self.user,
        )
        self.lesson = Lesson.objects.create(
            title="Погружение в Python-разработку",
            description="В этом уроке мы расскажем вам о профессии Python-разработчика: "
                        "почему она существует, чего ждут от специалистов работодатели, "
                        "какое место Python-разработчик занимает в команде IT-специалистов.",
            course=self.course,
            owner=self.user,
        )
        self.client.force_authenticate(user=self.user)

    def test_lesson_retrieve(self):
        url = reverse("materials:lesson-retrieve", args=(self.lesson.pk,))
        response = self.client.get(url)
        data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data.get("title"), self.lesson.title)

    def test_lesson_create(self):
        url = reverse("materials:lesson-create")
        data = {"title": "Основы синтаксиса"}
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Lesson.objects.all().count(), 2)

    def test_lesson_update(self):
        url = reverse("materials:lesson-update", args=(self.lesson.pk,))
        data = {"title": "Введение в программирование. Продолжение"}
        response = self.client.patch(url, data)
        data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data.get("title"), "Введение в программирование. Продолжение")

    def test_lesson_delete(self):
        url = reverse("materials:lesson-delete", args=(self.lesson.pk,))
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Course.objects.all().count(), 1)

    def test_lessons_list(self):
        url = reverse("materials:lessons-list")
        response = self.client.get(url)
        data = response.json()
        result = {
            "count": 1,
            "next": None,
            "previous": None,
            "results": [
                {
                    "id": self.lesson.pk,
                    "video_url": None,
                    "title": self.lesson.title,
                    "description": self.lesson.description,
                    "image": None,
                    "course": self.course.pk,
                    "owner": self.user.pk,
                }
            ],
        }

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data, result)


class SubscriptionTestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create(email="test@sky.pro")
        self.course = Course.objects.create(
            title="Введение в программирование",
            description="Введение в профессию",
            owner=self.user,
        )
        self.lesson = Lesson.objects.create(
            title="Погружение в Python-разработку",
            description="В этом уроке мы расскажем вам о профессии Python-разработчика: "
                        "почему она существует, чего ждут от специалистов работодатели, "
                        "какое место Python-разработчик занимает в команде IT-специалистов.",
            course=self.course,
            owner=self.user,
        )
        self.client.force_authenticate(user=self.user)

    @patch('materials.views.send_information_update_course')
    def test_subscription(self, mock_send_task):
        url = reverse("materials:subscription")
        data = {"user": self.user.pk, "course": self.course.pk}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["message"], "подписка добавлена")
        self.assertTrue(
            Subscription.objects.filter(user=self.user, course=self.course).exists()
        )

    @patch('materials.views.send_information_update_course')
    def test_subscription_toggle_off(self, mock_send_task):
        Subscription.objects.create(user=self.user, course=self.course)
        response = self.client.post(
            reverse("materials:subscription"),
            {"course": self.course.pk},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(
            Subscription.objects.filter(
                user=self.user,
                course=self.course,
            ).exists()
        )
        self.assertEqual(response.data["message"], "подписка удалена")

    def test_subscription_unknown_course(self):
        response = self.client.post(
            reverse("materials:subscription"),
            {"course": 999999},
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_anonymous_cannot_subscribe(self):
        self.client.force_authenticate(user=None)
        response = self.client.post(
            reverse("materials:subscription"),
            {"course": self.course.pk},
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
