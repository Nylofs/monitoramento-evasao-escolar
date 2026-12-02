# Sistema de Monitoramento e Prevenção de Evasão Escolar

MVP acadêmico full stack, com **React 19 + Vite**, **FastAPI**, **SQLAlchemy** e **MySQL**.

## O que o sistema faz

- Autenticação JWT com papéis \`ADMINISTRADOR\`, \`GESTOR\` e \`COORDENADOR\`.
- Cadastro e consulta de escolas, turmas e alunos; desativação lógica conforme as regras do backend.
- Registro, correção, consulta e exclusão de frequências, sujeito às permissões.
- Indicadores e dashboard baseados nos registros de frequência.
- **Alertas operacionais calculados**, com níveis \`SEM_DADOS\`, \`DADOS_INSUFICIENTES\`, \`REGULAR\`, \`ATENCAO\` e \`PRIORITARIO\`.
- Triagem coletiva \`GET /api/alertas/triagem\`, com limite (máximo 100), deslocamento e filtros por escola, turma e período.
- Intervenções escolares com etapas, responsáveis, resultados e datas de contato.

> **Importante:** os alertas são classificações explicáveis calculadas em tempo de consulta. Não existe tabela de alertas nem um CRUD de alertas. As classificações não constituem previsão estatística de abandono escolar. O acompanhamento das ações deve ser registrado no módulo Intervenções.

## Requisitos

- Python 3.11+;
- Node.js compatível com a versão do Vite declarada em \`frontend/package.json\`;
- MySQL 8+;
- Git opcional para versionamento.

## 1. Preparar o MySQL

No MySQL Workbench, execute \`database/scripts/01_criar_banco.sql\`. Crie um usuário de banco com senha forte e permissão somente no banco da aplicação. **Não use a senha demonstrativa antiga do script \`02_criar_usuario.sql\`.** Caso ela já tenha sido utilizada, altere-a.

Em produção ou com dados reais, evite \`create_all\` como mecanismo de migração: adote migrations versionadas e backups.

## 2. Iniciar o backend (Windows PowerShell)

\`\`\`powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
\`\`\`

Edite \`backend/.env\` com suas credenciais MySQL e uma chave JWT aleatória e privada (32 caracteres ou mais).

\`\`\`powershell
python criar_tabelas.py
python -m uvicorn app.main:app --reload
\`\`\`

Documentação interativa: http://127.0.0.1:8000/docs

Crie contas de demonstração exclusivamente em um banco de **teste**. Não reutilize senhas ou usuários de teste em produção.

## 3. Iniciar o frontend

Em outro terminal:

\`\`\`powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
\`\`\`

Abra http://localhost:5173 e entre com uma conta autorizada.

## 4. Operações de alertas

- \`GET /api/alertas/alunos/{aluno_id}\`: alerta operacional individual;
- \`GET /api/alertas/turmas/{turma_id}\`: resumo por turma;
- \`GET /api/alertas/triagem?limite=20&deslocamento=0\`: triagem coletiva paginada;
- Os filtros \`escola_id\`, \`turma_id\`, \`data_inicio\` e \`data_fim\` são opcionais na triagem.
- A autorização restringe escola/turma **no SQLAlchemy**, não apenas na interface.
- \`total_alunos\` é o total autorizado antes da paginação; \`total_requer_acompanhamento_pagina\` representa apenas a página atual.
- Filtros de pesquisa e nível no React agem na página atual, não no universo todo.

## 5. Testes e qualidade

\`\`\`powershell
cd backend
python -m pip install pytest httpx
$env:PYTHONPATH = (Get-Location).Path
python -m pytest -q tests
\`\`\`

Os testes utilizam um **SQLite isolado em memória**, não acessam o MySQL cadastrado em \`.env\`.

\`\`\`powershell
cd frontend
npm ci
npm run build
npm run lint
\`\`\`

O workflow do GitHub Actions também executa esses comandos.

## 6. Organização

\`\`\`text
backend/app/
  models/        Tabelas e relacionamentos SQLAlchemy
  views/         Schemas Pydantic
  services/      Regras de negócio, indicadores, alertas
  controllers/   Tradução de erros para HTTP
  routes/        Endpoints e dependências
frontend/src/
  services/      Cliente HTTP e operações da API
  components/    Formulários e triagem
  pages/         Telas e gestão dos módulos
database/scripts/ Scripts de preparação
\`\`\`

## Verificações antes de usar com dados reais

- Proteger o ambiente por HTTPS, HTTPS + CORS limitado ao domínio oficial e configurações seguras de autenticação.
- Revisar retenção e auditoria de frequências/intervenções antes de permitir exclusão física.
- Validar LGPD, níveis de acesso, backup/restauração, política de senhas e expiração de sessões.
- Trocar quaisquer credenciais de demonstração e impedir compartilhamento de JWT em capturas de tela.
- Implementar migrations versionadas, monitoramento e testes de implantação antes de uso operacional.

**Status:** entrega técnica para **MVP acadêmico**. Não é certificação de conformidade, disponibilidade ou segurança de produção.
