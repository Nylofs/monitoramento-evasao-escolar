import { apiRequest, ApiError } from "./apiClient";

// Contrato real do backend: GET /api/alertas/triagem.
// Alertas são classificações calculadas, não registros persistidos.
const ROTA_TRIAGEM = "/api/alertas/triagem";

function validarId(valor, campo) {
    if (valor === "" || valor === null || valor === undefined) return undefined;
    const id = Number(valor);
    if (!Number.isSafeInteger(id) || id <= 0) {
        throw new Error("Informe um identificador válido para " + campo + ".");
    }
    return id;
}

export async function consultarTriagemAlertas({
    token,
    escolaId = "",
    turmaId = "",
    dataInicio = "",
    dataFim = "",
    limite = 30,
    deslocamento = 0,
    signal,
}) {
    if (!token) {
        throw new ApiError("É necessário estar autenticado.", 401);
    }
    if (dataInicio && dataFim && dataInicio > dataFim) {
        throw new Error("A data inicial não pode ser posterior à data final.");
    }
    if (!Number.isInteger(limite) || limite < 1 || limite > 100) {
        throw new Error("O limite de resultados deve estar entre 1 e 100.");
    }
    if (!Number.isInteger(deslocamento) || deslocamento < 0) {
        throw new Error("O deslocamento da página é inválido.");
    }

    const resposta = await apiRequest(ROTA_TRIAGEM, {
        method: "GET",
        token,
        signal,
        params: {
            escola_id: validarId(escolaId, "escola"),
            turma_id: validarId(turmaId, "turma"),
            data_inicio: dataInicio,
            data_fim: dataFim,
            limite,
            deslocamento,
        },
    });

    if (
        !resposta ||
        !Array.isArray(resposta.itens) ||
        !Number.isInteger(resposta.total_alunos)
    ) {
        throw new ApiError(
            "Formato inesperado do resumo de triagem. Confira o backend."
        );
    }

    return resposta;
}
