from rest_framework import serializers
from benchmarks.models import BenchmarkResult, WorkloadTag


class BenchmarkResultSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField(read_only=True)
    build_title = serializers.CharField(source='build.title', read_only=True)
    tags = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=WorkloadTag.objects.all(),
        required=False,
    )

    class Meta:
        model = BenchmarkResult
        fields = [
            'id',
            'build',
            'build_title',
            'author',
            'title',
            'resolution',
            'avg_fps',
            'one_percent_low_fps',
            'score',
            'max_temp_c',
            'tags',
            'notes',
            'created_at'
        ]

        read_only_fields = ['id', 'author', 'build_title', 'created_at']

    def validate(self, attrs):
        avg_fps = attrs.get('avg_fps', getattr(self.instance, 'avg_fps', None))
        low_fps = attrs.get('one_percent_low_fps', getattr(self.instance, 'one_percent_low_fps', None))

        score = attrs.get('score', getattr(self.instance, 'score', None))

        if avg_fps is not None and avg_fps < 0:
            raise serializers.ValidationError({'avg_fps': 'Average FPS cannot be negative number.'})

        if low_fps is not None and low_fps < 0:
            raise serializers.ValidationError({'one_percent_low_fps': '1% low FPS cannot be negative number'})

        if avg_fps is not None and low_fps is not None and low_fps > avg_fps:
            raise serializers.ValidationError({'one_percent_low_fps': '1% low FPS cannot exceed average FPS'})

        if avg_fps is None and score is None:
            raise serializers.ValidationError('Provide either average FPS or a benchmark score.')

        return attrs