"""
Comprobaciones automaticas de la practica integradora de la UD4.

Se ejecutan en GitHub Actions tras cada push. Revisan la forma del trabajo
(script, estilo, entorno, informe, capturas e historial), no su calidad:
una comprobacion superada no garantiza la calificacion, que pone el profesorado.

Para ejecutarlas en el equipo, con el entorno virtual activado:
    python -m pip install pytest pycodestyle
    python -m pytest -v tests
"""

import ast
import io
import re
import shutil
import subprocess
import sys
import tokenize
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "antologia.py"
INFORME = RAIZ / "INFORME.md"
REQUISITOS = RAIZ / "requirements.txt"
COMMITS_PROPIOS = 3  # sin contar el commit inicial que crea la plantilla
POETAS_MINIMAS = 6
IMAGENES = (".png", ".jpg", ".jpeg", ".gif", ".webp")
EDITORES = r"notepad\+\+|sublime|\bvim\b|neovim|\bnano\b|\bkate\b|gedit|\bmicro\b|\bzed\b|bloc de notas"

APARTADOS = {
    1: "Herramientas y versiones",
    2: "Configuración del editor externo",
    3: "Sesión de la Shell",
    4: "Ejecución en tres herramientas",
    5: "Error de sangrado",
    6: "Conclusión",
}


def git(*args):
    proceso = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True)
    return proceso.stdout.strip()


def leer_script():
    assert SCRIPT.is_file(), "Falta el archivo antologia.py en la raíz del repositorio."
    return SCRIPT.read_text(encoding="utf-8")


def arbol():
    try:
        return ast.parse(leer_script())
    except SyntaxError as error:
        pytest.fail(f"antologia.py tiene un error de sintaxis en la línea {error.lineno}: {error.msg}")


def ejecutar_script():
    leer_script()
    return subprocess.run([sys.executable, SCRIPT.name], cwd=RAIZ, capture_output=True,
                          text=True, encoding="utf-8", timeout=30)


def docstrings(modulo):
    """Nodos de las cadenas de documentacion del modulo y de sus funciones y clases."""
    nodos = set()
    for nodo in ast.walk(modulo):
        if isinstance(nodo, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if nodo.body and isinstance(nodo.body[0], ast.Expr) and isinstance(nodo.body[0].value, ast.Constant):
                nodos.add(id(nodo.body[0].value))
    return nodos


def valor_entero(nodo):
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, int) and not isinstance(nodo.value, bool):
        return nodo.value
    if isinstance(nodo, ast.UnaryOp) and isinstance(nodo.op, ast.USub):
        v = valor_entero(nodo.operand)
        return None if v is None else -v
    return None


def constantes():
    """Asignaciones de primer nivel a nombres en mayusculas: {nombre: nodo del valor}."""
    resultado = {}
    for nodo in arbol().body:
        if isinstance(nodo, ast.Assign):
            for destino in nodo.targets:
                if isinstance(destino, ast.Name) and destino.id.isupper():
                    resultado[destino.id] = nodo.value
    return resultado


def leer_informe():
    assert INFORME.is_file(), "Falta el archivo INFORME.md."
    return re.sub(r"<!--.*?-->", "", INFORME.read_text(encoding="utf-8"), flags=re.DOTALL)


def apartados():
    partes = re.split(r"^##\s+(\d+)\.", leer_informe(), flags=re.MULTILINE)
    return {int(partes[i]): partes[i + 1] for i in range(1, len(partes) - 1, 2)}


def filas_de_tabla(texto):
    """Filas de datos de las tablas Markdown (sin cabecera ni separador)."""
    filas = [l.strip() for l in texto.splitlines() if l.strip().startswith("|")]
    separadores = sum(1 for f in filas if re.fullmatch(r"\|[\s:|-]+\|?", f))
    return max(len(filas) - 2 * separadores, 0)


def bloques_de_codigo(texto):
    return re.findall(r"```[^\n]*\n(.*?)```", texto, flags=re.DOTALL)


def sin_bloques(texto):
    return re.sub(r"```.*?```", " ", texto, flags=re.DOTALL)


def palabras(texto):
    return len(re.findall(r"\w+", texto))


def imagenes_enlazadas(texto):
    return re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", texto)


# Script

def test_script_se_ejecuta():
    proceso = ejecutar_script()
    assert proceso.returncode == 0, "antologia.py termina con error:\n" + proceso.stderr[-800:]
    assert len(proceso.stdout.splitlines()) >= POETAS_MINIMAS + 2, "La salida del script es demasiado breve."


def test_shebang_y_docstring_del_modulo():
    texto = leer_script()
    assert texto.startswith("#!"), "La primera línea debe ser la línea shebang: #!/usr/bin/env python3"
    doc = ast.get_docstring(arbol())
    assert doc, "Falta la cadena de documentación del módulo, justo después de la línea shebang."
    assert palabras(doc) >= 15, "La docstring del módulo es demasiado breve: debe explicar qué hace el programa."
    assert re.search(r"fuente|wikipedia|consulta", doc, flags=re.I) and re.search(r"\b20\d\d\b", doc), (
        "La docstring del módulo debe indicar la fuente de los datos y la fecha de consulta."
    )


def test_seis_poetas():
    valores = constantes().values()
    textos = [v for v in valores if isinstance(v, ast.Constant) and isinstance(v.value, str) and "\n" not in v.value]
    anios = [valor_entero(v) for v in valores if valor_entero(v) is not None]
    assert len(textos) >= POETAS_MINIMAS, (
        f"Se esperan al menos {POETAS_MINIMAS} poetas en constantes con nombres en mayúsculas; hay {len(textos)} textos."
    )
    assert len(anios) >= 2 * POETAS_MINIMAS, (
        f"Cada poeta necesita su año de nacimiento y de fallecimiento en constantes; hay {len(anios)} años."
    )


def test_funcion_documentada():
    funciones = {n.name: n for n in ast.walk(arbol()) if isinstance(n, ast.FunctionDef)}
    assert "anios_vividos" in funciones, "Falta la función anios_vividos()."
    doc = ast.get_docstring(funciones["anios_vividos"])
    assert doc and palabras(doc) >= 5, "anios_vividos() debe tener una docstring según la PEP 257."
    primera = doc.splitlines()[0]
    assert primera.endswith("."), "La línea de resumen de la docstring debe terminar en punto (PEP 257)."


def test_cadena_de_varias_lineas():
    modulo = arbol()
    excluidas = docstrings(modulo)
    cadenas = [n for n in ast.walk(modulo) if isinstance(n, ast.Constant) and isinstance(n.value, str)
               and n.value.count("\n") >= 2 and id(n) not in excluidas]
    assert cadenas, "Falta una cadena de varias líneas (comillas triples) con un fragmento de poema."


def test_instruccion_en_varias_lineas():
    modulo = arbol()
    excluidas = docstrings(modulo)
    fuente = leer_script()
    lineas = fuente.splitlines()
    candidatas = []
    for nodo in ast.walk(modulo):
        if isinstance(nodo, (ast.Assign, ast.Expr)) and nodo.end_lineno > nodo.lineno:
            valor = nodo.value
            if id(valor) in excluidas:
                continue
            segmento = (ast.get_source_segment(fuente, valor) or "").lstrip("rRbBuUfF")
            if segmento.startswith(('"""', "'''")):
                continue  # una cadena entre comillas triples no cuenta como continuacion
            tramo = lineas[nodo.lineno - 1:nodo.end_lineno - 1]
            if not any(l.rstrip().endswith("\\") for l in tramo):
                candidatas.append(nodo.lineno)
    assert candidatas, "Falta al menos una instrucción repartida en varias líneas con paréntesis (sin barra invertida)."


def test_sin_punto_y_coma():
    lineas = []
    for token in tokenize.generate_tokens(io.StringIO(leer_script()).readline):
        if token.type == tokenize.OP and token.string == ";":
            lineas.append(token.start[0])
    assert not lineas, f"Hay punto y coma separando instrucciones en las líneas {lineas}: una instrucción por línea."


def test_comentarios():
    comentarios = [t for t in tokenize.generate_tokens(io.StringIO(leer_script()).readline)
                   if t.type == tokenize.COMMENT and not t.string.startswith("#!")]
    assert len(comentarios) >= 3, "Faltan comentarios que expliquen las decisiones (procedencia de los datos, límites...)."


def test_pycodestyle_sin_avisos():
    if not shutil.which("pycodestyle"):
        pytest.skip("pycodestyle no está instalado en este entorno: pip install pycodestyle")
    proceso = subprocess.run(["pycodestyle", "--max-line-length=79", SCRIPT.name],
                             cwd=RAIZ, capture_output=True, text=True)
    assert proceso.returncode == 0, "pycodestyle encuentra avisos en antologia.py:\n" + proceso.stdout[-800:]


# Entorno del proyecto

def test_requirements():
    assert REQUISITOS.is_file(), "Falta requirements.txt (pip freeze > requirements.txt con el entorno activado)."
    assert re.search(r"^pycodestyle\b", REQUISITOS.read_text(encoding="utf-8", errors="ignore"),
                     flags=re.MULTILINE | re.I), (
        "requirements.txt debe incluir pycodestyle, instalado en el entorno virtual del proyecto."
    )


def test_venv_no_subido():
    seguidos = git("ls-files")
    assert not re.search(r"(^|/)\.?venv/", seguidos, flags=re.MULTILINE), (
        "La carpeta del entorno virtual se ha subido al repositorio: debe quedar fuera (.gitignore)."
    )


# Informe

def test_estan_los_seis_apartados():
    encontrados = apartados()
    faltan = [f"{n}. {t}" for n, t in APARTADOS.items() if n not in encontrados]
    assert not faltan, "Faltan apartados numerados en INFORME.md: " + "; ".join(faltan)


@pytest.mark.parametrize("numero", list(APARTADOS))
def test_apartado_completado(numero):
    texto = apartados().get(numero, "")
    nombre = f"{numero}. {APARTADOS[numero]}"
    assert "_Pendiente._" not in texto, f"El apartado «{nombre}» sigue marcado como pendiente."
    assert palabras(texto) >= 20, f"El apartado «{nombre}» está vacío o es demasiado breve."


def test_herramientas_con_version():
    texto = apartados().get(1, "")
    assert re.search(r"\b3\.\d{1,2}(\.\d+)?\b", texto), "El apartado 1 debe indicar la versión de Python (por ejemplo, 3.14.6)."
    assert "IDLE" in texto, "El apartado 1 debe indicar la versión de IDLE."
    assert re.search(EDITORES, texto, flags=re.I), "El apartado 1 debe nombrar el editor externo utilizado."


def test_tabla_de_ajustes():
    filas = filas_de_tabla(apartados().get(2, ""))
    assert filas >= 4, f"La tabla de ajustes del editor externo debe tener al menos cuatro filas; tiene {filas}."


def test_sesion_de_la_shell():
    bloques = bloques_de_codigo(apartados().get(3, ""))
    prompts = sum(b.count(">>>") for b in bloques)
    assert prompts >= 5, (
        f"La sesión de la Shell debe ir en un bloque de código con al menos cinco instrucciones (>>>); hay {prompts}."
    )
    texto = "\n".join(bloques)
    assert "anios_vividos(" in texto, "La sesión debe incluir una llamada a anios_vividos() con datos nuevos."
    assert "help(" in texto, "La sesión debe incluir la consulta de la ayuda con help()."


def test_capturas_enlazadas():
    enlaces = imagenes_enlazadas(apartados().get(4, ""))
    assert len(enlaces) >= 3, f"Se esperan al menos tres capturas enlazadas en el apartado 4; hay {len(enlaces)}."
    for enlace in enlaces:
        ruta = RAIZ / enlace
        assert ruta.is_file(), f"La captura enlazada «{enlace}» no existe en el repositorio (revisad la ruta y las mayúsculas)."
        assert ruta.suffix.lower() in IMAGENES, f"«{enlace}» no es una imagen PNG, JPG, GIF o WEBP."


def test_error_de_sangrado():
    bloques = "\n".join(bloques_de_codigo(apartados().get(5, "")))
    assert re.search(r"IndentationError|TabError", bloques), (
        "El apartado 5 debe recoger, en un bloque de código, el mensaje exacto del error de sangrado."
    )


def test_conclusion_extension():
    n = palabras(sin_bloques(apartados().get(6, "")))
    assert 80 <= n <= 280, f"La conclusión debe tener entre 80 y 250 palabras, aproximadamente; tiene {n}."


def test_conclusion_tres_herramientas():
    texto = apartados().get(6, "")
    assert re.search(r"shell", texto, flags=re.I), "La conclusión debe tratar la ventana Shell."
    assert re.search(r"IDLE", texto), "La conclusión debe tratar el editor de IDLE."
    assert re.search(EDITORES + r"|externo", texto, flags=re.I), "La conclusión debe tratar el editor externo."


# Historial

def test_historial():
    total = int(git("rev-list", "--count", "HEAD") or 0)
    propios = total - 1
    assert propios >= COMMITS_PROPIOS, (
        f"Se esperan al menos {COMMITS_PROPIOS} commits propios, repartidos a lo largo del trabajo; hay {propios}."
    )
