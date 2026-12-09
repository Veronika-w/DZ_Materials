from rest_framework.decorators import permission_classes
from rest_framework.generics import (CreateAPIView, DestroyAPIView,
                                     ListAPIView, RetrieveAPIView,
                                     UpdateAPIView, get_object_or_404)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from materials.permissions import IsOwnerOrStaff

from .models import Course, Lesson, Subscription
from .serializers import (CourseDetailSerializer, CourseSerializer,
                          LessonSerializer, SubscriptionSerializer)
from users.permissions import IsModer, IsOwner
from .paginators import CustomPagination
from .tasks import send_information_update_course


class CourseViewSet(ModelViewSet):
    queryset = Course.objects.all()
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination


    def get_queryset(self):
        if self.request.user.groups.filter(name="moders").exists():
            return Course.objects.all()
        return Course.objects.filter(owner=self.request.user)

    def get_serializer_class(self):
        if self.action == "retrieve":
            return CourseDetailSerializer
        return CourseSerializer

    def perform_create(self, serializer):
        new_course = serializer.save()
        new_course.owner = self.request.user
        new_course.save()

    def get_permissions(self):
        if self.action == "create":
            classes = [IsAuthenticated & ~IsModer]
        elif self.action in ("retrieve", "update", "partial_update"):
            classes = [IsAuthenticated & (IsModer | IsOwner)]
        elif self.action == "destroy":
            classes = [IsAuthenticated & ~IsModer & IsOwner]
        else:
            classes = [IsAuthenticated]

        return [permission() for permission in classes]

    def perform_update(self, serializer):
        super().perform_update(serializer)
        course = serializer.instance
        subscribers = Subscription.objects.filter(course=course)
        for subscription in subscribers:
            send_information_update_course.delay(
                subscription.user.email,
                "Курс обновлен",
                f"Материалы курса '{course.title}' обновлены, проверь свои подписки!"
            )


class SubscriptionAPIView(APIView):
    serializer_class = SubscriptionSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        user = request.user
        course_id = request.data.get('course')
        course = get_object_or_404(Course, pk=course_id)

        subscription = Subscription.objects.filter(
            user=request.user,
            course=course,
        )

        if subscription.exists():
            subscription.delete()
            message = 'подписка удалена'
        else:
            Subscription.objects.create(
                user=request.user,
                course=course,
            )
            message = 'подписка добавлена'

        send_information_update_course.delay(
            user.email, "Курс обновлен", "Материалы курса обновлены, проверь свои подписки!"
        )
        return Response({"message": message})


class LessonListApiView(ListAPIView):
    serializer_class = LessonSerializer
    pagination_class = CustomPagination

    def get_queryset(self):
        if self.request.user.groups.filter(name="moders").exists():
            return Lesson.objects.all()
        return Lesson.objects.filter(owner=self.request.user)


class LessonCreateApiView(CreateAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = (~IsModer, IsAuthenticated)

    def perform_create(self, serializer):
        new_lesson = serializer.save()
        new_lesson.owner = self.request.user
        new_lesson.save()


class LessonRetrieveApiView(RetrieveAPIView):
    serializer_class = LessonSerializer
    permission_classes = (IsAuthenticated, IsModer | IsOwner)

    def get_queryset(self):
        if self.request.user.groups.filter(name="moders").exists():
            return Lesson.objects.all()
        return Lesson.objects.filter(owner=self.request.user)


class LessonUpdateApiView(UpdateAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = (IsAuthenticated, IsModer | IsOwner)


class LessonDestroyApiView(DestroyAPIView):
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsOwner]

    def get_queryset(self):
        return Lesson.objects.filter(owner=self.request.user)
