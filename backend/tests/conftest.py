"""Fixtures isoladas: testes não acessam o MySQL real."""

import os

os.environ.setdefault("DB_USER", "teste")
os.environ.setdefault("DB_PASSWORD", "teste")
os.environ.setdefault("DB_NAME", "teste")
os.environ.setdefault("JWT_SECRET_KEY", "chave-de-teste-com-mais-de-trinta-e-dois-caracteres")

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database.connection import Base
from app.models.aluno_model import Aluno
from app.models.escola_model import Escola
from app.models.frequencia_model import Frequencia
from app.models.intervencao_model import Intervencao  # noqa: F401
from app.models.turma_model import Turma
from app.models.usuario_model import Usuario


@pytest.fixture()
def dados_teste():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    db = Session(engine)
    try:
        escola_a = Escola(nome="Escola A", cidade="Recife", uf="PE", ativo=True)
        escola_b = Escola(nome="Escola B", cidade="Recife", uf="PE", ativo=True)
        db.add_all([escola_a, escola_b])
        db.flush()

        turma_a = Turma(
            nome="6A", serie="6º Ano", turno="Manhã",
            ano_letivo=2026, ativo=True, escola_id=escola_a.id,
        )
        turma_b = Turma(
            nome="6B", serie="6º Ano", turno="Tarde",
            ano_letivo=2026, ativo=True, escola_id=escola_b.id,
        )
        db.add_all([turma_a, turma_b])
        db.flush()

        alunos = [
            Aluno(nome="Aluno A", codigo_aluno="test-a", turma_id=turma_a.id),
            Aluno(nome="Aluno B", codigo_aluno="test-b", turma_id=turma_a.id),
            Aluno(nome="Aluno C", codigo_aluno="test-c", turma_id=turma_b.id),
        ]
        db.add_all(alunos)
        db.flush()

        from datetime import date, timedelta
        dias = [date(2026, 10, 1) + timedelta(days=i) for i in range(5)]
        for indice, dia in enumerate(dias):
            db.add(Frequencia(
                aluno_id=alunos[0].id, data=dia,
                situacao="AUSENTE" if indice < 2 else "PRESENTE",
            ))
            db.add(Frequencia(
                aluno_id=alunos[2].id, data=dia,
                situacao="PRESENTE",
            ))

        admin = Usuario(
            nome="Administrador de teste", matricula="test-admin",
            email="admin@exemplo.invalid", senha_hash="teste",
            perfil="ADMINISTRADOR", ativo=True, escola_id=escola_a.id,
        )
        coordenador = Usuario(
            nome="Coordenador de teste", matricula="test-coord",
            email="coord@exemplo.invalid", senha_hash="teste",
            perfil="COORDENADOR", ativo=True, escola_id=escola_a.id,
        )
        db.add_all([admin, coordenador])
        db.commit()

        yield {
            "db": db,
            "admin": admin,
            "coordenador": coordenador,
            "escola_a": escola_a,
            "escola_b": escola_b,
            "turma_a": turma_a,
            "alunos": alunos,
        }
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
