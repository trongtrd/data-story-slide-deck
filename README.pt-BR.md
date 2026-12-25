<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="Slide de exemplo: um gráfico de linhas compara a equipe das lojas com o planejado, ao lado de um gráfico de barras por função" width="90%">
</p>

# Data Story Slide Deck

[English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | [한국어](./README.ko.md) | [Español](./README.es.md) | **Português** | [Tiếng Việt](./README.vi.md)

**Transforme seu relatório e seus dados em uma apresentação com começo, meio e fim, que você pode editar no PowerPoint.**

[![CI](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml/badge.svg)](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/trongtrd/data-story-slide-deck?label=release)](https://github.com/trongtrd/data-story-slide-deck/releases) [![License](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)](#licença-e-créditos)

O Data Story Slide Deck é um conjunto de sete skills para agentes de IA (Claude Code, Codex, Antigravity e ZCode), baseado no método *storytelling with data* (SWD). O agente monta a apresentação e você aprova o trabalho em quatro momentos. No final, você recebe um arquivo do PowerPoint com **gráficos de verdade, e não imagens: você pode mudar os dados quando quiser**, além de uma versão em HTML para ver no navegador. Todos os números dos gráficos são comparados com os seus arquivos.

> [!NOTE]
> **A versão `v0.2.1`** corrige quatro falhas encontradas ao montar slides a partir de um relatório real: na apresentação em HTML, as barras não cobrem mais os rótulos de valores; os gráficos mantêm o tamanho de um clique para o outro; as cores e os negritos são verificados antes de você aprovar cada gráfico, e não depois; e o agente informa quantas afirmações do relatório ficaram de fora porque seções inteiras foram descartadas. Novidades da `v0.2.0`: agora dá para transformar um relatório já fechado em slides sem mudar as conclusões e ver cada gráfico proposto já desenhado antes de aprovar. A verificação dos títulos, do texto e da forma de tratar a incerteza também ficou mais rigorosa. O que já foi testado está em [Status and limitations](./40_plugin/README.md#status-and-limitations) (em inglês).

[Começar](#comece-com-uma-única-mensagem) · [Qual skill usar](#qual-skill-usar-em-cada-situação) · [Instalação](#instalação-manual) · [Por que existe](#por-que-este-projeto-existe) · [Exemplos](#exemplos-de-slides) · [Como funciona](#como-funciona) · [É para você?](#é-para-você) · [Perguntas frequentes](#perguntas-frequentes)

---

## Comece com uma única mensagem

Você não precisa entender de tecnologia nem digitar comandos. Copie a mensagem abaixo, preencha o que está entre colchetes e envie para o seu agente de IA:

```text
Instale as skills Data Story Slide Deck de https://github.com/trongtrd/data-story-slide-deck seguindo o README.
Depois use a skill deck-orchestrator para criar uma apresentação a partir do meu relatório [caminho do relatório] e das tabelas de resultados que estão em [caminho da pasta].
O público é [quem]. O objetivo é [o que ele deve decidir ou entender].
Pergunte o que faltar e espere minha aprovação em cada etapa.
```

**O relatório já está fechado e as conclusões não podem mudar?** Acrescente esta linha:

```text
As conclusões do relatório são definitivas. Mantenha as conclusões e os números e pergunte antes de corrigir qualquer coisa.
```

### Do que você precisa

- Um agente de IA que consiga abrir arquivos e executar comandos no seu computador. Chats na web que não conseguem ler seus arquivos não servem.
- O relatório (Word, PDF ou texto) e as tabelas de dados usadas nele (CSV ou Excel), porque é delas que saem os gráficos: a apresentação só pode mostrar números que estejam nos seus arquivos.
- Python 3.10 ou mais recente. Se não estiver instalado, o agente avisa.

### O que acontece depois do envio

1. O agente instala as skills e lê seus arquivos. Talvez ele peça sua permissão antes.
2. Em seguida, faz algumas perguntas sobre o público e o objetivo, sempre com uma sugestão de resposta.
3. Ele para quatro vezes para mostrar o trabalho: o contexto, a história, os gráficos e, por fim, os slides prontos. Se estiver tudo certo, responda “Aprovado”; se não, diga o que quer mudar.
4. Você recebe o arquivo do PowerPoint `output/presentation.pptx`. Para mudar os dados de um gráfico, clique nele com o botão direito e escolha “Editar Dados”.

As instruções detalhadas para o agente de IA estão no [README em inglês](./README.md#start-with-one-message), na parte “For AI agents”.

---

## Qual skill usar em cada situação

**Na dúvida, use a `deck-orchestrator`.** Ela vê em que ponto a apresentação está e chama as outras skills na ordem certa. Você só precisa indicar outra skill quando quiser voltar a uma etapa específica. Cada etapa só começa depois que as anteriores forem aprovadas.

| Skill | O que faz | Quando usar | Exemplo de mensagem |
|---|---|---|---|
| `deck-orchestrator` | Conduz o processo inteiro | Você vai começar uma apresentação ou continuar uma que ficou pela metade | Use a deck-orchestrator para continuar a apresentação em [pasta] e me diga em que etapa estamos. |
| `deck-context-griller` | Etapa 1: define o público, o objetivo e a mensagem principal | Uma dessas três coisas mudou | Use a deck-context-griller. Agora o público é o conselho de administração; atualize o contexto. |
| `deck-storyline-builder` | Etapa 2: define a ordem e os títulos dos slides | A história, a ordem ou os títulos ainda não estão bons | Use a deck-storyline-builder. Coloque a conclusão no início e reduza para 8 slides. |
| `deck-visual-planner` | Etapa 3: escolhe o gráfico de cada slide | Um gráfico está difícil de ler ou não passa a mensagem | Use a deck-visual-planner. O slide 4 está difícil de entender; mostre outras opções de gráfico. |
| `deck-builder` | Cria o arquivo do PowerPoint | Você já aprovou os gráficos ou precisa corrigir um slide | Use a deck-builder. Aprovei a proposta de gráficos; crie o arquivo do PowerPoint. |
| `deck-reviewer` | Etapa 4: compara os slides com os seus dados | Você está prestes a apresentar ou enviar o material | Use a deck-reviewer. Revise a apresentação e liste as perguntas que o público pode fazer. |
| `deck-finisher` | Ajusta só o layout | O conteúdo está bom, mas o layout pode melhorar, e você ainda não deu a aprovação final | Use a deck-finisher. Melhore as quebras de linha e a altura dos gráficos sem mexer nos textos nem nos números. |

---

## Instalação manual

Você precisa do Python 3.10 ou mais recente. O Microsoft PowerPoint e o LibreOffice são opcionais: qualquer um dos dois serve para exportar os slides como imagens para revisão. Todos os detalhes e opções estão em [`40_plugin/README.md`](./40_plugin/README.md) (em inglês).

### Teste sem um agente (leva cerca de um minuto)

```bash
git clone https://github.com/trongtrd/data-story-slide-deck.git
cd data-story-slide-deck
python 40_plugin/install.py --deps-only                  # cria um ambiente Python próprio em ~/.data-story-slide-deck
python 40_plugin/scripts/deckctl.py smoke --keep ./demo  # gera o exemplo incluído, com dois slides
```

O resultado é o arquivo `demo/output/presentation.pptx` e uma versão em HTML. Abra o arquivo no PowerPoint, clique em um gráfico com o botão direito e escolha “Editar Dados”: os números estão lá, e você pode alterá-los. Se você tiver o PowerPoint ou o LibreOffice, a pasta `demo/renders/` também terá imagens geradas a partir desse mesmo `.pptx`. O exemplo usa dados fictícios e pula as aprovações; as suas apresentações passam por todas elas.

### Instale no seu agente

| Agente | Instalação |
|---|---|
| **Claude Code** | Execute `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace` e depois `claude plugin install data-story-slide-deck@data-story-slide-deck`. Não tire o `#marketplace` do fim do endereço: sem ele, o Claude Code tenta baixar o repositório inteiro e, no Windows, falha com o erro `EPERM`. |
| **Codex** | Execute `codex plugin marketplace add trongtrd/data-story-slide-deck` e depois `codex plugin add data-story-slide-deck@data-story-slide-deck`. Se preferir, clone o repositório e execute `python 40_plugin/install.py`. |
| **Antigravity** | Clone o repositório e execute `python 40_plugin/install.py`. |
| **ZCode** | Clone o repositório e execute `python 40_plugin/install.py --target zcode`. |

O instalador cria um ambiente Python próprio em `~/.data-story-slide-deck`, copia as skills para a pasta em que cada agente as procura e gera um exemplo para conferir se está tudo funcionando. O `--uninstall` remove apenas o que o instalador criou. Se você instalar as skills como plugin e faltar o ambiente Python, elas avisam no primeiro uso e explicam como criá-lo.

Com tudo instalado, envie a [mensagem do início](#comece-com-uma-única-mensagem) sem a primeira frase.

---

## Por que este projeto existe

Quem pede uma apresentação para uma IA costuma receber listas de tópicos em cima de um modelo pronto, gráficos em forma de imagem, que não dá para editar, ou números que já não batem com o relatório. Estas skills trabalham de outro jeito.

| | |
|---|---|
| **Gráficos que você ainda pode editar** | São gráficos do PowerPoint com os dados dentro: mude um valor e a barra acompanha; o estilo também pode ser alterado. No PowerPoint 16 para Windows, os 37 gráficos testados continuaram intactos depois de abrir, editar, salvar e abrir de novo. |
| **Números com origem conhecida** | Cada valor de um gráfico aponta para uma célula ou uma linha dos seus arquivos, e um programa compara os dois antes de criar os slides. |
| **Primeiro você aprova, depois os slides são criados** | São quatro aprovações: o contexto, a história, a proposta de gráficos e, por fim, a apresentação pronta e revisada. Se uma etapa não foi aprovada, ou mudou depois da aprovação, a seguinte não começa. |
| **Uma história, não um amontoado de dados** | Seguindo o método *storytelling with data*, cada slide tem um título que já diz a conclusão, e basta ler os títulos para acompanhar a história. Os dados secundários ficam em cinza, e a cor de destaque vai só para o que importa. |
| **Verificação feita por programa, não a olho** | Os comandos `validate` e `qa` mostram se a apresentação passou na verificação. No Windows com PowerPoint, cada caixa de texto também é medida para encontrar textos cortados ou sobrepostos. |
| **O que o programa não percebe** | O programa não consegue julgar se a história é a certa para o seu público. Também não verifica os rótulos dentro dos gráficos, as imagens nem a aparência no PowerPoint para Mac. Isso você confere na última aprovação (G4). |

Além de `output/presentation.pptx` e da versão em HTML, você fica com os documentos de cada aprovação (`context_brief.md`, `storyline.md`, `slide_spec.yaml` e `review_report_g4.md`) e com as imagens de revisão geradas a partir do próprio `.pptx`.

---

## Exemplos de slides

Estes slides vêm das apresentações de teste que estão em [`50_evals/runs/`](./50_evals/runs/). As situações, as empresas e os números são inventados. As imagens da apresentação Editorial foram exportadas pelo PowerPoint; as demais, pelo LibreOffice, para que os testes automáticos possam ser comparados em qualquer sistema operacional.

<table>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_04.png" alt="Dois gráficos de barras comparando retorno e esforço, com uma frase de recomendação"><br><b>Retorno e esforço lado a lado</b>, com a decisão</td>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_05.png" alt="Mapa de calor com a avaliação das lojas"><br><b>Tabela com mapa de calor</b></td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_14.png" alt="Gráfico de pontos com os tempos de espera por período do dia"><br><b>Gráfico de pontos</b>: cada ponto é uma loja</td>
    <td width="50%"><img src="50_evals/runs/bench_en_nurse_staffing/renders/slide_03.png" alt="Série de gráficos pequenos com a pontuação de competências por unidade"><br><b>Série de gráficos pequenos</b>, na mesma escala</td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/bench_en_software_1plus4/renders/slide_01.png" alt="Barras empilhadas com a receita por produto, na paleta azul"><br><b>Barras empilhadas</b> na paleta azul</td>
    <td width="50%"><img src="50_evals/runs/bench_vi_briefing_no_ask/renders/slide_06.png" alt="Slide em vietnamita: barras empilhadas divergentes por tamanho de cooperativa"><br><b>Apresentação em vietnamita</b>: barras empilhadas divergentes, com o total de cada lado</td>
  </tr>
</table>

---

## Como funciona

```mermaid
flowchart LR
    IN["Seu relatório<br/>e seus dados"] --> G1["G1<br/>Contexto"]
    G1 --> G2["G2<br/>História"]
    G2 --> G3["G3<br/>Proposta de gráficos"]
    G3 --> G4["G4<br/>Criação e revisão"]
    G4 --> OUT["Apresentação<br/>.pptx + .html"]
```

| Aprovação | O que você aprova | Arquivo |
|---|---|---|
| **G1 Contexto** | Quem decide, o que essa pessoa precisa fazer e a mensagem principal resumida em uma frase (a Big Idea) | `context_brief.md` |
| **G2 História** | O desenrolar da história e o título de cada slide, que já traz a conclusão | `storyline.md` |
| **G3 Proposta de gráficos** | Duas ou três opções por slide, com o que cada uma mostra e o que esconde | a proposta de gráficos dentro de `storyline.md` e um rascunho de `slide_spec.yaml` |
| **G4 Criação e revisão** | A apresentação criada a partir de `slide_spec.yaml`, já exportada em imagens, revisada e com o layout ajustado. A decisão final é sua | `output/`, `renders/` e `review_report_g4.md` |

Quatro princípios valem para o processo inteiro:

1. **O agente propõe, você decide.** Ele nunca inventa quem é o seu público: pergunta. São no máximo quatro perguntas por rodada, sempre com uma sugestão de resposta.
2. **Primeiro o conteúdo, depois a forma.** Se uma etapa não foi aprovada, ou mudou depois da aprovação, a seguinte não começa.
3. **O resultado pode ser editado.** Os gráficos são do PowerPoint, não imagens coladas.
4. **Funciona em qualquer computador.** Usa fontes do sistema (Aptos ou, na falta dela, Arial) e cinco paletas testadas para daltonismo, impressão em preto e branco e projetor. O tema da marca e as fontes próprias ficam por sua conta.

O papel de cada uma das sete skills está em [Qual skill usar em cada situação](#qual-skill-usar-em-cada-situação).

---

## É para você?

| Sua situação | Serve para você? | Por quê |
|---|---|---|
| Você tem um relatório com os dados e precisa de uma apresentação para uma decisão ou para enviar antes de uma reunião | Sim | É para isso que o projeto existe. |
| Você quer gráficos que possam ser editados no PowerPoint | Sim | São gráficos do PowerPoint, com os dados dentro. |
| Você quer que uma pessoa aprove o contexto, a história e os gráficos antes de os slides serem criados | Sim | São quatro aprovações, e não dá para pular nenhuma. |
| Sua apresentação é em inglês ou vietnamita | Sim | Há regras de títulos e tipografia para esses dois idiomas. |
| Sua apresentação é em português, espanhol, chinês, japonês ou coreano | Com ressalvas | Você pode pedir, mas as regras de idioma e a verificação de títulos não cobrem esses idiomas, e ainda não testamos. Confira você mesmo os títulos, as quebras de linha e as fontes. |
| Você quer o tema da sua marca, fontes próprias ou cores decorativas | Não incluído | Há um único design, discreto, e cinco paletas. O estilo da marca você aplica depois de receber o arquivo. |
| Você tem números, mas não os arquivos de onde eles vieram | Não | Cada valor de um gráfico precisa apontar para uma célula ou uma linha dos seus arquivos. |
| Você quer uma apresentação pronta, sem precisar revisar | Não | O agente faz o rascunho e você revisa na última aprovação (G4). |
| Você precisa do HTML como resultado principal | Ainda não | O HTML é um complemento, e a tipografia dele é verificada com menos rigor. |

---

## Avaliação

Sete apresentações de teste, em inglês e vietnamita, recebem uma nota de 0 a 100. Só conta o que um programa consegue verificar, então a nota máxima quer dizer que a apresentação está tecnicamente correta; se ela conta a história certa, quem decide é você. As apresentações, os critérios, os resultados dos testes feitos com agentes até agora e os comandos para repetir as verificações estão em [`50_evals/README.md`](./50_evals/README.md) (em inglês).

---

## Perguntas frequentes

<details>
<summary><b>Posso fazer os slides em português?</b></summary>

Você pode pedir, mas por enquanto só existem regras de títulos e tipografia para inglês e vietnamita. Não há verificações específicas para o português, e ainda não testamos. Confira você mesmo os títulos, as quebras de linha e as fontes.
</details>

<details>
<summary><b>A apresentação abre no Keynote ou no Google Slides?</b></summary>

Os gráficos são gráficos padrão do PowerPoint, mas até agora só testamos no PowerPoint 16 para Windows e no LibreOffice. Ainda não testamos no Keynote nem no Google Slides.
</details>

<details>
<summary><b>Preciso de uma chave de API ou de conexão com a internet?</b></summary>

Você não precisa de nenhuma chave de API adicional: as skills rodam dentro do agente que você já usa, e os scripts em Python rodam no seu computador. A internet só é necessária na instalação e, se o seu agente funcionar on-line, para o próprio agente.
</details>

<details>
<summary><b>Posso usar as cores e as fontes da minha empresa?</b></summary>

As cores, sim: avise na primeira aprovação (G1), e o agente usa uma delas como cor de destaque e verifica o contraste. Uma fonte da marca funciona se estiver instalada em todos os computadores que abrirem a apresentação. Modelos `.potx` da marca não são aceitos.
</details>

<details>
<summary><b>Por que o agente faz tantas perguntas?</b></summary>

Porque ele não inventa quem é o público nem o que esse público precisa decidir. São no máximo quatro perguntas por rodada, todas com uma sugestão de resposta: se você concordar, é só aceitar e seguir em frente.
</details>

<details>
<summary><b>Posso pular uma aprovação?</b></summary>

Não. Nenhuma etapa começa antes de a anterior ser aprovada, e a apresentação só está concluída quando você a aceita na última aprovação (G4).
</details>

---

## Estrutura do repositório

```text
data-story-slide-deck/
├── README.md, AGENTS.md    # para pessoas / para agentes de IA
├── 00_admin/               # andamento, roadmap, pendências, decisões, convenções
├── 10_sources/SOURCES.md   # fontes estudadas (as anotações não são públicas)
├── 20_knowledge/           # 93 fichas de conhecimento que as skills aplicam
├── 30_design/              # fluxo de trabalho e formato dos arquivos
├── 40_plugin/              # o produto: skills, scripts, instalador
└── 50_evals/               # apresentações de teste, critérios e scripts de teste
```

Para mudar o conteúdo, edite `20_knowledge/` e `30_design/`, e não as cópias em `40_plugin/`; quem atualiza as cópias é o `50_evals/scripts/sync_plugin_resources.py`. **Agentes de IA que trabalham no desenvolvimento deste repositório devem começar por [`AGENTS.md`](./AGENTS.md).**

---

## Licença e créditos

O código usa a licença Apache-2.0 ([`LICENSE`](./LICENSE)). As fichas de conhecimento, as skills, as especificações, a documentação e os exemplos usam a CC BY 4.0 ([`LICENSE-CONTENT`](./LICENSE-CONTENT)).

O método parte dos livros, dos artigos e do *SWD + AI Primer* de **Cole Nussbaumer Knaflic** e da equipe da **storytelling with data** ([storytellingwithdata.com](https://www.storytellingwithdata.com/)). As demais fontes estão citadas em [`NOTICE`](./NOTICE). As fichas e as skills foram escritas com palavras próprias; o repositório não inclui textos, imagens nem PDFs das fontes. Este projeto não tem vínculo com a storytelling with data nem endosso dela.
