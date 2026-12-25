# Mapa de tecnologías

Diez líneas por tecnología: qué es, qué hace aquí, dónde está y cómo romperla para ver qué pasa.

## Workspaces de uv

- **Qué es:** varios paquetes de Python en un repositorio, con un solo entorno y un solo `uv.lock`.
- **Qué hace aquí:** cada parte del mundo declara sus propias dependencias, pero todas usan las mismas versiones.
- **Dónde está:** `[tool.uv.workspace]` en `pyproject.toml`. El primer miembro es `libs/`, que se importa como `common`.
- **Cómo romperla:** cambia la versión de `ruff` en `pyproject.toml` y lanza `make check`. Falla antes de empezar, porque `--locked` exige que `uv.lock` coincida.

## Hook `Stop` y reglas `deny` de Claude Code

- **Qué es:** un hook es un programa que Claude Code ejecuta en un momento fijo; `Stop` salta cuando el agente quiere terminar. Una regla `deny` le prohíbe una acción.
- **Qué hace aquí:** el hook lanza `make check` y, si falla, devuelve el trabajo con el error. Las reglas impiden leer `.env`, subir a `main` y fusionar un PR.
- **Dónde está:** `.claude/settings.json` y `.claude/hooks/stop-check.sh`.
- **Hasta dónde llega:** Claude Code deja terminar tras ocho bloqueos seguidos, y una regla `deny` solo reconoce las formas habituales de un comando. Lo que de verdad protege `main` es GitHub.
- **Cómo romperla:** escribe `x: int = "a"` en `libs/common/roto.py` y pide cualquier cosa al agente. No podrá terminar hasta arreglarlo.

## GitHub Actions

- **Qué es:** máquinas de GitHub que ejecutan comandos cuando cambia el repositorio.
- **Qué hace aquí:** lanza `make test` en un clon limpio, en cada PR y en cada cambio de `main`.
- **Dónde está:** `.github/workflows/ci.yml`. Las acciones ajenas se fijan por el hash del commit, porque una etiqueta se puede mover.
- **Cómo romperla:** sube a una rama un archivo mal formateado y abre un PR. El control `test` sale en rojo.

## OpenTelemetry

- **Qué es:** el estándar para registrar qué hace un programa. Una traza es el recorrido de una petición; cada paso es un *span*.
- **Qué hace aquí:** de momento, `create_tracer_provider` prepara las trazas de cada servicio. Aún no se envían a ningún sitio: Tempo y Grafana llegan en la tarea 12.
- **Cómo se enlaza con la partida:** el motor da a cada acción un `traceparent` derivado de la semilla. El servicio continúa esa misma traza y no sabe de qué agente es.
- **Dónde está:** `libs/common/telemetry.py` y `derive_traceparent` en `libs/common/ids.py`.
- **Cómo romperla:** cambia `"trace"` por otra palabra en `ids.py` y lanza `make check`. Falla la prueba que fija los identificadores, porque las partidas grabadas dejarían de coincidir.
