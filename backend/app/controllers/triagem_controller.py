"""Controller da triagem coletiva: converte erros de negócio em HTTP."""

from datetime import date

from sqlalchemy.orm import Session

from app.controllers.alerta_controller import tratar_erro_alerta
from app.models.usuario_model import Usuario
from app.services.alerta_service import AlertaConfiguracaoInvalidaError
from app.services.indicador_service import (
    IndicadorNaoEncontradoError,
    IndicadorPermissaoError,
    IndicadorPeriodoInvalidoError,
)
from app.services.triagem_service import listar_triagem_alertas
from app.views.triagem_view import TriagemAlertasResponse


def listar_triagem_controller(
    db: Session,
    usuario: Usuario,
    escola_id: int | None = None,
    turma_id: int | None = None,
    data_inicio: date | None = None,
    data_fim: date | None = None,
    limite: int = 30,
    deslocamento: int = 0,
) -> TriagemAlertasResponse:
    try:
        return listar_triagem_alertas(
            db=db,
            usuario=usuario,
            escola_id=escola_id,
            turma_id=turma_id,
            data_inicio=data_inicio,
            data_fim=data_fim,
            limite=limite,
            deslocamento=deslocamento,
        )
    except (
        IndicadorNaoEncontradoError,
        IndicadorPermissaoError,
        IndicadorPeriodoInvalidoError,
        AlertaConfiguracaoInvalidaError,
    ) as erro:
        tratar_erro_alerta(erro)
