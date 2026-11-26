# UD4. Práctica integradora: una antología, tres herramientas

Este repositorio procede de la plantilla de la tarea. Los archivos `ENUNCIADO.md` y `.gitignore` y las carpetas `.github` y `tests` forman parte de la plantilla y no debéis modificarlos. Vuestro trabajo irá en `antologia.py` (que tendréis que crear), `INFORME.md`, `requirements.txt` y la carpeta `capturas`.

---

## Antes de empezar

1. Comprobar que este repositorio es **privado** y que está en vuestra cuenta personal, con el nombre `5098-ud4-usuario` (donde `usuario` es el nombre de vuestra cuenta de GitHub).
2. Invitar como colaboradora a la cuenta del profesorado indicada en el aula virtual: **Settings**, **Collaborators**, **Add people**.
3. Clonar el repositorio en el equipo y trabajar siempre dentro de la carpeta clonada.
4. Crear el entorno virtual dentro de la carpeta: `python -m venv .venv`, **activarlo e [instalar en él `pycodestyle`](https://pycodestyle.pycqa.org/en/latest/) con `pip install pycodestyle`**. Después, `pip freeze > requirements.txt`.

---

## Enunciado

Vamos a escribir un programa sencillo con buena forma y a comprobar que funciona igual en la Shell, en el editor de IDLE, en un editor externo y en la terminal.

1. Escribid en el **editor de IDLE** `antologia.py`, una antología de **al menos seis poetas** de épocas y ámbitos distintos. Debe tener: línea *shebang*; **docstring del módulo** con el propósito, la fuente de los datos y la fecha de consulta; los datos de cada poeta en **constantes** en mayúsculas; una función **`anios_vividos()`** con su docstring según la PEP 257; una **cadena de varias líneas** con un fragmento de un poema en dominio público, con la obra y el año en un comentario; al menos una **instrucción repartida en varias líneas** con paréntesis, y **comentarios** que expliquen decisiones. Sin punto y coma, sin líneas de más de 79 caracteres y **sin avisos de `pycodestyle antologia.py`**.
2. Ejecutadlo con <kbd>F5</kbd> y usad la **ventana Shell** para inspeccionar al menos tres constantes, llamar a `anios_vividos()` con datos nuevos y consultar `help(anios_vividos)`.
3. Configurad un **editor externo** (Notepad++, Sublime Text, Vim o nano), añadid desde él **una poeta más** y ejecutad el script desde la **terminal**.
4. Introducid a propósito un **error de sangrado**, anotad el mensaje exacto, corregidlo y documentadlo.
5. Completad los seis apartados de `INFORME.md`: herramientas y versiones, configuración del editor externo (tabla de cuatro ajustes como mínimo), sesión de la Shell (en un bloque de código), ejecución en tres herramientas (tres capturas como mínimo), error de sangrado y conclusión (entre 80 y 250 palabras).

Guardad las capturas en la carpeta `capturas`, en PNG o JPG, con nombres sin espacios ni tildes, y enlazadlas desde el informe con rutas relativas: `![Ejecución en IDLE](capturas/idle.png)`.

### Historial

- Al menos **tres commits propios**, repartidos a lo largo del trabajo y con mensajes descriptivos (por ejemplo, uno con el script, otro tras el editor externo y otro con el informe). Un único commit final no se considera válido.

---

## Comprobaciones automáticas

Tras cada `git push`, GitHub Actions ejecuta las comprobaciones de la carpeta `tests`. El resultado aparece junto a cada commit en la página del repositorio: marca verde si se superan todas y cruz roja si alguna falla. La pestaña **Actions** indica cuál y por qué.

Las comprobaciones revisan la **forma** del trabajo (que el script se ejecute y pase `pycodestyle`, que tenga docstrings, seis poetas, una cadena de varias líneas y ningún punto y coma, que el informe tenga sus apartados, tablas, bloques de código y capturas, que `.venv` no se haya subido), no su calidad: **orientan, pero no califican**. También podéis ejecutarlas en vuestro equipo, con el entorno activado:

```bash
python -m pip install pytest pycodestyle
python -m pytest -v tests
```

---

## Evaluación

La práctica se evaluará con una de estas tres notas, igual que el resto de tareas opcionales del módulo:

| Nota | Criterio |
|:--:|---|
| **10** | Completa y correcta en lo esencial, aunque tenga detalles mejorables |
| **5** | Entregada y corregible, pero incompleta o con errores de fondo en algún apartado |
| **0** | No entregada, entregada fuera de plazo, imposible de corregir (repositorio inaccesible o hash que no figura en GitHub) o con copia |

Para decidir la nota revisaré la sesión de la Shell; la escritura de las instrucciones (una por línea y alguna repartida en varias); el sangrado y el error documentado; las docstrings y los comentarios; la instalación, configuración y prueba del editor externo; el estilo del script, el entorno virtual y `requirements.txt`; la conclusión, y la presentación y el uso de Git.

---

## Entrega

1. Enviad todo el trabajo con `git push` y comprobad con `git status` que la rama está al día con `origin/main`.
2. Abrid la página del repositorio en GitHub y copiad el hash abreviado del último commit (siete caracteres). Si aparece en GitHub, está enviado.
3. Entregad en la tarea del aula virtual, antes de la fecha de cierre, un texto con estas dos líneas:

```text
Repositorio: https://github.com/usuario/5098-ud4-<usuario>
Commit: a1b2c3d
```

> Una vez más, **`<usuario>` es el nombre de vuestra cuenta de GitHub**, no la palabra "usuario", y el hash es el del último commit que queréis que se evalúe.

La versión corregida es la del commit indicado, aunque después se añadan otros. Si el plazo sigue abierto, la entrega se puede actualizar con un hash nuevo.
