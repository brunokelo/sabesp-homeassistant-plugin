# 📊 Guia: Dois Tipos de Leitura

O plugin suporta **dois tipos independentes** de leitura de água, permitindo comparação e análise separada.

---

## 🔍 Os Dois Tipos

### 1️⃣ Leitura MANUAL
**O que é:** Leituras feitas por você no seu hidrômetro

**Quando usar:**
- Quando você quer fazer o acompanhamento esporádico
- Para ter controle independente do consumo
- Para detectar vazamentos entre contas oficiais
- Para comparar com a conta da concessionária

**Frequência:** Pode ser feita sempre que quiser (diária, semanal, etc)

**Exemplo:**
```yaml
service: water_consumption_monitor.add_manual_reading
data:
  date: "2024-01-15"
  reading: 1250.8
```

---

### 2️⃣ Leitura da CONCESSIONÁRIA
**O que é:** Leituras oficiais que vêm na sua conta de água (SABESP, etc)

**Quando usar:**
- Quando recebe a conta de água
- Para registro oficial mensal
- Para comparar com suas leituras manuais

**Frequência:** Geralmente mensal (quando chega a conta)

**Exemplo:**
```yaml
service: water_consumption_monitor.add_utility_reading
data:
  date: "2024-01-01"
  reading: 1234.5
  next_reading_date: "2024-02-01"  # Opcional: próxima leitura prevista
```

---

## 📝 Estrutura da Planilha

Sua planilha deve ter estas colunas:

| data_leitura | leitura | tipo            | proxima_leitura_concessionaria |
|--------------|---------|-----------------|--------------------------------|
| 2024-01-01   | 1234.5  | concessionaria  | 2024-02-01                    |
| 2024-01-05   | 1238.2  | manual          |                                |
| 2024-01-10   | 1242.8  | manual          |                                |
| 2024-02-01   | 1262.3  | concessionaria  | 2024-03-01                    |

### Colunas:

1. **data_leitura** (obrigatório)
   - Data da leitura em formato YYYY-MM-DD ou DD/MM/YYYY

2. **leitura** (obrigatório)
   - Valor do hidrômetro em m³

3. **tipo** (obrigatório)
   - `manual` = leitura feita por você
   - `concessionaria` = leitura oficial da conta

4. **proxima_leitura_concessionaria** (opcional)
   - Só para tipo "concessionaria"
   - Data prevista da próxima leitura oficial

---

## 📊 Sensores Gerados

O plugin cria sensores **separados** para cada tipo:

### Sensores Manuais:
- `sensor.agua_ultima_leitura_manual`
- `sensor.agua_consumo_diario_manual`
- `sensor.agua_projecao_mensal_manual`
- `sensor.agua_projecao_30_dias_manual`

### Sensores da Concessionária:
- `sensor.agua_ultima_leitura_concessionaria`
- `sensor.agua_consumo_diario_concessionaria`
- `sensor.agua_projecao_mensal_concessionaria`
- `sensor.agua_projecao_30_dias_concessionaria`

### Sensor de Comparação:
- `sensor.agua_comparacao_manual_vs_concessionaria`
  - Compara as duas fontes automaticamente
  - Indica se há divergência
  - Mostra diferença percentual

---

## 🎯 Casos de Uso

### Caso 1: Só Contas da Concessionária
**Uso:** Acompanhamento mês a mês baseado apenas nas contas oficiais

```yaml
# Quando chegar a conta, adicione:
service: water_consumption_monitor.add_utility_reading
data:
  date: "2024-01-01"
  reading: 1234.5
  next_reading_date: "2024-02-01"
```

**Vantagem:** Simples, só precisa adicionar 1x por mês

---

### Caso 2: Só Leituras Manuais
**Uso:** Você quer controle total fazendo suas próprias leituras

```yaml
# Toda semana ou quando quiser:
service: water_consumption_monitor.add_manual_reading
data:
  date: "{{ now().strftime('%Y-%m-%d') }}"
  reading: 1250.8
```

**Vantagem:** Detecção rápida de vazamentos e anomalias

---

### Caso 3: AMBOS (Recomendado!)
**Uso:** Leituras manuais frequentes + contas da concessionária

```yaml
# Leitura manual semanal:
service: water_consumption_monitor.add_manual_reading
data:
  date: "2024-01-15"
  reading: 1250.8

# Leitura da conta mensal:
service: water_consumption_monitor.add_utility_reading
data:
  date: "2024-01-01"
  reading: 1234.5
  next_reading_date: "2024-02-01"
```

**Vantagens:**
- ✅ Acompanhamento detalhado contínuo (manual)
- ✅ Validação com dados oficiais (concessionária)
- ✅ Detecção automática de divergências
- ✅ Comparação de consumo mensal

---

## 🔍 Comparação Automática

Quando você tem AMBOS os tipos, o sensor de comparação analisa:

1. **Busca leituras próximas** (até 7 dias de diferença)
2. **Calcula a diferença**
3. **Determina o status:**
   - `OK`: Diferença < 2%
   - `Atenção`: Diferença entre 2-5%
   - `Divergente`: Diferença > 5%

**Exemplo de atributos:**
```yaml
status: "ok"
utility_date: "2024-01-01"
utility_reading: 1234.5
manual_date: "2024-01-02"
manual_reading: 1235.1
difference: 0.6
percentage_difference: 0.05
message: "Leituras conferem! Diferença dentro do esperado."
```

---

## 💡 Dicas Práticas

### ✅ DO:
- Adicione leituras da concessionária sempre que receber a conta
- Faça leituras manuais com frequência regular (semanal é ideal)
- Use a comparação para validar suas contas
- Mantenha um histórico consistente

### ❌ NÃO:
- Não misture os tipos (não registre conta como manual)
- Não delete leituras antigas da planilha
- Não deixe de preencher a coluna "tipo"

---

## 📱 Automações Sugeridas

### Alerta de Divergência
```yaml
automation:
  - alias: "Alerta Conta Diferente"
    trigger:
      platform: state
      entity_id: sensor.agua_comparacao_manual_vs_concessionaria
      to: "Divergente"
    action:
      service: notify.mobile_app
      data:
        title: "⚠️ Sua conta pode estar errada!"
        message: >
          Diferença de {{ state_attr('sensor.agua_comparacao_manual_vs_concessionaria', 'percentage_difference') }}%
          entre sua leitura e a da concessionária.
```

### Lembrete Leitura Manual Semanal
```yaml
automation:
  - alias: "Lembrete Leitura Água"
    trigger:
      platform: time
      at: "20:00:00"
    condition:
      condition: template
      value_template: "{{ now().weekday() == 6 }}"  # Domingo
    action:
      service: notify.mobile_app
      data:
        message: "🚰 Hora de fazer a leitura semanal da água!"
```

---

## 🎯 Resumo

| Aspecto | Manual | Concessionária |
|---------|--------|----------------|
| **Origem** | Você lê o hidrômetro | Conta oficial |
| **Frequência** | Livre (diária, semanal) | Mensal |
| **Uso** | Controle detalhado | Validação oficial |
| **Serviço** | `add_manual_reading` | `add_utility_reading` |
| **Tipo** | `manual` | `concessionaria` |

**Conclusão:** Use AMBOS para ter o melhor controle! 🚀
