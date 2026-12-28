# Network Manager

[Experimentar no navegador](https://yansp1.github.io/network.html) · [Portfólio](https://yansp1.github.io/)

Simulador de inventário para praticar atendimento de incidentes. A versão pública mantém alterações na memória da aba. Em modo local, a API usa SQLite e guarda as alterações entre sessões. Nenhum equipamento é consultado pela rede.

```mermaid
flowchart LR
  UI[Painel] --> API[FastAPI]
  API --> DB[(SQLite)]
  UI --> CSV[CSV filtrado]
```

## Executar com Python 3.12

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python -m uvicorn app:app --host 127.0.0.1
```

Abra http://127.0.0.1:8000/ e consulte o OpenAPI em /docs. Use apenas localmente, pois o laboratório não tem autenticação. Aponte INVENTORY_DB para outro arquivo se quiser separar laboratórios.

## Exercício

Inicie com 2 de 3 equipamentos online. Restaure a ONT, confira 100%, simule uma queda no Core RJ e filtre os offline. Exporte o CSV. Os contadores cobrem toda a rede e a tabela respeita o filtro. O painel exibe os 20 eventos mais recentes em UTC.

- GET /api/inventory retorna os dispositivos e o histórico recente.
- POST /api/devices aceita `{"name":"Switch 04","ip":"192.0.2.4"}`. IP repetido retorna 409 e IP fora do intervalo fictício retorna 422.
- POST /api/devices/1/toggle alterna o estado e registra o evento na mesma transação. Não repita automaticamente a operação.

Próximas etapas incluem autenticação por perfil, paginação do histórico e coleta de telemetria simulada em segundo plano.
