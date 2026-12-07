# HBDV 3D Studio — Arquitetura revisada

## Estado desta revisão

A arquitetura revisada foi aprovada antes do início da Fase 2. A autenticação
está implementada no backend e no frontend. As Fases 3 e 4 também foram
implementadas. Arquivos marcados com essas fases existem; os demais módulos
permanecem planejados.

## Árvore completa atualizada (implementado e planejado)

```text
HBDV 3D Studio/
├── ARCHITECTURE.md
├── .gitignore                            # Fase 2: segredos e artefatos locais
├── .env.example                         # planejado: configuração geral
├── compose.yaml                         # planejado
├── backend/
│   ├── Dockerfile                       # planejado
│   ├── .env.example                     # Fase 2: variáveis de desenvolvimento
│   ├── pyproject.toml                   # Fases 2–4: dependências e testes
│   ├── gunicorn.conf.py                 # planejado
│   ├── app/
│   │   ├── __init__.py                  # Fases 2–4: factory e rotas Flask
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── auth/                # Fase 2: rotas de autenticação
│   │   │       │   ├── __init__.py
│   │   │       │   └── routes.py
│   │   │       ├── websocket/           # Fase 3: namespace /preview
│   │   │       │   └── __init__.py
│   │   │       ├── catalog/             # Fase 4: catálogo, malha e STL
│   │   │       │   ├── __init__.py
│   │   │       │   └── routes.py
│   │   │       ├── cache/
│   │   │       ├── catalog/
│   │   │       │   ├── vases/
│   │   │       │   ├── lamps/
│   │   │       │   ├── containers/
│   │   │       │   ├── desk_accessories/
│   │   │       │   ├── organizers/
│   │   │       │   ├── trays/
│   │   │       │   ├── supports/
│   │   │       │   └── custom/
│   │   │       ├── calculations/
│   │   │       ├── collections/
│   │   │       ├── exports/
│   │   │       ├── models/
│   │   │       ├── multicolor/
│   │   │       ├── patterns/
│   │   │       ├── presets/
│   │   │       ├── printers/
│   │   │       ├── projects/
│   │   │       ├── textures/
│   │   │       ├── validation/
│   │   │       └── websocket/
│   │   ├── cache/
│   │   │   ├── geometry/
│   │   │   ├── mesh/
│   │   │   ├── patterns/
│   │   │   ├── stl/
│   │   │   └── textures/
│   │   ├── catalog/
│   │   │   └── definitions/
│   │   │       ├── collections/
│   │   │       ├── models/
│   │   │       ├── patterns/
│   │   │       ├── presets/
│   │   │       └── textures/
│   │   ├── cadquery/
│   │   │   ├── __init__.py              # Fase 4
│   │   │   ├── generators/
│   │   │   │   ├── __init__.py          # Fase 4
│   │   │   │   ├── containers.py       # Fase 4: potes e tampas
│   │   │   │   ├── custom.py           # Fase 4: SVG e texto 3D
│   │   │   │   ├── desk_accessories.py # Fase 4: modelos de mesa
│   │   │   │   ├── lamps.py            # Fase 4: abajures
│   │   │   │   ├── organizers.py       # Fase 4
│   │   │   │   ├── supports.py         # Fase 4
│   │   │   │   ├── trays.py            # Fase 4
│   │   │   │   └── vases.py            # Fase 4: vasos
│   │   │   ├── patterns/
│   │   │   ├── shared/
│   │   │   │   ├── __init__.py         # Fase 4
│   │   │   │   ├── geometry.py         # Fase 4: sólidos, roscas e triangulação
│   │   │   │   └── svg.py              # Fase 4: parsing e extrusão SVG
│   │   │   └── textures/
│   │   ├── core/
│   │   │   └── config.py                # Fases 2–3
│   │   ├── db/
│   │   │   ├── __init__.py              # Fase 2
│   │   │   └── database.py              # Fase 2
│   │   ├── models/
│   │   │   ├── __init__.py              # Fase 2
│   │   │   ├── auth_session.py          # Fase 2
│   │   │   ├── password_reset.py        # Fase 2
│   │   │   └── user.py                  # Fase 2
│   │   ├── schemas/
│   │   │   ├── auth.py                  # Fase 2
│   │   │   ├── catalog.py               # Fase 4: schemas e validação paramétrica
│   │   │   ├── catalog_preview.py       # Fase 4: protocolo de preview CAD
│   │   │   └── preview.py               # Fase 3
│   │   ├── services/
│   │   │   ├── auth/                    # Fase 2
│   │   │   │   ├── email.py
│   │   │   │   └── service.py
│   │   │   ├── cache/
│   │   │   ├── calculations/
│   │   │   ├── catalog/
│   │   │   │   ├── __init__.py          # Fase 4
│   │   │   │   ├── containers.py
│   │   │   │   ├── custom.py
│   │   │   │   ├── desk_accessories.py
│   │   │   │   ├── lamps.py
│   │   │   │   ├── organizers.py
│   │   │   │   ├── registry.py
│   │   │   │   ├── supports.py
│   │   │   │   ├── trays.py
│   │   │   │   └── vases.py
│   │   │   ├── collections/
│   │   │   ├── exports/
│   │   │   ├── mesh/
│   │   │   ├── multicolor/
│   │   │   ├── patterns/
│   │   │   ├── presets/
│   │   │   ├── printers/
│   │   │   ├── projects/
│   │   │   ├── textures/
│   │   │   └── validation/
│   │   ├── websocket/
│   │   │   ├── __init__.py              # Fase 3
│   │   │   └── socket_server.py         # Fases 3–4
│   │   └── appdata/
│   ├── tests/
│   │   ├── conftest.py                  # Fase 2
│   │   ├── integration/
│   │   │   ├── api/
│   │   │   │   ├── test_auth_routes.py  # Fase 2
│   │   │   │   └── test_catalog_routes.py # Fase 4
│   │   │   └── websocket/
│   │   │       ├── test_catalog_preview.py # Fase 4
│   │   │       └── test_preview_socket.py # Fase 3
│   │   └── unit/
│   │       ├── cadquery/
│   │       └── services/
│   │           ├── test_auth_schemas.py  # Fase 2
│   │           ├── test_catalog.py       # Fase 4
│   │           └── test_preview_schema.py # Fase 3
│   └── run.py                            # Fase 3: servidor local HTTP/WebSocket
├── frontend/
│   ├── Dockerfile                       # planejado
│   ├── package.json                     # Fases 2–4
│   ├── package-lock.json                # Fases 2–4: dependências reproduzíveis
│   ├── vite.config.ts                   # Fases 2–3
│   ├── tailwind.config.ts               # Fase 2
│   ├── postcss.config.js                # Fase 2
│   ├── tsconfig.json                    # Fase 2
│   ├── index.html                       # Fase 2
│   ├── public/
│   ├── src/
│   │   ├── api/
│   │   │   ├── client.ts                # Fase 2: API e chamadas de autenticação
│   │   │   └── websocket/
│   │   ├── main.tsx                     # Fase 2: inicialização React
│   │   ├── app/
│   │   │   └── App.tsx                  # Fases 2–3: rotas e proteção de páginas
│   │   ├── components/
│   │   │   ├── layout/
│   │   │   └── shared/
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   │   ├── auth-context.tsx     # Fase 2: sessão no cliente
│   │   │   │   ├── components/
│   │   │   │   │   ├── AuthForm.tsx
│   │   │   │   │   └── AuthShell.tsx
│   │   │   │   └── pages/
│   │   │   │       ├── AccountPage.tsx
│   │   │   │       ├── ForgotPasswordPage.tsx
│   │   │   │       ├── LoginPage.tsx
│   │   │   │       ├── RegisterPage.tsx
│   │   │   │       └── ResetPasswordPage.tsx
│   │   │   ├── catalog/
│   │   │   │   ├── api.ts               # Fase 4: catálogo e STL
│   │   │   │   ├── types.ts             # Fase 4: contratos do catálogo
│   │   │   │   ├── components/
│   │   │   │   │   └── ParameterEditor.tsx
│   │   │   │   └── categories/
│   │   │   │       ├── ContainersCategory.tsx
│   │   │   │       ├── CustomCategory.tsx
│   │   │   │       ├── DeskAccessoriesCategory.tsx
│   │   │   │       ├── LampsCategory.tsx
│   │   │   │       ├── OrganizersCategory.tsx
│   │   │   │       ├── SupportsCategory.tsx
│   │   │   │       ├── TraysCategory.tsx
│   │   │   │       └── VasesCategory.tsx
│   │   │   ├── collections/
│   │   │   ├── materials/
│   │   │   ├── multicolor/
│   │   │   ├── presets/
│   │   │   ├── printers/
│   │   │   ├── projects/
│   │   │   ├── patterns/
│   │   │   ├── textures/
│   │   │   ├── validation/
│   │   │   └── viewer/
│   │   │       ├── StudioViewerPage.tsx # Fases 3–4: workspace e geração
│   │   │       ├── ViewerCanvas.tsx     # Fases 3–4: cena e malha CAD
│   │   │       ├── ViewerControls.tsx   # Fases 3–4: parâmetros e STL
│   │   │       ├── geometry.ts          # Fase 3: sólido de referência local
│   │   │       ├── types.ts             # Fases 3–4
│   │   │       ├── mesh/
│   │   │       └── websocket/
│   │   │           └── usePreviewSocket.ts # Fase 3
│   │   ├── hooks/
│   │   ├── stores/
│   │   ├── styles/
│   │   │   └── index.css                # Fases 2–4
│   │   ├── types/
│   │   │   ├── composition/
│   │   │   ├── mesh/
│   │   │   ├── model/
│   │   │   ├── multicolor/
│   │   │   ├── pattern/
│   │   │   ├── texture/
│   │   │   └── validation/
│   │   └── utils/
│   └── tests/
│       ├── integration/
│       └── unit/
│           └── viewer-geometry.test.ts  # Fase 3
├── docker/
│   ├── backend/
│   └── frontend/
└── data/
    ├── cache/
    │   ├── geometry/
    │   ├── mesh/
    │   ├── patterns/
    │   ├── stl/
    │   └── textures/
    ├── exports/
    ├── fonts/
    ├── meshes/
    ├── sqlite/
    └── uploads/
```

Pastas de categoria representam editores e famílias de geradores, não um
diretório por produto. Os catálogos de modelos, padrões, texturas, presets e
coleções são registros declarativos e versionados; adicionar centenas de
definições não exige alterar a topologia dos diretórios.

## Fase 2 — autenticação implementada

Rotas HTTP: `POST /api/auth/register`, `POST /api/auth/login`,
`POST /api/auth/logout`, `GET /api/auth/me`, `POST /api/auth/forgot-password`
e `POST /api/auth/reset-password`. A API retorna erros JSON com código e
mensagem estáveis.

O JWT é armazenado em cookie `HttpOnly`, `SameSite=Lax`, com escopo `/api` e
`Secure` habilitado por configuração de produção. Tokens de acesso têm expiração
e `jti` persistido; logout revoga a sessão no SQLite. Senhas são armazenadas com
hash scrypt do Werkzeug, nunca em texto. Recuperação usa token aleatório de uso
único, somente o hash do token é persistido, a validade é limitada e a resposta
pública não revela se o email está cadastrado. SMTP é necessário para enviar
redefinições; falhas de entrega ficam registradas no log operacional sem
alterar a resposta pública genérica.

As mutações de autenticação exigem JSON e validam a origem quando o navegador
envia o cabeçalho `Origin`; CORS aceita apenas as origens configuradas. A
configuração de produção recusa segredos de exemplo, segredos iguais e cookies
sem `Secure`.

### Executar localmente

Requisitos: Python 3.12 e Node.js/npm.

1. No PowerShell, na raiz do projeto:

   ```powershell
   Copy-Item backend\.env.example backend\.env
   py -3.12 -m venv backend\.venv
   backend\.venv\Scripts\python.exe -m pip install -e "backend[test]"
   ```

2. Em um terminal, inicie o backend:

   ```powershell
   Set-Location backend
   .venv\Scripts\python.exe run.py
   ```

3. Em outro terminal, instale e inicie o frontend:

   ```powershell
   Set-Location frontend
   npm install
   npm run dev
   ```

4. Abra `http://localhost:5173`. Cadastro e login estão disponíveis sem SMTP.
   Para recuperação, configure `SMTP_HOST`, `SMTP_FROM`, credenciais e TLS em
   `backend/.env`; sem SMTP, o endpoint retorna indisponibilidade explícita.
   Antes de produção, forneça segredos aleatórios distintos, `COOKIE_SECURE=true`,
   `ENVIRONMENT=production`, origens HTTPS confiáveis e SMTP válido.

Os testes de backend rodam a partir de `backend/` com
`.venv\Scripts\python.exe -m pytest -q`. Os testes de frontend/build usam
`npm test` e `npm run build`.

## Fase 3 — visualizador 3D

`/studio/viewer` é uma rota protegida pela sessão da Fase 2 e pode ser aberta
pela página da conta. O painel fornece parâmetros dimensionais em milímetros.
Alterações recriam imediatamente a geometria local de referência; o WebSocket
é autenticado pelo mesmo cookie JWT, coalesce mudanças rápidas e confirma a
revisão dos parâmetros recebidos.

A cena React Three Fiber implementa grade Three.js, luz ambiente/hemisférica e
direcional, câmera e controles OrbitControls para rotação, pan e zoom por mouse,
toque e botões. Wireframe permite inspecionar os polígonos do preview. Geometrias
derivadas são descartadas ao trocar parâmetros e ao desmontar o componente.

O preview de referência original da Fase 3 continua disponível até a seleção
de um modelo do catálogo. A geração de modelos reais, malhas CadQuery e STL foi
adicionada na Fase 4. Se o WebSocket estiver indisponível, os controles de
câmera continuam funcionando e a interface exibe o estado de conexão.

O namespace Socket.IO `/preview`, servido em `/api/socket.io`, exige JWT válido
no handshake e verifica novamente a sessão ao receber atualizações. O evento
`preview:parameters` usa protocolo versionado com UUID de requisição, revisão e
parâmetros limitados; a resposta `preview:ack` identifica aceite/rejeição e
revisão. Na Fase 4, o evento adicional `catalog:preview` valida parâmetros,
gera geometria CadQuery e retorna a malha triangulada do modelo selecionado. O
caminho HTTP e a sessão de usuário continuam separados dos eventos de preview.

### Dependências introduzidas na Fase 3

- Backend: `Flask-SocketIO` e `simple-websocket`, além do Socket.IO server no
  modo `threading`.
- Frontend: `three`, `@react-three/fiber`, `@react-three/drei` e
  `socket.io-client`; `@types/three` habilita contratos TypeScript do Three.js.
- Testes: `vitest` executa os testes unitários de geometria no runtime Node.
- Fase 4: backend adiciona `cadquery>=2.8,<3` para sólidos e exportação STL e
  `svgpathtools>=1.7,<2` para leitura de caminhos SVG na categoria Custom.
- A categoria Custom aceita um subconjunto validado de SVG e extrusão de texto
  com fontes disponíveis no sistema; não há upload/execução arbitrária de fontes.
- Na validação final, Vite/plugin React e Vitest foram atualizados para as linhas
  8/6/5, React Router para 7.18.7 e Socket.IO Client para 4.8.4. O override de
  `ws` 8.23.0 resolve a árvore transitiva vulnerável; `npm audit` reportou zero
  vulnerabilidades.

## Fase 4 — catálogo paramétrico e geração CadQuery

O catálogo registra 27 modelos em oito categorias (vasos, abajures, potes,
acessórios de mesa, organizadores, bandejas, suportes e Custom). O registry e
schemas centralizam IDs, defaults, limites e validação paramétrica. Geradores de
categoria reutilizam `cadquery/shared/geometry.py` para sólidos ocos, geometrias
de produto, roscas helicoidais reais, validação topológica, triangulação e
exportação STL; SVG é tratado pelo parser limitado em `cadquery/shared/svg.py`.

O visualizador carrega as definições do catálogo, edita os parâmetros por
schema, solicita malhas reais ao evento autenticado `catalog:preview` no
namespace `/preview` e exibe a geometria gerada pelo backend. As rotas HTTP
autenticadas são `GET /api/catalog/models`,
`POST /api/catalog/models/<model_id>/mesh` e
`POST /api/catalog/models/<model_id>/stl`. A malha é retornada para preview e o
endpoint STL produz bytes STL reais; a interface oferece download desse arquivo.

### Validação da Fase 4

- Backend: suíte completa, 76 testes aprovados.
- Frontend: 3 testes Vitest aprovados e build de produção Vite/TypeScript
  aprovado.
- Verificação focal: defaults dos 27 modelos gerados e triangulados; exportação
  STL exercitada para as famílias de vasos, abajures e potes.
- Limitação de ambiente: o projeto exige Python 3.12, mas a validação disponível
  foi executada com Python 3.14.7 e CadQuery 2.8.0 usando `--ignore-requires-python`;
  a compatibilidade com 3.12 ainda deve ser confirmada.
- O chunk lazy do visualizador continua acima do aviso de 500 kB (880,61 kB
  minificado / 235,93 kB gzip). O build é bem-sucedido; dividir o bundle é uma
  melhoria de desempenho, não um bloqueio funcional.

### Pendências antes da Fase 5

- Implementar volume, peso e consumo de filamento a partir de material e
  geometria; adicionar os materiais PLA, PETG, ABS, ASA e TPU.
- Fases futuras continuam responsáveis por OBJ/3MF, persistência de projetos,
  edição/duplicação/exclusão e biblioteca por usuário, além de perfis de
  impressora e validação completa do envelope.
- Texturas e padrões são estruturas arquiteturais, mas ainda não estão aplicados
  como composição ao catálogo implementado; multicor, coleções e presets também
  permanecem pendentes.
- Cache incremental, regeneração parcial, qualidade progressiva e jobs CAD
  canceláveis/concurrentes ainda não foram implementados.
- Docker/Compose e implantação Gunicorn compatível com WebSocket continuam
  pendentes.

## Fase 5 — estimativas geométricas PLA/PETG implementadas

A Fase 5 foi iniciada e restrita aos materiais `PLA` e `PETG`. A API calcula o
volume sólido da malha CadQuery, aplica o percentual de preenchimento como
hipótese geométrica e estima:

- peso em gramas usando densidades configuradas por material;
- comprimento de filamento em metros para bobina de 1,75 mm;
- volume efetivo reduzido pelo preenchimento selecionado.

O frontend oferece seleção entre `PLA` e `PETG`, controle de preenchimento de
0% a 100% e exibição do peso e comprimento estimados. Os resultados são
explicitamente estimativas geométricas e não substituem o resultado de um
slicer. Materiais além de PLA e PETG são rejeitados pela API.

### Validação da Fase 5

- Backend: 78 testes aprovados.
- Frontend: 3 testes Vitest aprovados e build de produção aprovado.
- O endpoint REST e o cálculo unitário cobrem PLA, PETG e rejeição de outros
  materiais.
- Limitação: preenchimento é uma hipótese linear simplificada; suportes,
  paredes, perímetro, fluxo, retração e gastos reais dependem de um perfil de
  slicer.

## Contratos de composição

### Modelo, textura e padrão

Uma composição é a união de referências versionadas, não um novo gerador:

```text
Composition
├── schema_version
├── model: { id, version, parameters }
├── texture: { id, version, parameters } | null
├── pattern: { id, version, parameters } | null
├── material
├── color_regions[]
├── printer_profile | null
└── options: { preview_quality, manufacturing_mode }
```

IDs são estáveis e independentes do nome exibido. Os parâmetros de cada
referência são validados contra seu schema versionado, com unidade, intervalo,
valor padrão e compatibilidade explícitos. Uma composição inválida ou uma
combinação incompatível deve retornar erros de validação tipados; não deve
silenciosamente omitir textura, padrão ou região.

**Modelo** descreve a forma-base e seus parâmetros dimensionais. **Padrão**
descreve uma distribuição espacial/motivo — por exemplo, a malha Voronoi,
hexagonal ou de escamas. **Textura** descreve o tratamento superficial e a
geometria repetitiva/física — por exemplo, a construção de crochê, rattan ou
corda e seus parâmetros. O compositor recebe as três descrições e coordena as
operações compartilhadas. Assim, vaso cilíndrico + crochê + Voronoi não requer
um modelo ou gerador composto novo.

Cada modelo declara capacidades geométricas e de fabricação. Cada textura
declara capacidades requeridas e efeitos (visual, físico ou ambos); cada padrão
declara domínio e parâmetros. O resolvedor valida a compatibilidade das
capacidades antes de gerar. Isso permite oferecer uma textura a qualquer modelo
compatível sem prometer combinações que não possam gerar geometria imprimível.

### Texturas paramétricas e biblioteca de padrões

Texturas são mantidas em `backend/app/cadquery/textures/`, registradas como
definições independentes e selecionáveis pelo frontend em
`frontend/src/features/textures/`. A arquitetura prevê:

- Lisa
- Estrias Verticais e Estrias Horizontais
- Ondulada e Espiral
- Colmeia, Hexagonal e Losangos
- Escamas e Voronoi
- Crochê, Tricô e Macramê
- Cestaria, Rattan e Fibra Natural
- Corda e Trama Náutica
- Geométrica Moderna

Padrões espaciais têm biblioteca própria em `backend/app/cadquery/patterns/` e
seleção em `frontend/src/features/patterns/`:

- Voronoi, Colmeia, Escamas e Hexagonal
- Ondas, Losangos e Geométricos

Cada textura e padrão registra schema próprio; não se presume um conjunto único
de controles. Exemplos de parâmetros de Crochê incluem profundidade, escala,
repetição horizontal/vertical e suavização. Voronoi define quantidade de células,
profundidade, suavização e escala. Schemas descrevem também limites seguros,
unidades, defaults e versão, permitindo gerar formulários a partir de dados.

Alguns rótulos, como Colmeia, Losangos e Escamas, aparecem nas duas bibliotecas
porque descrevem tanto uma topologia de distribuição quanto uma textura física
aplicada por essa topologia. IDs com namespaces e capacidades mantêm os dois papéis
distintos; uma implementação de padrão pode ser reutilizada pela textura em vez
de duplicada.

Separar bibliotecas permite compor um motivo com uma técnica de superfície sem
duplicar variantes de modelo. A textura pode usar um padrão como campo de
distribuição; ambos permanecem componentes independentes da composição e do
cache.

### Multicor e materiais regionais

O contrato de `color_regions[]` descreve regiões identificáveis do modelo,
referência de material, slot de paleta e regra de atribuição geométrica.
`backend/app/services/multicolor/` valida e particiona as regiões; o editor e
visualizador ficam em `frontend/src/features/multicolor/`. O limite inicial de
interface e composição é de quatro cores, com capacidade de schema até dezesseis.
Limites efetivamente disponíveis dependem do perfil e do formato de exportação.

Uma região não é simplesmente um hex color: material, região geométrica, slot de
filamento e metadados de exportação são informações distintas. Um contrato de
adaptador desacopla o domínio de integrações futuras com CFS Lite, Bambu AMS ou
sistemas equivalentes. A integração de hardware não faz parte da fase de
arquitetura nem pressupõe acesso direto ao equipamento.

### Coleções comerciais

Uma coleção agrupa referências a modelos, texturas, materiais e presets, além de
metadados de apresentação, ordenação, visibilidade e propriedade. Serviços em
`backend/app/services/collections/` e interfaces em
`frontend/src/features/collections/` gerem as coleções, sem copiar geometrias ou
definições.

Exemplos: Linha Crochê, Linha Escandinava, Linha Rattan, Linha Gamer, Linha Kids
e Linha Escritório. A autorização diferencia conteúdo global publicado de
coleções privadas ou comerciais; licenciamento e publicação serão regras de
domínio, não um filtro visual no frontend.

### Presets

Um preset reutilizável referencia IDs e versões de modelo, textura e padrão,
valores de parâmetros, material e opcionalmente configuração de regiões de cor.
É validado contra os schemas atuais antes de ser aplicado. Referências removidas
ou incompatíveis produzem um estado de migração explícito; não alteram o preset
silenciosamente.

## Pipeline CadQuery, preview e cache incremental

O pipeline conceitual em `services` orquestra operações, enquanto as
implementações geométricas ficam em `cadquery`:

1. Resolver IDs/versões e validar a composição e compatibilidade.
2. Gerar ou recuperar do cache a geometria-base do modelo.
3. Gerar ou recuperar o campo de padrão, quando presente.
4. Aplicar tratamento da textura à superfície/corpo compatível.
5. Particionar regiões multicor, quando definidas.
6. Produzir malha para preview e métricas de impressão.
7. Validar o sólido final e exportar o formato solicitado.

O fluxo é representado por estágios com dependências. Uma chave de cache inclui
ID e versão do algoritmo, parâmetros normalizados, versão do schema e qualidade
do artefato. Chaves downstream incluem as chaves dos estágios upstream. Trocar
apenas textura invalida o estágio de textura, os resultados que dependem dele
(malha final, validação e exportação), mas preserva a geometria-base. Alterar
apenas apresentação visual não invalida a geometria de fabricação. Trocar modelo
invalida os estágios dependentes da forma-base.

Artefatos intermediários são imutáveis e identificados por conteúdo. Cache é
descartável em `data/cache/`; `data/meshes/` guarda apenas malhas finais
referenciadas por projetos se a política de persistência exigir. `data/exports/`
não é cache e nunca deve ser apagado pela limpeza de cache. STL é formato sem
semântica de materiais/regiões; a estratégia multicor precisa preservar
atribuição por corpo/região em formatos que suportem essa informação.

## Operações CadQuery compartilhadas

`backend/app/cadquery/shared/` é o único local para primitivas e utilidades
geométricas transversais: `booleans/`, `geometry/`, `fillets/`, `chamfers/`,
`deformations/`, `texturization/`, `threads/`, `mesh/`, `optimization/` e
`validation/`. Geradores de categoria compõem essas operações, não as copiam.
Roscas e encaixes permanecem nesse núcleo compartilhado para compatibilidade
entre modelos.

Geradores por categoria cuidam da topologia específica do produto; um catálogo
de definições parametrizadas descreve modelos individuais. Não será criado um
arquivo de gerador por modelo quando uma família puder ser descrita por esquema e
algoritmo comum.

## Atualização em tempo real

HTTP permanece responsável por leitura/escrita convencional, autenticação,
catálogos e downloads. WebSocket em `app/websocket/` e
`api/routes/websocket/` transporta eventos de preview e progresso. Eventos
possuem versão do contrato, usuário/projeto/sessão autorizados, `request_id`,
`revision`, delta validado e estado resultante; respostas incluem revisão,
estágio, artefato/cache utilizado e erro tipado quando houver.

Mudanças são coalescidas por sessão; revisões antigas podem ser canceladas e não
podem substituir resultado mais recente. O backend comunica progresso e
referências de malha/artefato, em vez de transmitir STL inteiro em mensagens
WebSocket. A reconexão recupera estado pela revisão ou solicita um snapshot.
Sessões, salas e eventos sempre são verificados no servidor, nunca confiados
apenas ao identificador enviado pelo cliente.

## Validação de impressão e estimativas

`backend/app/services/validation/`, endpoint de validação e
`frontend/src/features/validation/` são preparados para analisar a geometria
final e o perfil de impressora. Resultados versionados incluem, conforme
suportado pelo algoritmo:

- espessura mínima e áreas de contato mínimas;
- ilhas/desconexões e componentes não ancorados;
- overhang e bridges;
- envelope e área máxima de impressão;
- volume, peso, tempo e custo estimados;
- avisos, severidade, referência geométrica e versão do validador.

Estimativas distinguem hipótese e medição: tempo/custo dependem de parâmetros
reais de fatiamento, material, perfil e preço. O sistema não deve apresentar
estimativas geométricas como resultado de um slicer quando nenhum slicer foi
executado. Validação ocorre sobre a geometria fabricável final, não apenas sobre
a malha de visualização.

## Responsabilidades dos módulos

### Backend

- `api/routes/`: contratos HTTP e conexão WebSocket; validação de transporte e
  delegação a casos de uso, sem construção direta de sólidos nas rotas.
- `core/`, `db/`, `models/`, `schemas/`: configuração, persistência SQLAlchemy/
  SQLite, entidades e contratos persistidos/transportados.
- `catalog/definitions/`: registros versionados de modelos, texturas, padrões e
  coleções; descobertos por registries tipados, sem dependência de uma tabela ou
  pasta exclusiva por item.
- `services/catalog/`: regras por categoria. `services/textures/`,
  `patterns/`, `multicolor/`, `collections/`, `presets/`, `validation/`,
  `cache/` e `mesh/` orquestram funcionalidades transversais.
- `cadquery/generators/`: construção apenas da geometria-base própria de cada
  família de produto.
- `cadquery/textures/` e `cadquery/patterns/`: operações composáveis e
  independentes do catálogo de modelos.
- `cadquery/shared/`: booleanos, arredondamentos, filetes, chamfers, deformações,
  texturização, roscas, geração/otimização de malha e validação geométrica,
  reutilizados por todas as categorias.
- `cache/`: leitura/escrita e invalidação por estágio; não contém regras de
  catálogo nem é a única fonte dos dados de projetos.
- `websocket/`: autenticação de conexão, salas, protocolo versionado,
  coalescência, cancelamento e publicação de estado/progresso.
- `tests/`: testes unitários de contratos, geradores e serviços; integração de
  HTTP, persistência, cache e WebSocket.

### Frontend

- `features/catalog/categories/`: seletores e formulários específicos por
  família, não centenas de telas independentes por SKU.
- `features/textures/` e `features/patterns/`: seleção e parâmetros gerados pelos
  schemas; controles não incorporam regras CadQuery.
- `features/viewer/`: React Three Fiber, câmera, grade, iluminação, wireframe,
  gestão/atualização de malha e estados de carregamento/erro.
- `features/multicolor/`: edição de regiões, slots e materiais com limite de
  quatro cores no fluxo inicial e schema compatível com dezesseis.
- `features/collections/` e `features/presets/`: navegação e reaproveitamento de
  referências, sem cópia de ativos.
- `features/validation/`: apresentação de avisos e estimativas com indicação de
  qualidade/origem.
- `api/`, `types/`, `stores/`, `hooks/`, `utils/`: transporte, contratos
  versionados, estado de edição e utilidades compartilhadas.

## Escala do catálogo

Alvos de capacidade sem alteração estrutural:

| Ativo | Volume previsto | Estratégia |
|---|---:|---|
| Modelos | 500+ | Definições versionadas por IDs e famílias de geradores |
| Texturas | 200+ | Registry independente e schemas de parâmetros por textura |
| Presets | 1.000+ | Registros persistidos que referenciam ativos por ID/versão |
| Coleções | 100+ | Agrupamentos de referências com política de acesso |

O produto cartesiano de modelos, texturas e padrões não será pré-gerado como
catálogo. Combinações válidas são resolvidas sob demanda por capacidades e
validações, e artefatos resultantes reutilizam cache incremental. SQLite deve
acompanhar esses volumes de metadados no início; o dimensionamento de concorrência,
consultas e tráfego será medido, sem assumir que volume de registros, sozinho,
exige troca imediata de banco.

## Persistência e arquivos

SQLite gerido por SQLAlchemy é destinado a metadados, contas, projetos,
configurações, referências de artefatos, presets e coleções. Conteúdo binário de
cache, malhas, uploads e exportações fica em volumes de arquivos separados.
`data/cache/` é descartável; `data/meshes/`, `data/exports/` e uploads seguem
políticas próprias de persistência, autorização, quota e retenção.

`data/fonts/` contém somente fontes autorizadas e instaladas pelo operador. Texto
3D usa fontes conhecidas; uploads de fontes não são executados nem confiados por
padrão. SVG passa por validação de tamanho, parsing de elementos permitidos e
normalização antes de chegar ao CadQuery.

Segredos, chaves JWT e credenciais SMTP vêm do ambiente/secrets de implantação,
nunca do repositório. Recuperação de senha usa tokens de uso único, expiração e
resposta pública que não revela se uma conta existe; esse fluxo está
implementado na Fase 2.

## Infraestrutura e execução

`compose.yaml` descreverá backend Flask/Gunicorn, frontend React/Vite e volumes
persistentes. A topologia de WebSocket deve selecionar explicitamente o servidor
e worker compatíveis; a API de transporte fica atrás de adaptador para permitir
evolução sem acoplar serviços de domínio a uma biblioteca. Geração CadQuery
pesada deverá ser executada em unidades de trabalho canceláveis e limitadas,
separadas da thread de conexão. Se houver múltiplas réplicas, cache, jobs e
salas WebSocket precisarão de coordenação compartilhada.

Stack prevista: Python 3.12, Flask, SQLAlchemy, SQLite, CadQuery, Gunicorn;
React, Vite, Three.js, React Three Fiber e Tailwind CSS; Docker e Docker Compose.

## Justificativa das adições desta revisão

| Adição | Justificativa |
|---|---|
| `cadquery/textures/` e `features/textures/` | Mantêm técnicas de superfície separadas dos modelos e reutilizáveis entre produtos compatíveis. |
| `cadquery/patterns/` e `features/patterns/` | Separam motivos/distribuições da técnica de textura e permitem a composição Model + Textura + Padrão. |
| `cadquery/shared/` | Concentra operações CadQuery exigidas e impede que geradores de categoria dupliquem booleanos, filetes, deformações, malha ou validação. |
| `services/multicolor/`, `features/multicolor/` | Modelam região, material e slot de hardware separadamente; iniciam com quatro cores e permitem até dezesseis sem fixar integração a um fabricante. |
| `services/collections/`, `features/collections/` | Organizam ativos por temas e regras comerciais usando referências, sem duplicação de modelos/texturas/presets. |
| `catalog/definitions/` | Torna os limites de 500 modelos, 200 texturas, 1.000 presets e 100 coleções dependentes de registros, não de novas pastas ou rotas para cada item. |
| `services/cache/`, `app/cache/`, `data/cache/` | Permitem chaves por estágio, reuso de geometria/malha e invalidação precisa sem misturar artefatos descartáveis com exportações. |
| rotas e contratos de validação | Centralizam capacidade de impressão, avisos e estimativas para todos os geradores. |
| rotas, serviços e clientes WebSocket | Propagam revisões, progresso, cancelamento e malhas novas em tempo real sem transmitir arquivos pesados no canal. |
| `data/fonts/` e fluxo Custom | Suportam texto 3D controlado e SVG validado sem tratar entradas arbitrárias como geometria confiável. |

## Gargalos futuros e mitigação arquitetural

| Gargalo | Impacto provável | Mitigação prevista |
|---|---|---|
| Booleanos CadQuery complexos e texturas físicas densas | CPU/RAM altos e previews lentos | Preview com níveis de detalhe, limites por schema, operações compartilhadas e cancelamento de revisões obsoletas. |
| Combinações arbitrárias de modelo/textura/padrão | Explosão combinatória e cache pouco reutilizado | Resolver compatibilidade por capacidades e gerar sob demanda; não enumerar o produto cartesiano. |
| Chaves/invalidação de cache incorretas | Resultados desatualizados ou recomputação excessiva | Chaves versionadas por estágio e conteúdo; testes de dependência e invalidação. |
| Malhas grandes em memória/WebSocket | Latência, uso de memória e reconexões custosas | Referenciar artefatos por ID/URL autorizada, comprimir/segmentar previews e reservar socket para eventos pequenos. |
| Multicor com regiões fragmentadas | Particionamento pesado ou exportações sem fidelidade | Limitar regiões iniciais, preservar mapeamento de região/material e validar capacidades do formato antes de exportar. |
| Voronoi, crochê, rattan e padrões de alta resolução | Crescimento rápido de polígonos e tempo de cálculo | Limites por parâmetros, estimativa de complexidade antes de gerar e qualidade progressiva. |
| SQLite com concorrência de escrita, jobs e WebSocket em várias réplicas | Bloqueios, contenção e estado divergente | Medir concorrência; manter arquivos fora do banco; adotar broker/cache compartilhado e planejar migração de metadados se métricas justificarem. |
| Gunicorn tradicional com conexões WebSocket longas | Workers ocupados ou incompatíveis com o protocolo | Escolher e testar explicitamente worker/servidor ASGI ou WebSocket compatível e separar geração CAD de conexões. |
| Validação de overhang/bridge/tempo apenas geométrica | Alertas incorretos ou falsa precisão | Versionar algoritmos e distinguir estimativa preliminar de resultado de slicer. |
| Uploads SVG/fontes não confiáveis | Consumo excessivo ou geometria malformada | Limites, sanitização, fontes aprovadas, isolamento da geração e erros explícitos. |

## Recomendações para as próximas fases

1. Aprovar o contrato de composição e a distinção funcional entre padrão (motivo
   espacial) e textura (técnica/tratamento de superfície), incluindo quais
   efeitos são apenas visuais e quais alteram a geometria imprimível.
2. Definir formato dos registros de catálogo, regras de versionamento/migração de
   schemas e política de compatibilidade antes de cadastrar muitos ativos.
3. Fazer uma prova de conceito mensurada de uma composição representativa
   (modelo-base + textura física + padrão + malha), incluindo qualidade de preview,
   topologia imprimível, consumo de memória e chave/invalidação de cache.
4. Escolher biblioteca de WebSocket e worker Gunicorn por teste executável de
   conexão persistente, reconexão, autenticação e modo de implantação; não assumir
   que o worker síncrono padrão atende conexões longas.
5. Definir execução assíncrona, limites de CPU/memória, cancelamento e broker de
   jobs antes de expor geração de alta complexidade a usuários concorrentes.
6. Definir política de retenção, quota, limpeza e autorização para cache,
   exportações, uploads e malhas persistidas; manter esses ciclos de vida
   distintos.
7. Decidir quais formatos preservam regiões e materiais multicor, e limitar a
   seleção da interface às capacidades reais de cada exportador e perfil.
8. Definir métricas/custos estimados e fronteira com eventual slicer para que
   previsões não aparentem precisão que a geometria isolada não fornece.
9. Aprovar política de fontes licenciadas, subconjunto SVG suportado e limites
   de entrada para a categoria Custom.
10. Manter a arquitetura de metadados desacoplada de SQLite o bastante para uma
    migração futura, mas evitar adicionar infraestrutura distribuída até testes
    de carga demonstrarem necessidade.

## Próxima etapa

As Fases 2, 3, 4 e 5 estão concluídas. A Fase 5 foi restrita a PLA e PETG.
Nenhum suporte a ABS, ASA ou TPU foi implementado. A próxima etapa depende de
nova autorização do usuário para continuar com exportações avançadas, projetos,
perfis de impressora ou validação completa.
