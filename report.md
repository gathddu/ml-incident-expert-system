# Sistema Especialista para Diagnóstico e Priorização de Incidentes em Sistemas de Machine Learning em Produção

## Introdução
Os sistemas especialistas representam uma das abordagens clássicas da Inteligência Artificial simbólica. Diferentemente de técnicas estatísticas ou baseadas em aprendizado de máquina, sistemas especialistas procuram reproduzir o raciocínio de um especialista humano por meio da representação explícita de conhecimento e de regras lógicas de inferência.

Foi desenvolvido um sistema especialista em Python voltado para um domínio moderno e tecnicamente relevante: o diagnóstico e a priorização de incidentes em sistemas de machine learning em produção. A escolha foi motivada pelo fato de que aplicações de ML em ambiente real frequentemente apresentam falhas complexas, causadas por fatores como drift de dados, degradação de infraestrutura, problemas em pipelines, mudanças recentes de deploy e falhas em serviços dependentes. A experiêNcia humana costuma ser traduzida em heurísticas e regras de decisão. Portanto, trata-se de um cenário ideal para a aplicação de sistemas especialistas.

O sistema desenvolvido recebe como entrada um conjunto de evidências observadas no ambiente de produção e determina hipóteses diagnósticas, severidade do incidente, prioridade de atuação e ações recomendadas. Além disso, o sistema apresenta explicações para suas conclusões, reforçando uma característica importante dos sistemas especialistas: a interpretabilidade.

## Abordagem

Em sistemas de ML em produção, um incidente raramente possui uma causa única e óbvia. Por exemplo, uma queda de acurácia pode decorrer de drift nos dados, de falha em features, de mudança recente de deploy ou de degradação de algum serviço dependente. Da mesma forma, alta latência pode decorrer de saturação computacional, gargalo de API externa ou de uma combinação de fatores.

Um operador experiente costuma analisar essas evidências e pensar em hipóteses prováveis, classificando a criticidade e sugerindo medidas. O objetivo do sistema desenvolvido é automatizar esse raciocínio baseado em conhecimento especializado.

## Objetivo


## Modelagem do Conhecimento
A modelagem do conhecimento foi feta com base em sinais típicos de monitoramente de sistemas de ML em produção. Os fatos incluem:

- Queda de acurácia;
- Aumento de latência;
- Presença de drift;
- Erro elevado nos dados de entrada;
- Falha em feature store;
- Mudança recente de deploy;
- Saturação de memória;
- Indisponibilidade de API externa
- Desbalanceamento novo entre classes;
- Aumento no volume do tráfego;
- Taxa elevada de timeout.

## Arquitetura 

### Classe Fact
Representa um fato individual, composto por nome e valor.

### Classe Rule
Representa uma regra da base de conhecimento. Cada regra possui:

- Nome;
- Descrição;
- Condição de ativação;
- Diagnóstico associado;
- Severidade;
- Prioridade;
- Ação recomendada;
- Confiança.

### Classe InferenceResult
Armazena o resultado gerado por uma regra ativada, incluindo a justificativa.

### Classe ExpertSystem
É o núcleo do projeto. Armazena regras, recebe fatos, executa a inferêNcia, ordena hipóteses e gera a explicação final.

### Interface em linha de comando
Permite executar testes diretamente no terminal, informando valores de entrada para o caso analisado.

## Estratégia de Inferência
O motor de inferêNcia utiliza encadeamento direto, isto é, parte dos fatos fornecidos e verifica quais regras podem ser disparadas. Cada regra ativada gera uma hipótese com determinada confiança

