{% if installed %}
## ✅ Instalado com Sucesso!

A integração **Water Consumption Monitor** está instalada. 

### 🚀 Próximos Passos:

1. Reinicie o Home Assistant
2. Vá em **Configurações** → **Dispositivos e Serviços**
3. Clique em **"+ Adicionar Integração"**
4. Procure por **"Water Consumption Monitor"**
5. Siga as instruções de configuração

### 📚 Documentação:

- [Guia de Instalação Completo](https://github.com/seu-usuario/water_consumption_monitor/blob/main/INSTALLATION.md)
- [README](https://github.com/seu-usuario/water_consumption_monitor/blob/main/README.md)
- [Exemplos de Uso](https://github.com/seu-usuario/water_consumption_monitor/tree/main/examples)

{% else %}

# 💧 Water Consumption Monitor

Monitor e projete o consumo de água residencial através da leitura de hidrômetros (padrão SABESP).

## ✨ Principais Recursos

- 📊 **Leitura Automática**: Integração com Google Sheets, Excel ou CSV
- 📈 **Projeções**: Calcule consumo futuro baseado no histórico
- 🔍 **Comparação**: Compare suas leituras com a concessionária
- ⚠️ **Alertas**: Receba notificações de consumo elevado
- 📱 **Automação**: Adicione leituras via serviços e automações

## 📋 Funcionalidades

### Sensores Disponíveis:
- Última leitura do hidrômetro
- Consumo médio diário
- Projeção mensal
- Projeção de 30 dias
- Comparação com concessionária

### Serviços:
- `add_reading`: Adicione novas leituras
- `force_update`: Force atualização dos dados

## 🎯 Perfeito Para:

- ✅ Monitorar consumo residencial
- ✅ Verificar contas da concessionária
- ✅ Detectar vazamentos
- ✅ Economizar água
- ✅ Controlar gastos

## 🚀 Instalação Rápida

1. Instale via HACS (você está aqui!)
2. Reinicie o Home Assistant
3. Adicione a integração
4. Configure sua fonte de dados
5. Pronto! Comece a monitorar

## 📊 Fonte de Dados

Suporta:
- **Google Sheets** (recomendado para sincronização online)
- **Excel** (.xlsx, .xls)
- **CSV** (arquivo local)

## 🇧🇷 Feito para o Brasil

Desenvolvido especificamente para o padrão brasileiro (SABESP e similares), com:
- Interface em português
- Suporte a hidrômetros crescentes
- Comparação com leituras de concessionárias

## 💡 Exemplo de Uso

```yaml
# Automação para alertas
automation:
  - alias: "Alerta Consumo Alto"
    trigger:
      platform: numeric_state
      entity_id: sensor.agua_consumo_medio_diario
      above: 1.5
    action:
      service: notify.mobile_app
      data:
        message: "Consumo de água elevado!"
```

## 📖 Documentação Completa

Após a instalação, consulte:
- [Guia de Instalação](https://github.com/seu-usuario/water_consumption_monitor/blob/main/INSTALLATION.md)
- [Exemplos de Automação](https://github.com/seu-usuario/water_consumption_monitor/blob/main/examples/automations.yaml)
- [Dashboard Lovelace](https://github.com/seu-usuario/water_consumption_monitor/blob/main/examples/lovelace.yaml)

---

**Versão:** 1.0.0  
**Compatibilidade:** Home Assistant 2023.1+  
**Licença:** MIT

{% endif %}
