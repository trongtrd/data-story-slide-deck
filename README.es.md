<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="Diapositiva de ejemplo: un gráfico de líneas compara el personal de las tiendas con el plan, junto a un gráfico de barras por puesto" width="90%">
</p>

# Data Story Slide Deck

[English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | [한국어](./README.ko.md) | **Español** | [Português](./README.pt-BR.md) | [Tiếng Việt](./README.vi.md)

**De un informe y sus datos a una presentación con historia que todavía puedes editar.**

Siete skills para agentes de IA (Claude Code, Codex, Antigravity, ZCode) que siguen el método *storytelling with data* (SWD). El agente se detiene cuatro veces para que apruebes el trabajo. El resultado es un archivo de PowerPoint con **gráficos nativos cuyos datos puedes editar**. Cada número de los gráficos se compara con tus archivos.

Esta es una versión resumida en español. La referencia completa es la [versión en inglés](./README.md).

## Empieza con un solo mensaje

No necesitas conocimientos técnicos ni escribir comandos. Copia este mensaje, completa los corchetes y envíalo a tu agente de IA:

```text
Instala las skills Data Story Slide Deck desde https://github.com/trongtrd/data-story-slide-deck siguiendo su README.
Después usa la skill deck-orchestrator para crear una presentación a partir de mi informe [ruta del informe] y de las tablas de resultados en [ruta de la carpeta].
El público es [quién]. El objetivo es [qué debe decidir o entender].
Pregúntame lo que falte y espera mi aprobación en cada paso.
```

**¿Tu informe es definitivo?** Si sus conclusiones no deben cambiar, añade esta línea:

```text
Las conclusiones del informe son definitivas. Conserva las conclusiones y los números, y pregúntame antes de corregir cualquier cosa.
```

### Qué necesitas

- Un agente de IA que pueda abrir archivos y ejecutar comandos en tu ordenador. Un chat web sin acceso a tus archivos no basta.
- Tu informe (Word, PDF o texto) y las tablas en las que se basa (CSV o Excel). Los gráficos se crean a partir de esas tablas.
- Python 3.10 o posterior. Si falta, el agente te avisará.

### Qué pasa después

1. El agente instala las skills y lee tus archivos. Es posible que antes te pida permiso.
2. Te hace algunas preguntas sobre el público y el objetivo, cada una con una respuesta recomendada.
3. Se detiene cuatro veces para mostrarte el contexto, la historia, los gráficos y las diapositivas terminadas. Responde «Aprobado» o explica con tus palabras qué cambiar.
4. Recibes un archivo de PowerPoint, `output/presentation.pptx`. Haz clic en cualquier gráfico para editar sus datos.

## Qué skill usar en cada caso

**¿No lo tienes claro? Usa `deck-orchestrator`.** Comprueba en qué punto está la presentación y llama a las demás skills en orden. Nombra otra skill solo si quieres volver a un paso concreto. Cada paso requiere que los anteriores estén aprobados.

| Skill | Función | Cuándo usarla | Mensaje de ejemplo |
|---|---|---|---|
| `deck-orchestrator` | Dirige todo el proceso | Empiezas una presentación o retomas una sin terminar | Usa deck-orchestrator para continuar la presentación de [carpeta] y dime en qué paso estamos. |
| `deck-context-griller` | Paso 1: público, objetivo y mensaje principal | Cambia el público, el objetivo o el mensaje principal | Usa deck-context-griller. Ahora el público es el consejo de administración; actualiza el contexto. |
| `deck-storyline-builder` | Paso 2: orden y títulos de las diapositivas | Hay que mejorar la historia, el orden o los títulos | Usa deck-storyline-builder. Pon la conclusión al principio y deja la presentación en 8 diapositivas. |
| `deck-visual-planner` | Paso 3: el gráfico de cada diapositiva | Un gráfico cuesta de leer o no encaja con el mensaje | Usa deck-visual-planner. La diapositiva 4 no se entiende bien; muéstrame otras opciones de gráfico. |
| `deck-builder` | Crea el archivo de PowerPoint | Ya aprobaste los gráficos o hay que corregir una diapositiva | Usa deck-builder. He aprobado el plan de gráficos; crea el archivo de PowerPoint. |
| `deck-reviewer` | Paso 4: revisa las diapositivas con tus datos | Vas a presentar o enviar la presentación | Usa deck-reviewer. Revisa la presentación y dime qué preguntas puede hacer el público. |
| `deck-finisher` | Ajusta solo el diseño | El contenido está bien, pero el diseño no, antes de tu aprobación final | Usa deck-finisher. Mejora los saltos de línea y la altura de los gráficos sin cambiar palabras ni números. |

## Instalación manual

Necesitas Python 3.10 o posterior. PowerPoint o LibreOffice es opcional y sirve para crear imágenes de revisión.

| Agente | Instalación |
|---|---|
| **Claude Code** | `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace` y después `claude plugin install data-story-slide-deck@data-story-slide-deck` |
| **Codex** | `codex plugin marketplace add trongtrd/data-story-slide-deck` y después `codex plugin add data-story-slide-deck@data-story-slide-deck` |
| **Antigravity** | Clona el repositorio y ejecuta `python 40_plugin/install.py` |
| **ZCode** | Clona el repositorio y ejecuta `python 40_plugin/install.py --target zcode` |

Después envía el mensaje de arriba sin la primera frase.

## Idioma de las diapositivas

Las reglas de títulos y tipografía solo existen para inglés y vietnamita. Puedes pedir diapositivas en español, pero no hay comprobaciones específicas y no se han probado. Revisa tú mismo los títulos, los saltos de línea y las fuentes.

La galería, la evaluación, las preguntas frecuentes y la lista de lo probado y lo no probado están en la [versión en inglés](./README.md).

## Licencia

El código usa Apache-2.0 y el contenido, CC BY 4.0. El proyecto se basa en el método de **storytelling with data**, pero no está afiliado a esa organización ni cuenta con su respaldo. Más detalles en [`NOTICE`](./NOTICE).
