"""Regras de ciclo de vida da Release e fachada de compatibilidade.

Arquitetura da associação Release <-> QualityAnalysis (AQ):
- `QualityAnalysis` NÃO possui chave estrangeira (`release`) para `Release`.
- Uma `Release` atua como janela temporal (`[start_at, end_at]`) sobre as AQs
  do repositório, avaliada em tempo de leitura pelo campo `QualityAnalysis.created_at`.
- Todas as consultas que selecionam ou filtram AQs por janela temporal ficam
  centralizadas em `releases.analysis_window`.
- Os cálculos de Planejado vs. Realizado (`analysis_data`, `planeed-x-accomplished`)
  ficam em `releases.planned_accomplished` (re-exportados aqui por compatibilidade).
"""

from datetime import timedelta

from releases.models import Release
from releases.planned_accomplished import (  # noqa: F401
    _accomplished_vector,
    calculate_diff,
    calculate_norm_diff,
    get_accomplished_values,
    get_arrays_diff,
    get_latest_analysis_values,
    get_norm_diff,
    get_planned_values,
    get_process_calculated_characteristics,
    get_process_calculated_characteristics_to_list,
)


def get_next_release_start_at(product):
    """
    Retorna a data de início esperada para a próxima Release do produto.

    Quando já existe ao menos uma release cadastrada, a próxima deve iniciar
    exatamente no dia seguinte ao término (`end_at + 1 dia`) da release mais
    recente (ordenada por `-end_at`, `-id`), mantendo uma linha do tempo
    contínua sem lacunas.

    :param product: Instância de `Product`.
    :return: `datetime` com o `start_at` esperado ou `None` se não houver releases.
    """
    last_release = Release.objects.filter(product=product).order_by("-end_at", "-id").first()
    if last_release is None:
        return None
    return last_release.end_at + timedelta(days=1)


def update_release_end_at(release_id: int, new_end_at):
    """
    Atualiza o campo `end_at` de uma Release.

    Como a associação entre Release e `QualityAnalysis` é definida pela janela
    temporal `[start_at, end_at]`, alterar `end_at` redefine dinamicamente quais
    AQs pertencem à release sem necessidade de atualizar registros de análise.

    :param release_id: ID da Release a ser atualizada.
    :param new_end_at: Novo valor para o campo `end_at`.
    :return: A Release atualizada.
    """
    release = Release.objects.get(id=release_id)
    release.end_at = new_end_at
    release.save()

    return release
