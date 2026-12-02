"""GET coletivo de alertas, com autenticação e limites de paginação."""

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers.triagem_controller import listar_triagem_controller
from app.database.connection import get_db
from app.models.usuario_model import Usuario
from app.routes.escola_routes import obter_usuario_atual
from app.views.triagem_view import TriagemAlertasResponse


router = APIRouter(prefix="/api/alertas", tags=["Alertas de Risco"])


@router.get(
    "/triagem",
    response_model=TriagemAlertasResponse,
    summary="Triagem coletiva de alertas por alunos autorizados",
    description=(
        "Classificação operacional calculada a partir da frequência. "
        "Os alunos são paginados antes do cálculo; não é uma previsão "
        "estatística e não altera registros."
    ),
)
def consultar_triagem_route(
    escola_id: int | None = Query(default=None, gt=0),
    turma_id: int | None = Query(default=None, gt=0),
    data_inicio: date | None = Query(default=None),
    data_fim: date | None = Query(default=None),
    limite: int = Query(default=30, ge=1, le=100),
    deslocamento: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    return listar_triagem_controller(
        db=db,
        usuario=usuario,
        escola_id=escola_id,
        turma_id=turma_id,
        data_inicio=data_inicio,
        data_fim=data_fim,
        limite=limite,
        deslocamento=deslocamento,
    )
