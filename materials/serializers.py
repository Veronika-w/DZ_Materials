from rest_framework import serializers

from .models import Course, Lesson, Subscription
from .validators import UrlValidator


class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscription
        fields = "__all__"


class SubscriptionDetailSerializer(serializers.ModelSerializer):
    subscriptions = SubscriptionSerializer(
        many=True, read_only=True, source="subscription_set"
    )
    having_subscription = serializers.SerializerMethodField()

    def get_having_subscription(self, obj):

        user = obj.owner
        return Subscription.objects.all().filter(user=user).filter(course=obj).exists()

    class Meta:
        model = Course
        fields = "__all__"


class LessonSerializer(serializers.ModelSerializer):
    video_url = serializers.CharField(
        validators=[UrlValidator(field="video_url")], required=False
    )

    class Meta:
        model = Lesson
        fields = "__all__"


class CourseSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True, source="lesson_set")
    subscriptions = SubscriptionSerializer(
        many=True, read_only=True, source="subscription_set"
    )

    class Meta:
        model = Course
        fields = (
            "id",
            "title",
            "image",
            "description",
            "lessons",
            "owner",
            "subscriptions",
        )


class CourseDetailSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True, source="lesson_set")
    count_lessons_in_course = serializers.SerializerMethodField()

    def get_count_lessons_in_course(self, course):
        return course.lesson_set.count()

    class Meta:
        model = Course
        fields = (
            "id",
            "title",
            "image",
            "description",
            "lessons",
            "count_lessons_in_course",
        )
