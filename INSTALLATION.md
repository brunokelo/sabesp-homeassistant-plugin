# Guia de Instalação Completo
## Monitor de Consumo de Água para Home Assistant

---

## 📋 Pré-requisitos

Antes de começar, certifique-se de ter:

- ✅ Home Assistant instalado e funcionando (versão 2023.1 ou superior)
- ✅ Acesso SSH ao Home Assistant (para instalação manual) OU HACS instalado
- ✅ Uma planilha com suas leituras de água (Google Sheets, Excel ou CSV)
- ✅ (Opcional) Credenciais da API do Google se usar Google Sheets

---

## 🚀 Método 1: Instalação via HACS (Recomendado)

### Passo 1: Adicionar Repositório Customizado

1. Abra o **HACS** no seu Home Assistant
2. Clique nos três pontos (⋮) no canto superior direito
3. Selecione **"Custom repositories"**
4. Cole a URL: `https://github.com/seu-usuario/water_consumption_monitor`
5. Selecione a categoria: **"Integration"**
6. Clique em **"Add"**

### Passo 2: Instalar a Integração

1. No HACS, clique em **"Explorar e Baixar Repositórios"**
2. Procure por **"Water Consumption Monitor"**
3. Clique na integração
4. Clique em **"Download"**
5. Selecione a última versão
6. Clique em **"Download"** novamente

### Passo 3: Reiniciar o Home Assistant

1. Vá em **Configurações** → **Sistema** → **Reiniciar**
2. Aguarde o Home Assistant reiniciar completamente

---

## 🛠️ Método 2: Instalação Manual

### Passo 1: Baixar os Arquivos

```bash
# Conecte-se ao seu Home Assistant via SSH
ssh [email protected]

# Navegue até o diretório de configuração
cd /config

# Crie o diretório custom_components se não existir
mkdir -p custom_components

# Entre no diretório
cd custom_components

# Clone o repositório (ou baixe o ZIP e extraia)
git clone https://github.com/seu-usuario/water_consumption_monitor.git

# OU, se baixou o ZIP:
# unzip water_consumption_monitor.zip
```

### Passo 2: Verificar a Estrutura

Certifique-se de que a estrutura está assim:

```
/config/
└── custom_components/
    └── water_consumption_monitor/
        ├── __init__.py
        ├── manifest.json
        ├── const.py
        ├── config_flow.py
        ├── sensor.py
        ├── data_processor.py
        ├── spreadsheet_reader.py
        ├── services.yaml
        └── translations/
            └── pt-BR.json
```

### Passo 3: Instalar Dependências (Opcional)

Se o Home Assistant não instalar automaticamente:

```bash
# Instalar dependências Python
pip install gspread oauth2client openpyxl pandas
```

### Passo 4: Reiniciar o Home Assistant

```bash
# Reinicie via interface ou comando
ha core restart
```

---

## 📊 Preparar a Planilha

### Opção A: Google Sheets

#### 1. Criar a Planilha

1. Acesse [Google Sheets](https://sheets.google.com)
2. Crie uma nova planilha
3. Nomeie a aba como **"Leituras"** (ou outro nome de sua escolha)
4. Adicione as colunas:

| data_leitura | leitura | data_leitura_concessionaria | proxima_leitura_concessionaria |
|--------------|---------|----------------------------|--------------------------------|
| 2024-01-01   | 1234.5  | 2024-01-01                 | 2024-02-01                    |

#### 2. Configurar API do Google

1. Acesse [Google Cloud Console](https://console.cloud.google.com/)
2. Crie um novo projeto:
   - Clique em **"Criar Projeto"**
   - Dê um nome (ex: "HomeAssistant-Agua")
   - Clique em **"Criar"**

3. Ative as APIs necessárias:
   - No menu, vá em **"APIs e Serviços"** → **"Biblioteca"**
   - Procure por **"Google Sheets API"**
   - Clique em **"Ativar"**
   - Procure por **"Google Drive API"**
   - Clique em **"Ativar"**

4. Crie uma Conta de Serviço:
   - Vá em **"APIs e Serviços"** → **"Credenciais"**
   - Clique em **"Criar Credenciais"** → **"Conta de serviço"**
   - Dê um nome (ex: "homeassistant-reader")
   - Clique em **"Criar e Continuar"**
   - Em "Papel", selecione **"Proprietário"** ou **"Editor"**
   - Clique em **"Concluir"**

5. Gerar Chave JSON:
   - Clique na conta de serviço criada
   - Vá na aba **"Chaves"**
   - Clique em **"Adicionar Chave"** → **"Criar nova chave"**
   - Selecione **"JSON"**
   - Clique em **"Criar"**
   - O arquivo JSON será baixado automaticamente

6. Compartilhar a Planilha:
   - Abra o arquivo JSON baixado
   - Copie o email que está em `"client_email"` (ex: [email protected])
   - Volte para sua planilha do Google Sheets
   - Clique em **"Compartilhar"**
   - Cole o email da conta de serviço
   - Dê permissão de **"Editor"**
   - Clique em **"Enviar"**

7. Anotar o ID da Planilha:
   - Na URL da planilha, copie o ID:
   - `https://docs.google.com/spreadsheets/d/`**`1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms`**`/edit`
   - O ID é a parte em negrito

### Opção B: Arquivo Local (Excel ou CSV)

1. Crie um arquivo Excel (.xlsx) ou CSV (.csv)
2. Adicione as mesmas colunas da tabela acima
3. Salve o arquivo em um local acessível pelo Home Assistant:
   - Recomendado: `/config/water_readings.xlsx`

---

## ⚙️ Configurar a Integração

### Passo 1: Adicionar a Integração

1. No Home Assistant, vá em **Configurações**
2. Clique em **"Dispositivos e Serviços"**
3. Clique no botão **"+ Adicionar Integração"** (canto inferior direito)
4. Procure por **"Water Consumption Monitor"**
5. Clique na integração

### Passo 2: Escolher Tipo de Fonte

Selecione o tipo de fonte de dados:
- **Google Sheets**: Se usar planilha online
- **Arquivo Local**: Se usar arquivo Excel/CSV

### Passo 3A: Configurar Google Sheets

Se escolheu Google Sheets, preencha:

1. **ID da Planilha**: Cole o ID copiado anteriormente
2. **Nome da Aba**: Digite "Leituras" (ou o nome que você usou)
3. **Credenciais JSON**: Abra o arquivo JSON baixado, copie TODO o conteúdo e cole aqui

Exemplo do JSON:
```json
{
  "type": "service_account",
  "project_id": "seu-projeto",
  "private_key_id": "...",
  "private_key": "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n",
  "client_email": "[email protected]",
  ...
}
```

### Passo 3B: Configurar Arquivo Local

Se escolheu Arquivo Local, preencha:

1. **Caminho do Arquivo**: Digite o caminho completo
   - Exemplo: `/config/water_readings.xlsx`
   - Exemplo: `/config/water_readings.csv`

### Passo 4: Finalizar

1. Clique em **"Enviar"**
2. Se tudo estiver correto, a integração será adicionada
3. Aguarde alguns segundos para a primeira leitura

---

## 🎯 Verificar Instalação

### Verificar Sensores

1. Vá em **Ferramentas de Desenvolvimento** → **Estados**
2. Procure por:
   - `sensor.agua_ultima_leitura`
   - `sensor.agua_consumo_medio_diario`
   - `sensor.agua_projecao_mensal`
   - `sensor.agua_projecao_30_dias`
   - `sensor.agua_comparacao_concessionaria`

### Verificar Serviços

1. Vá em **Ferramentas de Desenvolvimento** → **Serviços**
2. Procure por:
   - `water_consumption_monitor.add_reading`
   - `water_consumption_monitor.force_update`

---

## 🔧 Configuração Adicional (Opcional)

### Adicionar Inputs para Registro Manual

Adicione ao seu `configuration.yaml`:

```yaml
input_number:
  leitura_agua:
    name: Leitura do Hidrômetro
    min: 0
    max: 999999
    step: 0.1
    mode: box
    unit_of_measurement: "m³"

input_button:
  registrar_leitura:
    name: Registrar Leitura
```

Depois, reinicie o Home Assistant.

### Criar Automação Básica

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
          reading: "{{ states('input_number.leitura_agua') | float }}"
```

---

## ❓ Solução de Problemas

### Erro: "Integração não encontrada"

**Solução:**
1. Verifique se copiou todos os arquivos corretamente
2. Reinicie o Home Assistant
3. Verifique os logs em **Configurações** → **Sistema** → **Logs**

### Erro: "Cannot connect to Google Sheets"

**Solução:**
1. Verifique se a API do Google Sheets está ativada
2. Certifique-se de compartilhar a planilha com o email da conta de serviço
3. Verifique se o JSON está completo e correto

### Erro: "Invalid file path"

**Solução:**
1. Verifique se o caminho está correto
2. Certifique-se de que o arquivo existe
3. Verifique as permissões do arquivo

### Sensores não atualizam

**Solução:**
1. Execute manualmente: `water_consumption_monitor.force_update`
2. Verifique se há dados na planilha
3. Verifique o formato das datas (YYYY-MM-DD ou DD/MM/YYYY)

### Dados inválidos

**Solução:**
1. Certifique-se de que as colunas têm os nomes corretos
2. Verifique se as datas estão no formato correto
3. Verifique se os valores numéricos estão corretos (sem vírgulas extras)

---

## 📞 Suporte

Se precisar de ajuda:

- 📖 [Documentação Completa](https://github.com/seu-usuario/water_consumption_monitor/wiki)
- 🐛 [Reportar Bug](https://github.com/seu-usuario/water_consumption_monitor/issues)
- 💡 [Solicitar Feature](https://github.com/seu-usuario/water_consumption_monitor/issues)
- 💬 [Fórum da Comunidade](https://community.home-assistant.io/)

---

## ✅ Próximos Passos

Após a instalação bem-sucedida:

1. ✅ Configure automações (veja `examples/automations.yaml`)
2. ✅ Crie um dashboard (veja `examples/lovelace.yaml`)
3. ✅ Configure notificações
4. ✅ Adicione suas primeiras leituras

**Pronto! Você está monitorando seu consumo de água! 💧**
