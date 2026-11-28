"""Associação de execuções e re-exports das consultas por janela de QualityAnalysis."""

from django.db.models import Q
from django.utils import timezone

from releases.aq_window import (  # noqa: F401
    filter_release_analyses,
    filter_release_window,
    get_latest_release_analyses,
    get_release_analyses,
    get_release_analyses_history,
    latest_analysis_records,
)
from releases.models import Release
from utils.exceptions import CalculateModelException


def resolve_active_release(repository, at=None):
    day = timezone.localdate(at or timezone.now())
    releases = list(
        Release.objects.filter(product_id=repository.product_id, start_at__date__lte=day, end_at__date__gte=day)
        .filter(Q(repositories=repository) | Q(repositories__isnull=True))
        .distinct()[:2]
    )
    if len(releases) > 1:
        raise CalculateModelException("Mais de uma release ativa para este repositório.")
    return releases[0] if releases else None
