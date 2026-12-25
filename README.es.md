<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="Diapositiva de ejemplo: un gráfico de líneas compara el personal de las tiendas con el previsto, junto a un gráfico de barras por puesto" width="90%">
</p>

# Data Story Slide Deck

[English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | [한국어](./README.ko.md) | **Español** | [Português](./README.pt-BR.md) | [Tiếng Việt](./README.vi.md)

**Convierte tu informe y sus datos en una presentación con hilo conductor, que puedes seguir editando en PowerPoint.**

[![CI](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml/badge.svg)](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/trongtrd/data-story-slide-deck?label=release)](https://github.com/trongtrd/data-story-slide-deck/releases) [![License](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)](#licencia-y-fuentes)

Data Story Slide Deck es un conjunto de siete skills para agentes de IA (Claude Code, Codex, Antigravity y ZCode) basado en el método *storytelling with data* (SWD). El agente prepara la presentación y tú das el visto bueno en cuatro momentos del proceso. Al final tienes un archivo de PowerPoint con **gráficos de verdad, no imágenes: puedes cambiar sus datos cuando quieras**, y una versión HTML para verla en el navegador. Además, todas las cifras de los gráficos se cotejan con tus archivos.

> [!NOTE]
> **La versión `v0.2.1`** corrige cuatro fallos detectados al preparar diapositivas a partir de un informe real: en la presentación HTML las barras ya no tapan las etiquetas de valores, los gráficos mantienen su tamaño de un clic a otro, los colores y las negritas se comprueban antes de que apruebes cada gráfico y no después, y el agente te indica cuántas afirmaciones del informe se han dejado fuera por descartar secciones enteras. Novedades de la `v0.2.0`: puedes pasar a diapositivas un informe ya cerrado sin alterar sus conclusiones, ver ya dibujado cada gráfico propuesto antes de aprobarlo y contar con una revisión más estricta de los títulos, la redacción y la forma de expresar la incertidumbre. Lo que se ha probado está en [Status and limitations](./40_plugin/README.md#status-and-limitations) (en inglés).

[Empezar](#empieza-con-un-solo-mensaje) · [Qué skill usar](#qué-skill-usar-en-cada-caso) · [Instalación](#instalación-manual) · [Por qué existe](#por-qué-existe-este-proyecto) · [Ejemplos](#ejemplos-de-diapositivas) · [Cómo funciona](#cómo-funciona) · [¿Es para ti?](#es-para-ti) · [Preguntas frecuentes](#preguntas-frecuentes)

---

## Empieza con un solo mensaje

No necesitas conocimientos técnicos ni escribir comandos. Copia este mensaje, rellena lo que va entre corchetes y envíaselo a tu agente de IA:

```text
Instala las skills Data Story Slide Deck desde https://github.com/trongtrd/data-story-slide-deck siguiendo su README.
Después usa la skill deck-orchestrator para crear una presentación a partir de mi informe [ruta del informe] y de las tablas de resultados que hay en [ruta de la carpeta].
El público es [quién]. El objetivo es [qué debe decidir o entender].
Pregúntame lo que falte y espera mi aprobación en cada paso.
```

**¿El informe ya está cerrado y sus conclusiones no pueden cambiar?** Añade esta línea:

```text
Las conclusiones del informe son definitivas. Conserva las conclusiones y las cifras, y pregúntame antes de corregir cualquier cosa.
```

### Qué necesitas

- Un agente de IA capaz de abrir archivos y ejecutar comandos en tu equipo. Los chats web que no pueden leer tus archivos no sirven.
- Tu informe (Word, PDF o texto) y las tablas de datos en las que se apoya (CSV o Excel), porque de ellas salen los gráficos: la presentación solo puede mostrar cifras que estén en tus archivos.
- Python 3.10 o posterior. Si no lo tienes, el agente te avisará.

### Qué pasa después de enviarlo

1. El agente instala las skills y lee tus archivos. Puede que antes te pida permiso.
2. Te hace unas preguntas sobre el público y el objetivo, siempre con una respuesta sugerida.
3. Se detiene cuatro veces para enseñarte su trabajo: el contexto, la historia, los gráficos y, por último, las diapositivas terminadas. Si te parece bien, responde «Aprobado»; si no, dile qué quieres cambiar.
4. Recibes el archivo de PowerPoint `output/presentation.pptx`. Para cambiar los datos de un gráfico, haz clic derecho sobre él y elige «Editar datos».

Las instrucciones detalladas para el agente de IA están en el [README en inglés](./README.md#start-with-one-message), en el apartado «For AI agents».

---

## Qué skill usar en cada caso

**Si tienes dudas, usa `deck-orchestrator`.** Mira en qué punto está la presentación y va llamando a las demás skills en orden. Solo tienes que nombrar otra cuando quieras volver a un paso concreto. No se puede avanzar a un paso sin haber aprobado los anteriores.

| Skill | Qué hace | Cuándo usarla | Mensaje de ejemplo |
|---|---|---|---|
| `deck-orchestrator` | Dirige todo el proceso | Vas a empezar una presentación o a retomar una a medias | Usa deck-orchestrator para seguir con la presentación de [carpeta] y dime en qué paso estamos. |
| `deck-context-griller` | Paso 1: define el público, el objetivo y el mensaje principal | Ha cambiado alguna de esas tres cosas | Usa deck-context-griller. Ahora el público es el consejo de administración; actualiza el contexto. |
| `deck-storyline-builder` | Paso 2: ordena las diapositivas y redacta los títulos | La historia, el orden o los títulos no terminan de funcionar | Usa deck-storyline-builder. Pon la conclusión al principio y deja la presentación en 8 diapositivas. |
| `deck-visual-planner` | Paso 3: elige el gráfico de cada diapositiva | Un gráfico es difícil de leer o no transmite el mensaje | Usa deck-visual-planner. La diapositiva 4 no se entiende bien; muéstrame otras opciones de gráfico. |
| `deck-builder` | Crea el archivo de PowerPoint | Ya has aprobado los gráficos o hay que corregir una diapositiva | Usa deck-builder. He aprobado la propuesta de gráficos; crea el archivo de PowerPoint. |
| `deck-reviewer` | Paso 4: coteja las diapositivas con tus datos | Estás a punto de presentar o enviar la presentación | Usa deck-reviewer. Revisa la presentación y dime qué preguntas podría hacer el público. |
| `deck-finisher` | Retoca solo el diseño | El contenido está bien, pero el diseño se puede mejorar y aún no has dado la aprobación final | Usa deck-finisher. Mejora los saltos de línea y la altura de los gráficos sin tocar el texto ni las cifras. |

---

## Instalación manual

Necesitas Python 3.10 o posterior. Microsoft PowerPoint o LibreOffice son opcionales: sirven para exportar las diapositivas como imágenes y revisarlas. Encontrarás todos los detalles y opciones en [`40_plugin/README.md`](./40_plugin/README.md) (en inglés).

### Pruébalo sin agente (un minuto, más o menos)

```bash
git clone https://github.com/trongtrd/data-story-slide-deck.git
cd data-story-slide-deck
python 40_plugin/install.py --deps-only                  # crea un entorno de Python propio en ~/.data-story-slide-deck
python 40_plugin/scripts/deckctl.py smoke --keep ./demo  # genera el ejemplo incluido, de dos diapositivas
```

Obtendrás `demo/output/presentation.pptx` y una versión HTML. Abre el archivo de PowerPoint, haz clic derecho en un gráfico y elige «Editar datos»: ahí están las cifras, listas para cambiarlas. Si tienes PowerPoint o LibreOffice, en `demo/renders/` verás también imágenes generadas a partir de ese mismo `.pptx`. El ejemplo usa datos ficticios y se salta las aprobaciones; tus presentaciones sí pasarán por ellas.

### Instálalo en tu agente

| Agente | Instalación |
|---|---|
| **Claude Code** | Ejecuta `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace` y luego `claude plugin install data-story-slide-deck@data-story-slide-deck`. No quites `#marketplace` del final de la dirección: sin esa parte, Claude Code intenta descargar el repositorio completo y en Windows falla con el error `EPERM`. |
| **Codex** | Ejecuta `codex plugin marketplace add trongtrd/data-story-slide-deck` y luego `codex plugin add data-story-slide-deck@data-story-slide-deck`. También puedes clonar el repositorio y ejecutar `python 40_plugin/install.py`. |
| **Antigravity** | Clona el repositorio y ejecuta `python 40_plugin/install.py`. |
| **ZCode** | Clona el repositorio y ejecuta `python 40_plugin/install.py --target zcode`. |

El instalador crea un entorno de Python propio en `~/.data-story-slide-deck`, copia las skills en la carpeta donde las busca cada agente y genera un ejemplo para comprobar que todo funciona. Con `--uninstall` se borra únicamente lo que creó el instalador. Si instalas las skills como plugin y falta el entorno de Python, te avisarán la primera vez que las uses y te explicarán cómo crearlo.

Cuando termines, envía el [mensaje del principio](#empieza-con-un-solo-mensaje) sin la primera frase.

---

## Por qué existe este proyecto

Si le pides una presentación a una IA, lo normal es que recibas listas de viñetas sobre una plantilla, gráficos en forma de imagen que no puedes editar o cifras que ya no coinciden con las del informe. Estas skills trabajan de otra manera.

| | |
|---|---|
| **Gráficos que puedes seguir editando** | Son gráficos de PowerPoint con los datos dentro: cambias una cifra y la barra se mueve; también puedes cambiar el estilo. En PowerPoint 16 para Windows, los 37 gráficos probados seguían intactos después de abrirlos, editarlos, guardarlos y volver a abrirlos. |
| **Cifras con origen conocido** | Cada valor de un gráfico remite a una celda o a una línea de tus archivos, y un programa los compara antes de crear las diapositivas. |
| **Primero apruebas, luego se crean las diapositivas** | Hay cuatro aprobaciones: el contexto, la historia, la propuesta de gráficos y, por último, la presentación ya creada y revisada. Si un paso no está aprobado, o cambia después de aprobarlo, el siguiente no arranca. |
| **Una historia, no un volcado de datos** | Siguiendo el método *storytelling with data*, cada diapositiva lleva un título que dice la conclusión, y basta con leer los títulos para seguir la historia. Los datos secundarios van en gris y el color se reserva para lo importante. |
| **Comprobaciones hechas por un programa, no a ojo** | Los comandos `validate` y `qa` indican si la presentación supera las comprobaciones. En Windows con PowerPoint se mide además cada cuadro de texto para detectar texto cortado o superpuesto. |
| **Lo que el programa no detecta** | El programa no puede juzgar si la historia es la adecuada para tu público. Tampoco revisa las etiquetas dentro de los gráficos, las imágenes ni cómo se ve todo en PowerPoint para Mac. Eso lo revisas tú en la última aprobación (G4). |

Además de `output/presentation.pptx` y la versión HTML, conservas los documentos de cada aprobación (`context_brief.md`, `storyline.md`, `slide_spec.yaml` y `review_report_g4.md`) y las imágenes de revisión generadas a partir del propio `.pptx`.

---

## Ejemplos de diapositivas

Estas diapositivas salen de las presentaciones de prueba que hay en [`50_evals/runs/`](./50_evals/runs/). Las situaciones, las empresas y las cifras son inventadas. Las imágenes de la presentación Editorial se exportaron con PowerPoint; las demás, con LibreOffice, para que las pruebas automáticas se puedan comparar en cualquier sistema operativo.

<table>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_04.png" alt="Dos gráficos de barras que comparan beneficio y esfuerzo, con una frase de recomendación"><br><b>Beneficio y esfuerzo, lado a lado</b>, con la decisión</td>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_05.png" alt="Mapa de calor con la puntuación de las tiendas"><br><b>Tabla con mapa de calor</b></td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_14.png" alt="Gráfico de puntos con los tiempos de espera por franja horaria"><br><b>Gráfico de puntos</b>: cada punto es una tienda</td>
    <td width="50%"><img src="50_evals/runs/bench_en_nurse_staffing/renders/slide_03.png" alt="Serie de gráficos pequeños con la puntuación de competencias por unidad"><br><b>Serie de gráficos pequeños</b>, con la misma escala</td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/bench_en_software_1plus4/renders/slide_01.png" alt="Barras apiladas con los ingresos por producto, en la paleta azul"><br><b>Barras apiladas</b> con la paleta azul</td>
    <td width="50%"><img src="50_evals/runs/bench_vi_briefing_no_ask/renders/slide_06.png" alt="Diapositiva en vietnamita: barras apiladas divergentes por tamaño de cooperativa"><br><b>Presentación en vietnamita</b>: barras apiladas divergentes con el total de cada lado</td>
  </tr>
</table>

---

## Cómo funciona

```mermaid
flowchart LR
    IN["Tu informe<br/>y tus datos"] --> G1["G1<br/>Contexto"]
    G1 --> G2["G2<br/>Historia"]
    G2 --> G3["G3<br/>Propuesta de gráficos"]
    G3 --> G4["G4<br/>Creación y revisión"]
    G4 --> OUT["Presentación<br/>.pptx + .html"]
```

| Aprobación | Qué apruebas | Archivo |
|---|---|---|
| **G1 Contexto** | Quién decide, qué tiene que hacer y el mensaje principal resumido en una frase (la Big Idea) | `context_brief.md` |
| **G2 Historia** | El desarrollo de la historia y el título de cada diapositiva, que enuncia su conclusión | `storyline.md` |
| **G3 Propuesta de gráficos** | Dos o tres opciones por diapositiva, con lo que cada una deja ver y lo que oculta | la propuesta de gráficos dentro de `storyline.md` y un borrador de `slide_spec.yaml` |
| **G4 Creación y revisión** | La presentación creada a partir de `slide_spec.yaml`, ya exportada a imágenes, revisada y con el diseño retocado. La decisión final es tuya | `output/`, `renders/` y `review_report_g4.md` |

Cuatro principios se aplican en todo el proceso:

1. **El agente propone y tú decides.** Nunca se inventa quién es tu público: te lo pregunta. Hace como mucho cuatro preguntas por ronda, siempre con una respuesta sugerida.
2. **Primero el contenido, después la forma.** Si un paso no está aprobado, o ha cambiado desde que lo aprobaste, el siguiente no arranca.
3. **El resultado se puede editar.** Los gráficos son de PowerPoint, no imágenes pegadas.
4. **Funciona en cualquier equipo.** Usa fuentes del sistema (Aptos o, si no está, Arial) y cinco paletas probadas para daltonismo, impresión en blanco y negro y proyector. El tema corporativo y las fuentes propias los añades tú.

La función de cada una de las siete skills está en [Qué skill usar en cada caso](#qué-skill-usar-en-cada-caso).

---

## ¿Es para ti?

| Tu situación | ¿Te sirve? | Por qué |
|---|---|---|
| Tienes un informe con sus datos y necesitas una presentación para tomar una decisión o para enviarla antes de una reunión | Sí | Para eso se creó. |
| Quieres gráficos que se puedan editar en PowerPoint | Sí | Son gráficos de PowerPoint con los datos dentro. |
| Quieres que una persona apruebe el contexto, la historia y los gráficos antes de crear las diapositivas | Sí | Hay cuatro aprobaciones y no se pueden saltar. |
| Tu presentación es en inglés o en vietnamita | Sí | Hay reglas de títulos y tipografía para estos dos idiomas. |
| Tu presentación es en español, portugués, chino, japonés o coreano | Con reservas | Puedes pedirla, pero las reglas de idioma y la revisión de títulos no cubren estos idiomas y todavía no hemos hecho pruebas con ellos. Revisa tú los títulos, los saltos de línea y las fuentes. |
| Quieres un tema corporativo, fuentes propias o colores decorativos | No incluido | Hay un único diseño, sobrio, y cinco paletas. El estilo de tu marca puedes añadirlo cuando tengas el archivo. |
| Tienes cifras, pero no los archivos de donde salen | No | Cada valor de un gráfico tiene que remitir a una celda o a una línea de tus archivos. |
| Quieres una presentación terminada sin tener que revisarla | No | El agente prepara el borrador y tú lo revisas en la última aprobación (G4). |
| Necesitas el HTML como resultado principal | Todavía no | El HTML es un complemento y su tipografía se revisa con menos rigor. |

---

## Evaluación

Siete presentaciones de prueba, en inglés y en vietnamita, se puntúan sobre 100. Solo cuenta lo que un programa puede verificar, así que la nota máxima indica que la presentación es correcta desde el punto de vista técnico; decidir si cuenta la historia adecuada te corresponde a ti. Las presentaciones, los criterios, los resultados de las pruebas hechas con agentes hasta ahora y los comandos para repetir las comprobaciones están en [`50_evals/README.md`](./50_evals/README.md) (en inglés).

---

## Preguntas frecuentes

<details>
<summary><b>¿Puedo hacer las diapositivas en español?</b></summary>

Puedes pedirlas, pero de momento solo hay reglas de títulos y tipografía para el inglés y el vietnamita. No hay comprobaciones específicas para el español ni hemos hecho pruebas, así que revisa tú los títulos, los saltos de línea y las fuentes.
</details>

<details>
<summary><b>¿Se abre en Keynote o en Google Slides?</b></summary>

Los gráficos son gráficos estándar de PowerPoint, pero hasta ahora solo lo hemos probado con PowerPoint 16 para Windows y con LibreOffice. No lo hemos probado con Keynote ni con Google Slides.
</details>

<details>
<summary><b>¿Necesito una clave de API o conexión a internet?</b></summary>

No necesitas ninguna clave de API adicional: las skills funcionan dentro del agente que ya usas y los scripts de Python se ejecutan en tu equipo. Internet solo hace falta para la instalación y, si tu agente trabaja en línea, para el propio agente.
</details>

<details>
<summary><b>¿Puedo usar los colores y las fuentes de mi empresa?</b></summary>

Los colores, sí: díselo al agente en la primera aprobación (G1) y usará uno de ellos como color de énfasis, tras comprobar su contraste. Una fuente corporativa funciona si está instalada en todos los equipos donde se abra la presentación. Las plantillas `.potx` no son compatibles.
</details>

<details>
<summary><b>¿Por qué el agente me hace tantas preguntas?</b></summary>

Porque no se inventa quién es el público ni qué tiene que decidir. Hace como mucho cuatro preguntas por ronda y todas traen una respuesta sugerida: si te convence, la aceptas y sigues adelante.
</details>

<details>
<summary><b>¿Puedo saltarme una aprobación?</b></summary>

No. Ningún paso arranca hasta que apruebas el anterior, y la presentación solo se da por terminada cuando la aceptas en G4.
</details>

---

## Estructura del repositorio

```text
data-story-slide-deck/
├── README.md, AGENTS.md    # para personas / para agentes de IA
├── 00_admin/               # estado, hoja de ruta, pendientes, decisiones, convenciones
├── 10_sources/SOURCES.md   # fuentes estudiadas (las notas no son públicas)
├── 20_knowledge/           # 93 fichas de conocimiento que aplican las skills
├── 30_design/              # flujo de trabajo y formato de los archivos
├── 40_plugin/              # el producto: skills, scripts, instalador
└── 50_evals/               # presentaciones de prueba, criterios y scripts de prueba
```

Para cambiar el contenido, edita `20_knowledge/` y `30_design/`, no sus copias en `40_plugin/`; de actualizar las copias se encarga `50_evals/scripts/sync_plugin_resources.py`. **Los agentes de IA que trabajen en el desarrollo de este repositorio deben empezar por [`AGENTS.md`](./AGENTS.md).**

---

## Licencia y fuentes

El código se publica con licencia Apache-2.0 ([`LICENSE`](./LICENSE)). Las fichas de conocimiento, las skills, las especificaciones, la documentación y los ejemplos, con CC BY 4.0 ([`LICENSE-CONTENT`](./LICENSE-CONTENT)).

El método parte de los libros, los artículos y el *SWD + AI Primer* de **Cole Nussbaumer Knaflic** y el equipo de **storytelling with data** ([storytellingwithdata.com](https://www.storytellingwithdata.com/)). Las demás fuentes se citan en [`NOTICE`](./NOTICE). Las fichas y las skills están redactadas con palabras propias; el repositorio no incluye textos, imágenes ni PDF de las fuentes. Este proyecto no está afiliado a storytelling with data ni cuenta con su respaldo.
