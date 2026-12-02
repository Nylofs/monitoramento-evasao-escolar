import { useEffect, useMemo, useState } from "react";

import { consultarTriagemAlertas } from "../services/triagemAlertaService";

const NIVEIS = {
    PRIORITARIO: "Prioritário",
    ATENCAO: "Atenção",
    REGULAR: "Regular",
    DADOS_INSUFICIENTES: "Dados insuficientes",
    SEM_DADOS: "Sem dados",
};
const ORDEM = {
    PRIORITARIO: 0,
    ATENCAO: 1,
    DADOS_INSUFICIENTES: 2,
    SEM_DADOS: 3,
    REGULAR: 4,
};

function mensagemErro(erro) {
    if (erro.status === 401) return "Sessão expirada. Entre novamente.";
    if (erro.status === 403) return "Sem permissão para consultar esses alunos.";
    if (erro.status === 400 || erro.status === 422) {
        return erro.message || "Confira as datas e os filtros.";
    }
    return erro.message || "Não foi possível carregar a triagem.";
}

function percentual(valor) {
    return valor === null || valor === undefined
        ? "Sem dados"
        : Number(valor).toLocaleString("pt-BR", {
              minimumFractionDigits: 2,
              maximumFractionDigits: 2,
          }) + "%";
}

const VAZIO = {
    total_alunos: 0,
    total_requer_acompanhamento_pagina: 0,
    itens: [],
};

export default function PainelTriagemAlertas({ token }) {
    const [escolaId, setEscolaId] = useState("");
    const [turmaId, setTurmaId] = useState("");
    const [dataInicio, setDataInicio] = useState("");
    const [dataFim, setDataFim] = useState("");
    const [pesquisa, setPesquisa] = useState("");
    const [nivel, setNivel] = useState("");
    const [deslocamento, setDeslocamento] = useState(0);
    const [versao, setVersao] = useState(0);
    const [dados, setDados] = useState(VAZIO);
    const [selecionado, setSelecionado] = useState(null);
    const [carregando, setCarregando] = useState(true);
    const [erro, setErro] = useState("");

    const LIMITE = 20;

    useEffect(() => {
        const controle = new AbortController();
        let ativo = true;

        async function carregar() {
            try {
                const resposta = await consultarTriagemAlertas({
                    token,
                    escolaId,
                    turmaId,
                    dataInicio,
                    dataFim,
                    limite: LIMITE,
                    deslocamento,
                    signal: controle.signal,
                });
                if (!ativo) return;
                setDados(resposta);
                setErro("");
            } catch (falha) {
                if (!ativo || falha.name === "AbortError") return;
                setDados(VAZIO);
                setErro(mensagemErro(falha));
            } finally {
                if (ativo) setCarregando(false);
            }
        }

        carregar();
        return () => {
            ativo = false;
            controle.abort();
        };
    }, [token, escolaId, turmaId, dataInicio, dataFim, deslocamento, versao]);

    function redefinirPagina() {
        setDeslocamento(0);
        setSelecionado(null);
        setCarregando(true);
    }

    function atualizar() {
        setCarregando(true);
        setSelecionado(null);
        setVersao((atual) => atual + 1);
    }

    const filtrados = useMemo(() => {
        const termo = pesquisa.trim().toLocaleLowerCase("pt-BR");
        return dados.itens
            .filter((item) => !nivel || item.nivel_alerta === nivel)
            .filter((item) => (
                !termo ||
                [item.nome_aluno, item.codigo_aluno, item.aluno_id, item.nome_turma]
                    .map(String)
                    .join(" ")
                    .toLocaleLowerCase("pt-BR")
                    .includes(termo)
            ))
            .slice()
            .sort((a, b) => (
                (ORDEM[a.nivel_alerta] ?? 9) -
                (ORDEM[b.nivel_alerta] ?? 9)
            ));
    }, [dados.itens, pesquisa, nivel]);

    const detalhe = dados.itens.find((item) =>
        item.aluno_id === selecionado
    );

    return (
        <section className="triagem-alertas" aria-labelledby="triagem-titulo">
            <div className="triagem-alertas-topo">
                <div>
                    <h2 id="triagem-titulo">Triagem de risco de evasão</h2>
                    <p>
                        Classificação operacional calculada pela frequência.
                        Não representa previsão estatística de abandono.
                    </p>
                </div>
                <button
                    type="button"
                    className="triagem-alertas-botao"
                    onClick={atualizar}
                    disabled={carregando}
                >
                    {carregando ? "Carregando..." : "Atualizar triagem"}
                </button>
            </div>

            <div className="triagem-alertas-resumo" aria-live="polite">
                <div>
                    <span>Alunos autorizados com os filtros</span>
                    <strong>{dados.total_alunos}</strong>
                </div>
                <div>
                    <span>Precisam de acompanhamento nesta página</span>
                    <strong>{dados.total_requer_acompanhamento_pagina}</strong>
                </div>
                <div>
                    <span>Registros nesta página</span>
                    <strong>{dados.itens.length}</strong>
                </div>
            </div>

            <div className="triagem-alertas-filtros">
                <div className="triagem-alertas-campo">
                    <label htmlFor="triagem-escola">Escola (ID, opcional)</label>
                    <input
                        id="triagem-escola"
                        type="number"
                        min="1"
                        value={escolaId}
                        placeholder="Todas as autorizadas"
                        onChange={(evento) => {
                            setEscolaId(evento.target.value);
                            redefinirPagina();
                        }}
                    />
                </div>
                <div className="triagem-alertas-campo">
                    <label htmlFor="triagem-turma">Turma (ID, opcional)</label>
                    <input
                        id="triagem-turma"
                        type="number"
                        min="1"
                        value={turmaId}
                        placeholder="Todas as turmas"
                        onChange={(evento) => {
                            setTurmaId(evento.target.value);
                            redefinirPagina();
                        }}
                    />
                </div>
                <div className="triagem-alertas-campo">
                    <label htmlFor="triagem-inicio">Data inicial</label>
                    <input
                        id="triagem-inicio"
                        type="date"
                        value={dataInicio}
                        onChange={(evento) => {
                            setDataInicio(evento.target.value);
                            redefinirPagina();
                        }}
                    />
                </div>
                <div className="triagem-alertas-campo">
                    <label htmlFor="triagem-fim">Data final</label>
                    <input
                        id="triagem-fim"
                        type="date"
                        value={dataFim}
                        onChange={(evento) => {
                            setDataFim(evento.target.value);
                            redefinirPagina();
                        }}
                    />
                </div>
                <div className="triagem-alertas-campo">
                    <label htmlFor="triagem-busca">Buscar nesta página</label>
                    <input
                        id="triagem-busca"
                        type="search"
                        value={pesquisa}
                        placeholder="Nome, código ou turma"
                        onChange={(evento) => setPesquisa(evento.target.value)}
                    />
                </div>
                <div className="triagem-alertas-campo">
                    <label htmlFor="triagem-nivel">Nível nesta página</label>
                    <select
                        id="triagem-nivel"
                        value={nivel}
                        onChange={(evento) => setNivel(evento.target.value)}
                    >
                        <option value="">Todos os níveis</option>
                        {Object.entries(NIVEIS).map(([valor, rotulo]) => (
                            <option key={valor} value={valor}>{rotulo}</option>
                        ))}
                    </select>
                </div>
            </div>
            <p className="triagem-alertas-nota">
                Pesquisa e filtro por nível atuam apenas na página atual.
                Os filtros de escola, turma e período são aplicados no FastAPI.
            </p>

            {erro && (
                <p role="alert" className="triagem-alertas-mensagem triagem-alertas-mensagem--erro">
                    {erro}
                </p>
            )}
            {carregando && (
                <p role="status" className="triagem-alertas-mensagem">
                    Consultando indicadores e calculando classificações...
                </p>
            )}

            {!carregando && !erro && (
                <div className="triagem-alertas-lista">
                    <h3>Alunos nesta página — prioridade primeiro</h3>
                    {filtrados.length === 0 && (
                        <p className="triagem-alertas-vazio">
                            Nenhum aluno corresponde aos filtros nesta página.
                        </p>
                    )}
                    {filtrados.map((item) => (
                        <button
                            key={item.aluno_id}
                            type="button"
                            className={
                                "triagem-alertas-item " +
                                (selecionado === item.aluno_id
                                    ? "triagem-alertas-item--ativo"
                                    : "")
                            }
                            aria-pressed={selecionado === item.aluno_id}
                            onClick={() => setSelecionado(
                                selecionado === item.aluno_id
                                    ? null
                                    : item.aluno_id
                            )}
                        >
                            <strong>{item.nome_aluno}</strong>
                            <span>
                                {item.nome_turma} — {item.nome_escola} —
                                {NIVEIS[item.nivel_alerta] ?? item.nivel_alerta}
                            </span>
                            <small>
                                Ausências não justificadas: {item.total_ausencias}
                                {" / "}{item.total_registros} registros
                                {" · "}{percentual(item.percentual_ausencia)}
                            </small>
                        </button>
                    ))}
                </div>
            )}

            {!carregando && detalhe && (
                <div className="triagem-alertas-detalhes">
                    <div className="triagem-alertas-detalhes-topo">
                        <div>
                            <h3>Acompanhamento — {detalhe.nome_aluno}</h3>
                            <p>{NIVEIS[detalhe.nivel_alerta]}</p>
                        </div>
                        <button
                            type="button"
                            className="triagem-alertas-botao-secundario"
                            onClick={() => setSelecionado(null)}
                        >
                            Fechar detalhes
                        </button>
                    </div>
                    <dl>
                        <div>
                            <dt>Código do aluno</dt>
                            <dd>{detalhe.codigo_aluno}</dd>
                        </div>
                        <div>
                            <dt>Requer acompanhamento</dt>
                            <dd>{detalhe.requer_acompanhamento ? "Sim" : "Não"}</dd>
                        </div>
                        <div>
                            <dt>Percentual de ausência não justificada</dt>
                            <dd>{percentual(detalhe.percentual_ausencia)}</dd>
                        </div>
                        <div>
                            <dt>Registros analisados</dt>
                            <dd>{detalhe.total_registros}</dd>
                        </div>
                    </dl>
                    <h4>Motivos da classificação</h4>
                    <ul>
                        {detalhe.motivos.map((motivo, indice) => (
                            <li key={indice}>{motivo}</li>
                        ))}
                    </ul>
                    <p className="triagem-alertas-nota">
                        Para documentar ações de acompanhamento, utilize o módulo
                        Intervenções. A triagem não altera dados automaticamente.
                    </p>
                </div>
            )}

            <div className="triagem-alertas-topo">
                <button
                    type="button"
                    className="triagem-alertas-botao-secundario"
                    disabled={carregando || deslocamento === 0}
                    onClick={() => {
                        setDeslocamento(Math.max(0, deslocamento - LIMITE));
                        setSelecionado(null);
                        setCarregando(true);
                    }}
                >
                    Página anterior
                </button>
                <span>
                    {dados.total_alunos === 0
                        ? "0 resultados"
                        : (deslocamento + 1) + "–" +
                          Math.min(deslocamento + LIMITE, dados.total_alunos) +
                          " de " + dados.total_alunos}
                </span>
                <button
                    type="button"
                    className="triagem-alertas-botao"
                    disabled={carregando ||
                        deslocamento + LIMITE >= dados.total_alunos}
                    onClick={() => {
                        setDeslocamento(deslocamento + LIMITE);
                        setSelecionado(null);
                        setCarregando(true);
                    }}
                >
                    Próxima página
                </button>
            </div>
        </section>
    );
}
