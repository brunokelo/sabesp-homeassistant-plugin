# 🚀 Início Rápido - Water Consumption Monitor

Comece a monitorar seu consumo de água em 5 minutos!

---

## 📋 Pré-requisitos Mínimos

- ✅ Home Assistant funcionando
- ✅ Arquivo Excel/CSV com suas leituras OU Google Sheets
- ✅ 5 minutos de tempo

---

## ⚡ Instalação Express

### 1️⃣ Instalar (escolha um método)

**Método A - HACS:**
```
HACS → Integrações → ⋮ → Repositórios Personalizados
→ Cole: https://github.com/seu-usuario/water_consumption_monitor
→ Download → Reiniciar
```

**Método B - Manual:**
```bash
cd /config/custom_components
git clone https://github.com/seu-usuario/water_consumption_monitor.git
# Reiniciar Home Assistant
```

### 2️⃣ Preparar Planilha (2 minutos)

Crie uma planilha com estas colunas:

| data_leitura | leitura | data_leitura_concessionaria | proxima_leitura_concessionaria |
|--------------|---------|----------------------------|--------------------------------|
| 2024-01-01   | 1234.5  | 2024-01-01                 | 2024-02-01                    |
| 2024-01-15   | 1250.8  |                            |                                |

- **data_leitura**: Quando você leu (obrigatório)
- **leitura**: Valor do hidrômetro em m³ (obrigatório)
- **data_leitura_concessionaria**: Data da conta (opcional)
- **proxima_leitura_concessionaria**: Próxima conta prevista (opcional)

**Onde salvar:**
- Google Sheets: Online (compartilhe com API)
- Arquivo local: `/config/water_readings.xlsx` ou `.csv`

### 3️⃣ Configurar (2 minutos)

```
Configurações → Dispositivos e Serviços 
→ + Adicionar Integração 
→ "Water Consumption Monitor"
```

**Opção A - Google Sheets:**
- ID da Planilha: `1BxiMVs0XRA5...` (da URL)
- Nome da Aba: `Leituras`
- Credenciais: Cole o JSON completo

**Opção B - Arquivo Local:**
- Caminho: `/config/water_readings.xlsx`

**Pronto!** ✅

---

## 🎯 Usar Imediatamente

### Ver Dados

Os sensores já estão funcionando:
```
sensor.agua_ultima_leitura
sensor.agua_consumo_medio_diario
sensor.agua_projecao_mensal
```

### Adicionar Leitura Manual

**Via Interface:**
```yaml
# No configuration.yaml:
input_number:
  leitura_agua:
    name: Leitura
    min: 0
    max: 999999
    step: 0.1

input_button:
  registrar_leitura:
    name: Registrar

# Automação:
automation:
  - alias: "Registrar"
    trigger:
      platform: state
      entity_id: input_button.registrar_leitura
    action:
      service: water_consumption_monitor.add_reading
      data:
        date: "{{ now().strftime('%Y-%m-%d') }}"
        reading: "{{ states('input_number.leitura_agua') }}"
```

**Via Serviço Direto:**
```yaml
service: water_consumption_monitor.add_reading
data:
  date: "2024-01-15"
  reading: 1250.8
```

---

## 📊 Dashboard Rápido

Cole no Lovelace (modo YAML):

```yaml
type: entities
title: 💧 Água
entities:
  - sensor.agua_ultima_leitura
  - sensor.agua_consumo_medio_diario
  - sensor.agua_projecao_mensal
  - sensor.agua_comparacao_concessionaria
```

---

## ⚠️ Alertas Básicos

```yaml
automation:
  # Consumo alto
  - alias: "Alerta Água"
    trigger:
      platform: numeric_state
      entity_id: sensor.agua_consumo_medio_diario
      above: 1.5
    action:
      service: notify.mobile_app
      data:
        message: "Consumo alto: {{ states('sensor.agua_consumo_medio_diario') }} m³/dia"
  
  # Divergência concessionária
  - alias: "Alerta Conta"
    trigger:
      platform: state
      entity_id: sensor.agua_comparacao_concessionaria
      to: "divergente"
    action:
      service: notify.mobile_app
      data:
        message: "Sua conta pode estar errada!"
```

---

## 🆘 Problemas Comuns

### "Integração não encontrada"
→ Reinicie o Home Assistant

### "Cannot connect"
→ Verifique o caminho do arquivo / credenciais Google

### "No data"
→ Verifique o formato da planilha (colunas corretas)

### Sensores não atualizam
→ Execute: `water_consumption_monitor.force_update`

---

## 📖 Mais Informações

- 📘 [Guia Completo](INSTALLATION.md)
- 🤖 [Automações Prontas](examples/automations.yaml)
- 📊 [Dashboard Completo](examples/lovelace.yaml)
- ❓ [README](README.md)

---

## ✅ Checklist de Sucesso

- [ ] Integração instalada
- [ ] Planilha criada com dados
- [ ] Integração configurada
- [ ] Sensores aparecendo
- [ ] Primeira leitura adicionada
- [ ] Dashboard criado
- [ ] Automação de alerta configurada

**Parabéns! Você está monitorando sua água! 💧🎉**

---

## 💡 Próximas Ideias

1. Configure lembrete semanal de leitura
2. Crie gráfico de histórico
3. Compare com meses anteriores
4. Configure meta de economia
5. Integre com Google Home / Alexa

**Divirta-se monitorando! 🚀**
