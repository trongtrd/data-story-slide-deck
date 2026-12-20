<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="Slide de exemplo: gráfico de linhas compara a equipe das lojas com o plano, ao lado de um gráfico de barras por função" width="90%">
</p>

# Data Story Slide Deck

[English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | [한국어](./README.ko.md) | [Español](./README.es.md) | **Português** | [Tiếng Việt](./README.vi.md)

**De um relatório e seus dados a uma apresentação com história que você ainda pode editar.**

Sete skills para agentes de IA (Claude Code, Codex, Antigravity, ZCode) que seguem o método *storytelling with data* (SWD). O agente para quatro vezes para você aprovar o trabalho. O resultado é um arquivo do PowerPoint com **gráficos nativos, com dados editáveis**. Cada número dos gráficos é comparado com os seus arquivos.

Esta é uma versão resumida em português. A referência completa é a [versão em inglês](./README.md).

## Comece com uma única mensagem

Você não precisa de conhecimento técnico nem digitar comandos. Copie esta mensagem, preencha os colchetes e envie ao seu agente de IA:

```text
Instale as skills Data Story Slide Deck de https://github.com/trongtrd/data-story-slide-deck seguindo o README.
Depois use a skill deck-orchestrator para criar uma apresentação a partir do meu relatório [caminho do relatório] e das tabelas de resultados em [caminho da pasta].
O público é [quem]. O objetivo é [o que ele deve decidir ou entender].
Pergunte o que faltar e espere minha aprovação em cada etapa.
```

**Seu relatório já está finalizado?** Se as conclusões não podem mudar, acrescente esta linha:

```text
As conclusões do relatório são definitivas. Mantenha as conclusões e os números e pergunte antes de corrigir qualquer coisa.
```

### Do que você precisa

- Um agente de IA que consiga abrir arquivos e executar comandos no seu computador. Um site de chat sem acesso aos seus arquivos não basta.
- Seu relatório (Word, PDF ou texto) e as tabelas em que ele se baseia (CSV ou Excel). Os gráficos são criados a partir dessas tabelas.
- Python 3.10 ou mais recente. Se não estiver instalado, o agente avisará.

### O que acontece depois

1. O agente instala as skills e lê seus arquivos. Ele pode pedir sua permissão antes.
2. Ele faz algumas perguntas sobre o público e o objetivo, cada uma com uma resposta recomendada.
3. Ele para quatro vezes para mostrar o contexto, a história, os gráficos e os slides prontos. Responda “Aprovado” ou diga com suas palavras o que mudar.
4. Você recebe um arquivo do PowerPoint, `output/presentation.pptx`. Clique em qualquer gráfico para editar os dados.

## Qual skill usar em cada situação

**Em dúvida? Use `deck-orchestrator`.** Ela verifica em que ponto a apresentação está e chama as outras skills na ordem. Indique outra skill só quando quiser voltar a uma etapa. Cada etapa exige que as anteriores estejam aprovadas.

| Skill | Função | Quando usar | Mensagem de exemplo |
|---|---|---|---|
| `deck-orchestrator` | Conduz todo o processo | Você começa uma apresentação ou retoma uma inacabada | Use deck-orchestrator para continuar a apresentação em [pasta] e me diga em que etapa estamos. |
| `deck-context-griller` | Etapa 1: público, objetivo e mensagem principal | O público, o objetivo ou a mensagem principal mudou | Use deck-context-griller. Agora o público é o conselho de administração; atualize o contexto. |
| `deck-storyline-builder` | Etapa 2: ordem e títulos dos slides | A história, a ordem ou os títulos precisam melhorar | Use deck-storyline-builder. Coloque a conclusão no início e reduza para 8 slides. |
| `deck-visual-planner` | Etapa 3: o gráfico de cada slide | Um gráfico está difícil de ler ou não combina com a mensagem | Use deck-visual-planner. O slide 4 está difícil de entender; mostre outras opções de gráfico. |
| `deck-builder` | Cria o arquivo do PowerPoint | Você aprovou os gráficos ou um slide precisa de correção | Use deck-builder. Aprovei o plano de gráficos; crie o arquivo do PowerPoint. |
| `deck-reviewer` | Etapa 4: confere os slides com seus dados | Você vai apresentar ou enviar o material | Use deck-reviewer. Revise a apresentação e liste as perguntas que o público pode fazer. |
| `deck-finisher` | Ajusta apenas o layout | O conteúdo está bom, mas o layout não, antes da sua aprovação final | Use deck-finisher. Melhore as quebras de linha e a altura dos gráficos sem mudar palavras nem números. |

## Instale você mesmo

É preciso ter Python 3.10 ou mais recente. PowerPoint ou LibreOffice é opcional e serve para gerar imagens de revisão.

| Agente | Instalação |
|---|---|
| **Claude Code** | `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace` e depois `claude plugin install data-story-slide-deck@data-story-slide-deck` |
| **Codex** | `codex plugin marketplace add trongtrd/data-story-slide-deck` e depois `codex plugin add data-story-slide-deck@data-story-slide-deck` |
| **Antigravity** | Clone o repositório e execute `python 40_plugin/install.py` |
| **ZCode** | Clone o repositório e execute `python 40_plugin/install.py --target zcode` |

Depois envie a mensagem acima sem a primeira frase.

## Idioma dos slides

As regras de títulos e tipografia existem apenas para inglês e vietnamita. Você pode pedir slides em português, mas não há verificações específicas e isso ainda não foi testado. Confira você mesmo os títulos, as quebras de linha e as fontes.

A galeria, a avaliação, as perguntas frequentes e a lista do que foi ou não testado estão na [versão em inglês](./README.md).

## Licença

O código usa Apache-2.0 e o conteúdo, CC BY 4.0. O projeto se baseia no método de **storytelling with data**, mas não é afiliado à organização nem endossado por ela. Detalhes em [`NOTICE`](./NOTICE).
