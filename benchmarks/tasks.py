import logging
from celery import shared_task
from django.db.models import Avg, Count, Max
from benchmarks.models import BenchmarkResult
from builds.models import Build

logger = logging.getLogger(__name__)


@shared_task
def process_new_benchmark(benchmark_id):
    benchmark = (
        BenchmarkResult.objects.select_related('build', 'author')
        .filter(pk=benchmark_id)
        .first()
    )
    if not benchmark:
        return None

    stats = BenchmarkResult.objects.filter(build=benchmark.build).aggregate(
        total_runs=Count('id'),
        avg_fps=Avg('avg_fps'),
        highest_score=Max('score'),
        peak_temp_c=Max('max_temp_c'),
    )

    summary = {
        'benchmark_id': benchmark.pk,
        'build_id': benchmark.build_id,
        'build_title': benchmark.build.title,
        'total_runs': stats['total_runs'],
        'avg_fps': round(float(stats['avg_fps']), 1) if stats['avg_fps'] is not None else None,
        'highest_score': stats['highest_score'],
        'peak_temp_c': stats['peak_temp_c'],
    }

    logger.info(
        'Processed benchmark #%s for "%s": %s total runs, avg FPS=%s, peak temp=%sC',
        benchmark.pk,
        benchmark.build.title,
        summary['total_runs'],
        summary['avg_fps'],
        summary['peak_temp_c'],
    )
    return summary


@shared_task
def generate_benchmark_digest():
    digest = {
        'total_builds': Build.objects.count(),
        'total_benchmarks': BenchmarkResult.objects.count(),
    }

    logger.info(
        'Daily digest: %s builds, %s benchmarks',
        digest['total_builds'],
        digest['total_benchmarks'],
    )
    return digest

