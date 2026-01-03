# Monitor de Consumo de Água para Home Assistant

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2023.1+-blue)

Integração customizada para o Home Assistant que monitora e projeta o consumo de água residencial através da leitura de hidrômetros (padrão SABESP ou similar).

## 📋 Funcionalidades

- ✅ **Múltiplas fontes de dados:**
  - Banco de dados interno do Home Assistant (recomendado)
  - Google Sheets (para sincronização online)
  - Arquivos Excel (.xlsx, .xls)
  - Arquivos CSV
- 📊 Cálculo de consumo diário automático
- 📈 **Projeção por mês calendário** (não apenas 30 dias)
- 💰 **Cálculo de custos** com faixas de tarifas configuráveis
- 🚰 **Cálculo de esgoto** separado (opcional)
- 🔍 Comparação entre leituras manuais e da concessionária
- 📱 **Campos de entrada** para registro manual fácil
- ⚠️ Alertas de divergência e consumo elevado
- 📉 **Histórico mensal** completo com custos
- 🎯 Validação automática de leituras

## 🚀 Instalação

### Método 1: HACS (Recomendado)

1. Abra o HACS no seu Home Assistant
2. Clique em "Integrações"
3. Clique no menu (⋮) no canto superior direito
4. Selecione "Repositórios personalizados"
5. Adicione a URL deste repositório
6. Clique em "Adicionar"
7. Procure por "Water Consumption Monitor"
8. Clique em "Instalar"

### Método 2: Manual

1. Copie a pasta `water_consumption_monitor` para o diretório `custom_components` do seu Home Assistant
2. Reinicie o Home Assistant

```bash
cd /config
mkdir -p custom_components
cd custom_components
git clone https://github.com/seu-usuario/water_consumption_monitor.git
```

## ⚙️ Configuração

### 1. Preparar a Planilha

Crie uma planilha com as seguintes colunas (os nomes podem variar):

| data_leitura | leitura | data_leitura_concessionaria | proxima_leitura_concessionaria |
|--------------|---------|----------------------------|--------------------------------|
| 2024-01-01   | 1234.5  | 2024-01-01                 | 2024-02-01                    |
| 2024-01-15   | 1250.8  |                            |                                |
| 2024-02-01   | 1268.2  | 2024-02-01                 | 2024-03-01                    |

**Colunas obrigatórias:**
- `data_leitura`: Data da leitura (formato: YYYY-MM-DD ou DD/MM/YYYY)
- `leitura`: Valor do hidrômetro em m³

**Colunas opcionais:**
- `data_leitura_concessionaria`: Data da leitura oficial da concessionária
- `proxima_leitura_concessionaria`: Data prevista para a próxima leitura oficial

### 2. Configurar Google Sheets (Opcional)

Se você for usar Google Sheets, precisa criar credenciais de API:

1. Acesse [Google Cloud Console](https://console.cloud.google.com/)
2. Crie um novo projeto
3. Ative a API do Google Sheets
4. Crie uma conta de serviço
5. Baixe o arquivo JSON com as credenciais
6. Compartilhe sua planilha com o email da conta de serviço

### 3. Adicionar Integração no Home Assistant

1. Vá em **Configurações** → **Dispositivos e Serviços**
2. Clique em **Adicionar Integração**
3. Procure por "Water Consumption Monitor"
4. Escolha o tipo de fonte de dados:

#### Opção A: Google Sheets
- **ID da Planilha**: Encontrado na URL da planilha (exemplo: `1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms`)
- **Nome da Aba**: Nome da worksheet (ex: "Leituras")
- **Credenciais JSON**: Cole todo o conteúdo do arquivo JSON baixado

#### Opção B: Arquivo Local
- **Caminho do Arquivo**: Caminho completo do arquivo (ex: `/config/water_readings.xlsx`)

5. Clique em **Enviar**

## 📊 Sensores Criados

Após a configuração, os seguintes sensores serão criados:

### `sensor.agua_ultima_leitura`
- **Valor**: Última leitura do hidrômetro (m³)
- **Atributos**:
  - `last_reading_date`: Data da última leitura

### `sensor.agua_consumo_medio_diario`
- **Valor**: Consumo médio diário nos últimos 30 dias (m³/dia)
- **Atributos**:
  - `daily_consumption`: Dicionário com consumo diário por data

### `sensor.agua_projecao_mensal`
- **Valor**: Projeção de consumo mensal (m³)

### `sensor.agua_projecao_30_dias`
- **Valor**: Projeção de consumo para os próximos 30 dias (m³)
- **Atributos**:
  - `start_date`: Data de início da projeção
  - `end_date`: Data de fim da projeção
  - `start_reading`: Leitura inicial
  - `projected_end_reading`: Leitura projetada
  - `daily_average`: Média diária
  - `consumption_history`: Histórico dos últimos 10 registros

### `sensor.agua_mes_atual`
- **Valor**: Consumo projetado para o mês atual (m³)
- **Atributos**:
  - `month_name`: Nome do mês
  - `days_elapsed`: Dias decorridos
  - `days_remaining`: Dias restantes
  - `consumption_so_far`: Consumo até agora
  - `daily_average`: Média diária
  - `projected_cost`: Custo projetado

### `sensor.agua_custo_mensal`
- **Valor**: Custo mensal projetado (R$)
- **Atributos**:
  - `water_cost`: Custo da água
  - `sewage_cost`: Custo do esgoto
  - `breakdown`: Detalhamento completo
  - `tariff_info`: Informações das tarifas

### `sensor.agua_historico_mensal`
- **Valor**: Número de meses com dados
- **Atributos**:
  - `history`: Histórico completo por mês
  - Consumo, custos, médias de cada mês

### `sensor.agua_comparacao_concessionaria`
- **Valor**: Status da comparação (`ok`, `divergente`, `Sem dados`)
- **Atributos**:
  - `utility_date`: Data da leitura da concessionária
  - `utility_reading`: Valor da leitura oficial
  - `manual_reading`: Valor da leitura manual
  - `difference`: Diferença entre as leituras
  - `percentage_difference`: Diferença percentual
  - `next_utility_date`: Data prevista da próxima leitura

## 🛠️ Serviços

### `water_consumption_monitor.add_reading`

Adiciona uma nova leitura do hidrômetro diretamente via automação.

**Exemplo de uso:**

```yaml
service: water_consumption_monitor.add_reading
data:
  date: "2024-01-15"
  reading: 1250.8
  utility_reading_date: "2024-01-15"  # Opcional
  next_utility_reading_date: "2024-02-15"  # Opcional
```

### `water_consumption_monitor.force_update`

Força a atualização dos dados da planilha.

```yaml
service: water_consumption_monitor.force_update
```

## 📱 Exemplos de Automação

### Adicionar leitura via Input Number

```yaml
automation:
  - alias: "Registrar Leitura de Água"
    trigger:
      - platform: state
        entity_id: input_button.registrar_leitura
    action:
      - service: water_consumption_monitor.add_reading
        data:
          date: "{{ now().strftime('%Y-%m-%d') }}"
          reading: "{{ states('input_number.leitura_agua') }}"
```

### Alerta de consumo elevado

```yaml
automation:
  - alias: "Alerta Consumo Alto"
    trigger:
      - platform: numeric_state
        entity_id: sensor.agua_consumo_medio_diario
        above: 1.5  # 1.5 m³/dia
    action:
      - service: notify.mobile_app
        data:
          title: "⚠️ Consumo de Água Elevado"
          message: >
            Consumo médio diário: {{ states('sensor.agua_consumo_medio_diario') }} m³/dia
            Projeção mensal: {{ states('sensor.agua_projecao_mensal') }} m³

### Alerta de divergência com concessionária

```yaml
automation:
  - alias: "Alerta Divergência Concessionária"
    trigger:
      - platform: state
        entity_id: sensor.agua_comparacao_concessionaria
        to: "divergente"
    action:
      - service: notify.mobile_app
        data:
          title: "⚠️ Divergência na Leitura"
          message: >
            Diferença de {{ state_attr('sensor.agua_comparacao_concessionaria', 'percentage_difference') }}%
            entre sua leitura e a da concessionária.
```

## 📈 Dashboard Lovelace

Exemplo de card para o dashboard:

```yaml
type: vertical-stack
cards:
  - type: entities
    title: Consumo de Água
    entities:
      - entity: sensor.agua_ultima_leitura
        name: Última Leitura
      - entity: sensor.agua_consumo_medio_diario
        name: Média Diária
      - entity: sensor.agua_projecao_mensal
        name: Projeção Mensal
      - entity: sensor.agua_comparacao_concessionaria
        name: Status Concessionária

  - type: history-graph
    title: Histórico de Consumo
    entities:
      - sensor.agua_consumo_medio_diario
    hours_to_show: 720  # 30 dias

  - type: gauge
    entity: sensor.agua_consumo_medio_diario
    min: 0
    max: 2
    severity:
      green: 0
      yellow: 1
      red: 1.5
    name: Consumo Diário
```

## 🐛 Solução de Problemas

### Erro ao conectar no Google Sheets

1. Verifique se a API do Google Sheets está ativada
2. Confirme que compartilhou a planilha com o email da conta de serviço
3. Valide o formato do JSON de credenciais

### Dados não estão atualizando

1. Execute o serviço `water_consumption_monitor.force_update`
2. Verifique os logs: **Configurações** → **Sistema** → **Logs**
3. Confirme que o formato das datas está correto

### Sensores não aparecem

1. Verifique se a integração está ativa em **Dispositivos e Serviços**
2. Reinicie o Home Assistant
3. Verifique se há dados válidos na planilha

## 📝 Estrutura da Planilha - Exemplo Completo

```csv
data_leitura,leitura,data_leitura_concessionaria,proxima_leitura_concessionaria
2024-01-01,1234.5,2024-01-01,2024-02-01
2024-01-05,1238.2,,
2024-01-10,1242.8,,
2024-01-15,1247.5,,
2024-01-20,1252.1,,
2024-01-25,1256.9,,
2024-02-01,1262.3,2024-02-01,2024-03-01
```

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor:

1. Faça um Fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/MinhaFeature`)
3. Commit suas mudanças (`git commit -m 'Adiciona MinhaFeature'`)
4. Push para a branch (`git push origin feature/MinhaFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 💬 Suporte

- 🐛 [Reportar Bug](https://github.com/seu-usuario/water_consumption_monitor/issues)
- 💡 [Solicitar Feature](https://github.com/seu-usuario/water_consumption_monitor/issues)
- 📖 [Documentação](https://github.com/seu-usuario/water_consumption_monitor/wiki)

## ✨ Agradecimentos

- Comunidade Home Assistant
- Inspirado nas necessidades de monitoramento residencial da SABESP
