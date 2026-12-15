from rest_framework import serializers
from builds.models import Build
from components.models import Components


class BuildSerializer(serializers.ModelSerializer):
    owner = serializers.StringRelatedField(read_only=True)
    components = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Components.objects.all(),
        required=False,
    )

    class Meta:
        model = Build
        fields = [
            'id',
            'owner',
            'title',
            'description',
            'components',
            'is_public',
            'created_at',
            'updated_at',
        ]

        read_only_fields = ['id', 'owner', 'created_at', 'updated_at']

    def validate_title(self, value):
        cleaned = value.strip()
        if len(cleaned) <3:
            raise serializers.ValidationError('Build title must be at least 3 characters.')

        return cleaned