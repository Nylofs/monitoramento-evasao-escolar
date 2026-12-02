"""Triagem coletiva sem persistir 'alertas' ou contornar a autorização existente."""

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.aluno_model import Aluno
from app.models.escola_model import Escola
from app.models.turma_model import Turma
from app.models.usuario_model import Usuario
from app.services.alerta_service import gerar_alerta_aluno
from app.services.indicador_service import (
    validar_periodo_indicador,
    validar_usuario_ativo,
)
from app.views.triagem_view import TriagemAlertasResponse, TriagemAlunoItem


def listar_triagem_alertas(
    db: Session,
    usuario: Usuario,
    escola_id: int | None = None,
    turma_id: int | None = None,
    data_inicio: date | None = None,
    data_fim: date | None = None,
    limite: int = 30,
    deslocamento: int = 0,
) -> TriagemAlertasResponse:
    """Lista apenas alunos ativos de escolas ativas acessíveis ao usuário.

    Pagina ANTES de calcular os indicadores para limitar o custo da consulta.
    O total é de alunos autorizados, não de alertas materializados.
    """
    validar_usuario_ativo(usuario)
    periodo = validar_periodo_indicador(data_inicio, data_fim)

    consulta = (
        select(Aluno, Turma, Escola)
        .join(Turma, Aluno.turma_id == Turma.id)
        .join(Escola, Turma.escola_id == Escola.id)
        .where(
            Aluno.ativo.is_(True),
            Turma.ativo.is_(True),
            Escola.ativo.is_(True),
        )
    )

    # O filtro é aplicado NO BANCO, não apenas no React.
    if usuario.perfil != "ADMINISTRADOR":
        consulta = consulta.where(Escola.id == usuario.escola_id)
    if escola_id is not None:
        consulta = consulta.where(Escola.id == escola_id)
    if turma_id is not None:
        consulta = consulta.where(Turma.id == turma_id)

    total = db.scalar(
        select(func.count()).select_from(
            consulta.order_by(None).subquery()
        )
    ) or 0

    pagina = db.execute(
        consulta.order_by(Aluno.nome, Aluno.id)
        .offset(deslocamento)
        .limit(limite)
    ).all()

    itens = []
    for aluno, turma, escola in pagina:
        # Reutiliza as regras operacionais e o controle de acesso já testados.
        alerta = gerar_alerta_aluno(
            db=db,
            aluno_id=aluno.id,
            usuario=usuario,
            data_inicio=periodo.data_inicio,
            data_fim=periodo.data_fim,
        )
        indicador = alerta.indicador
        itens.append(
            TriagemAlunoItem(
                aluno_id=aluno.id,
                codigo_aluno=aluno.codigo_aluno,
                nome_aluno=aluno.nome,
                turma_id=turma.id,
                nome_turma=turma.nome,
                escola_id=escola.id,
                nome_escola=escola.nome,
                nivel_alerta=alerta.nivel_alerta,
                requer_acompanhamento=alerta.requer_acompanhamento,
                total_registros=indicador.resumo.total_registros,
                total_ausencias=indicador.resumo.total_ausencias,
                percentual_ausencia=(
                    indicador.percentuais.percentual_ausencia
                ),
                motivos=alerta.motivos,
            )
        )

    return TriagemAlertasResponse(
        total_alunos=total,
        limite=limite,
        deslocamento=deslocamento,
        total_requer_acompanhamento_pagina=sum(
            1 for item in itens if item.requer_acompanhamento
        ),
        data_inicio=periodo.data_inicio,
        data_fim=periodo.data_fim,
        itens=itens,
    )
