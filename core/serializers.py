from rest_framework import serializers

from core.models import Task


class TaskSerializer(serializers.ModelSerializer):
    is_done = serializers.BooleanField(read_only=True)

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "status",
            "is_done",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_title(self, value):
        """Reject titles that are empty or only whitespace."""
        if not value.strip():
            raise serializers.ValidationError("Title cannot be blank.")
        return value.strip()
