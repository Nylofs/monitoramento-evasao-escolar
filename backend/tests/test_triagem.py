"""Testes da classificação e do isolamento de dados da triagem."""

from datetime import date
import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.database.connection import get_db
from app.routes.escola_routes import obter_usuario_atual
from app.services.triagem_service import listar_triagem_alertas
from app.services.indicador_service import IndicadorPeriodoInvalidoError


def test_classificacoes_e_total(dados_teste):
    dados = dados_teste
    resposta = listar_triagem_alertas(dados["db"], dados["admin"])
    assert resposta.total_alunos == 3
    assert len(resposta.itens) == 3
    por_nome = {item.nome_aluno: item for item in resposta.itens}
    assert por_nome["Aluno A"].nivel_alerta == "PRIORITARIO"
    assert por_nome["Aluno A"].total_ausencias == 2
    assert por_nome["Aluno A"].requer_acompanhamento is True
    assert por_nome["Aluno B"].nivel_alerta == "SEM_DADOS"
    assert por_nome["Aluno C"].nivel_alerta == "REGULAR"


def test_coordenador_nao_ve_outra_escola(dados_teste):
    d = dados_teste
    resposta = listar_triagem_alertas(d["db"], d["coordenador"])
    assert resposta.total_alunos == 2
    assert all(
        item.escola_id == d["escola_a"].id for item in resposta.itens
    )
    # Filtro malicioso não atravessa a autorização por escola.
    fora = listar_triagem_alertas(
        d["db"], d["coordenador"], escola_id=d["escola_b"].id
    )
    assert fora.total_alunos == 0
    assert fora.itens == []


def test_paginacao_acontece_antes_do_calculo(dados_teste):
    d = dados_teste
    primeira = listar_triagem_alertas(
        d["db"], d["admin"], limite=1, deslocamento=0
    )
    segunda = listar_triagem_alertas(
        d["db"], d["admin"], limite=1, deslocamento=1
    )
    assert primeira.total_alunos == 3
    assert len(primeira.itens) == len(segunda.itens) == 1
    assert primeira.itens[0].aluno_id != segunda.itens[0].aluno_id


def test_periodo_invalido(dados_teste):
    d = dados_teste
    with pytest.raises(IndicadorPeriodoInvalidoError):
        listar_triagem_alertas(
            d["db"], d["admin"],
            data_inicio=date(2026, 12, 2),
            data_fim=date(2026, 10, 1),
        )


def test_endpoint_autenticado_e_validacao(dados_teste):
    d = dados_teste

    def db_teste():
        yield d["db"]

    app.dependency_overrides[get_db] = db_teste
    app.dependency_overrides[obter_usuario_atual] = lambda: d["coordenador"]
    try:
        with TestClient(app) as client:
            resposta = client.get("/api/alertas/triagem?limite=1")
            assert resposta.status_code == 200, resposta.text
            conteudo = resposta.json()
            assert conteudo["total_alunos"] == 2
            assert len(conteudo["itens"]) == 1
            assert conteudo["itens"][0]["escola_id"] == d["escola_a"].id

            invalida = client.get("/api/alertas/triagem?limite=101")
            assert invalida.status_code == 422
    finally:
        app.dependency_overrides.clear()
