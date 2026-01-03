# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [1.0.0] - 2024-01-02

### ✨ Adicionado

- Integração completa com Home Assistant via Config Flow
- Suporte a Google Sheets como fonte de dados
- Suporte a arquivos Excel (.xlsx, .xls) como fonte de dados
- Suporte a arquivos CSV como fonte de dados
- Sensor de última leitura do hidrômetro
- Sensor de consumo médio diário
- Sensor de projeção mensal de consumo
- Sensor de projeção de 30 dias com detalhes
- Sensor de comparação com leituras da concessionária
- Serviço `add_reading` para adicionar leituras via automação
- Serviço `force_update` para forçar atualização dos dados
- Cálculo automático de consumo diário entre leituras
- Detecção de divergências com leitura da concessionária
- Histórico de consumo nos últimos 10 registros
- Atualização automática a cada hora
- Suporte completo ao padrão SABESP (medidores crescentes)
- Documentação completa em português
- Exemplos de automações
- Exemplos de dashboard Lovelace
- Exemplo de configuração YAML
- Arquivo de exemplo de planilha
- Guia de instalação detalhado
- Tradução completa para português (pt-BR)

### 🐛 Correções

- N/A (primeira versão)

### 🔄 Alterações

- N/A (primeira versão)

### 🗑️ Removido

- N/A (primeira versão)

---

## [Não Lançado]

### 🚧 Em Desenvolvimento

- Suporte a Excel Online (Office 365)
- Gráficos nativos de consumo
- Exportação de relatórios
- Integração com sensores de vazão
- Previsão de custo com base em tarifas
- Alertas inteligentes de consumo anormal
- Comparação com períodos anteriores
- Suporte a múltiplos hidrômetros
- Dashboard customizado integrado

### 💡 Planejado

- API REST para consulta de dados
- Integração com Google Home / Alexa
- Notificações push personalizáveis
- Machine Learning para detecção de padrões
- Modo de férias / ausência
- Suporte a outros países além do Brasil
- Integração com outras concessionárias
- App mobile complementar

---

## Formato das Versões

### [X.Y.Z] - YYYY-MM-DD

Onde:
- **X** = Versão MAJOR (mudanças incompatíveis)
- **Y** = Versão MINOR (novas funcionalidades compatíveis)
- **Z** = Versão PATCH (correções de bugs)

### Tipos de Mudanças

- **✨ Adicionado**: Novas funcionalidades
- **🔄 Alterações**: Mudanças em funcionalidades existentes
- **🗑️ Removido**: Funcionalidades removidas
- **🐛 Correções**: Correções de bugs
- **🔒 Segurança**: Correções de vulnerabilidades
- **📝 Documentação**: Melhorias na documentação
- **⚡ Performance**: Melhorias de performance
- **🎨 Estilo**: Mudanças que não afetam funcionalidade

---

## Links de Comparação

- [1.0.0]: https://github.com/seu-usuario/water_consumption_monitor/releases/tag/v1.0.0
- [Não Lançado]: https://github.com/seu-usuario/water_consumption_monitor/compare/v1.0.0...HEAD
