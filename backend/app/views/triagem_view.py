"""Contrato de triagem coletiva de alertas operacionais (somente leitura)."""

from datetime import date
from pydantic import BaseModel, Field

from app.views.alerta_view import NivelAlerta


class TriagemAlunoItem(BaseModel):
    aluno_id: int = Field(gt=0)
    codigo_aluno: str
    nome_aluno: str
    turma_id: int = Field(gt=0)
    nome_turma: str
    escola_id: int = Field(gt=0)
    nome_escola: str
    nivel_alerta: NivelAlerta
    requer_acompanhamento: bool
    total_registros: int = Field(ge=0)
    total_ausencias: int = Field(ge=0)
    percentual_ausencia: float | None = Field(default=None, ge=0, le=100)
    motivos: list[str]


class TriagemAlertasResponse(BaseModel):
    """Total autorizado ANTES da paginação; contagem de acompanhamento só da página."""
    total_alunos: int = Field(ge=0)
    limite: int = Field(ge=1, le=100)
    deslocamento: int = Field(ge=0)
    total_requer_acompanhamento_pagina: int = Field(ge=0)
    data_inicio: date | None = None
    data_fim: date | None = None
    itens: list[TriagemAlunoItem]
