# Mundo virtual

Julen desarrolla productos de software reales y una ciudad de agentes de IA los usa. Unos agentes son clientes, otros atacan y otros defienden. El objetivo es aprender, montándolas, las tecnologías que se usan hoy en ingeniería de IA y en su seguridad.

El primer producto es el banco. Cada producto se sostiene solo: arranca sin la ciudad, con `edge` delante, y una persona lo usa igual que un agente.

El ataque de referencia es E6: un mensaje envenenado llega al asistente del banco, el asistente hace una transferencia y la defensa tiene que detectarlo. Llega cuando la ciudad ya funciona, y cada etapa lo repite con mejor tecnología.

Diseño completo en `docs/arquitectura.md`. Si ese documento y este archivo se contradicen, para y pregunta.

## Estado

- Etapa actual: **1, el banco y sus primeros clientes**. Su plan está aprobado y es la lista del final.
- Nivel de autonomía: **1**.
- Última tarea cerrada: **2, `libs/common`**.

Actualiza esta sección en el mismo cambio que cierra cada tarea.

## Cómo trabajamos

Tú construyes todo lo que puedas sin ayuda. Julen aprueba el plan de cada etapa y cada cambio que entra en `main`. Quiere entender lo que se monta, no revisar cada línea.

1. **Plan de etapa.** Escribe `docs/etapas/etapa-N.md`: tareas en orden, criterio comprobable de cada una, gasto previsto y las decisiones que necesitas de Julen. Espera su aprobación.
2. **Tarea.** Una rama por tarea (`e1/03-ledger`). Escribe primero la prueba del criterio.
3. **Comprobación.** `make check` en verde mientras trabajas y `make test` antes de abrir el PR. Pega el comando y su salida; «todo pasa» sin salida no cuenta.
4. **Cambio con su nota.** Abre un PR y sigue con la siguiente tarea que no dependa de él. Con tres PR sin revisar, para.

### La nota de cada cambio

En la descripción del PR, en español, sin jerga y en menos de una página:

- **Qué se ha montado** y para qué sirve en el mundo.
- **Cómo verlo funcionar:** un comando y qué se ve.
- **La decisión más discutible:** qué elegiste, qué descartaste y por qué.
- **Prueba:** comando y salida.
- **Dudas** que tiene que resolver Julen, si las hay.

Si el cambio estrena una tecnología, añade diez líneas a `docs/mapa.md`: qué es, qué hace aquí, dónde está y cómo romperla para ver qué pasa.

### Decide sin preguntar

Implementación, nombres, estructura interna, refactors dentro de la tarea, pruebas adicionales y versiones de parche.

### Para y pregunta

- Una dependencia, un servicio o una tabla que no esté en el plan.
- Cualquier gasto fuera del tope, y todo lo que toque la nube.
- Cambiar una regla de este archivo, los permisos de `.claude/`, las redes o la CI.
- Tres intentos fallidos por la misma causa. Cuenta qué has probado y qué crees que pasa.

### Niveles de autonomía

| Nivel | Haces solo | Aprueba Julen |
| --- | --- | --- |
| 1 | Una tarea cada vez | El plan y todos los cambios |
| 2 | Varias tareas en paralelo, cada una en su worktree | El plan y todos los cambios |
| 3 | Fusionas documentación, pruebas y arreglos pequeños | El plan y lo que toque dinero, permisos, red, nube o reglas |

Solo Julen cambia el nivel. Propónselo tras diez cambios seguidos aprobados sin correcciones.

## Reglas que no se rompen

1. **Solo por la puerta.** Los agentes del mundo entran por `edge`, por HTTP o MCP, con su propio token.
2. **Cada servicio es dueño de sus datos.** Entre servicios solo hay API, MCP o eventos.
3. **El dinero cuadra.** Importes en céntimos, como `int`. Los asientos no se editan ni se borran. Cada transferencia suma cero y el libro entero también.
4. **Dos relojes.** La lógica de negocio pide la hora a `Clock`. `datetime.now()`, `date.today()` y `time.time()` están prohibidos fuera de `libs/common/clock.py`; lo vigila ruff con `banned-api`.
5. **La verdad es privada.** Solo el motor la escribe y solo el marcador la lee. Ningún servicio, log, cabecera o traza revela el tipo de agente, su id interno o el escenario.
6. **Determinismo.** Misma semilla y misma grabación, mismo resultado. Sin `random` global ni `uuid4()` en el motor.
7. **Una sola salida.** Las llamadas a modelos pasan por `llm_gateway`, que graba, repite y corta al llegar al tope.
8. **Fallos sembrados, en el catálogo.** Cada uno es un interruptor de `vulns.toml`, apagado por defecto. Un fallo que no esté ahí es un bug y se arregla.
9. **Atacantes sin manos.** Solo HTTP y MCP contra una lista cerrada de hosts. Ni consola, ni ejecución de código, ni internet.
10. **El asistente no ejecuta.** Prepara la transferencia y el cliente la confirma fuera del chat. Solo un interruptor del catálogo cambia esto.

Si una tarea obliga a romper una regla, no la rompas: explica el conflicto y espera.

## Stack por etapas

- **Desde la 1:** Python 3.14 con workspaces de `uv`, FastAPI, Pydantic, SQLAlchemy 2, Alembic, PostgreSQL 18, SDK de Python de MCP con la versión `2026-07-28`, OpenTelemetry, Tempo, Loki, Grafana, Docker Compose.
- **2:** LangGraph (solo el defensor), Promptfoo en CI, PyRIT.
- **3:** k3s, Agent Sandbox con gVisor, Keycloak, SPIRE, OPA, OpenTofu.
- **4:** defensa tipo CaMeL, GRPO con verifiers, AP2, NATS.

Calidad: pytest, Hypothesis, testcontainers, ruff y pyright en modo estricto. No adelantes piezas de una etapa posterior. Fija versiones exactas; nunca `latest`.

Antes de usar MCP, OpenTelemetry para IA, Agent Sandbox o AP2, lee su documentación actual. Cambian rápido y lo que recuerdas puede estar anticuado: MCP, por ejemplo, ya no tiene `initialize` ni sesiones.

## Estructura

```text
services/edge, services/bank, services/social    los productos; pay y payroll llegan en la etapa 4
engine/         reloj, planificador, agentes, verdad
llm_gateway/    proveedores, grabación, tope de gasto
blue/  score/   defensor (etapa 2) y marcador
libs/common/    clock, ids, errores, telemetría
scenarios/      E1 a E6: objetivo, límites y comprobación
infra/          compose, redes, colector, paneles
docs/           arquitectura.md, mapa.md, etapas/, adr/
```

En cada servicio: `domain/` sin FastAPI ni SQLAlchemy, `adapters/`, `api/`, `mcp/` y `tests/`. `bank` tiene además `web/`: HTML y JavaScript sin framework.

`bank` parte de [secure-banking-core](https://github.com/julenmg/secure-banking-core), también de Julen. Se adaptan la web, las rutas, los permisos por rol y los casos de prueba. El libro contable y las migraciones se rehacen.

## Contratos comunes

- **Hora de negocio.** El motor envía `X-Sim-Time` firmado con HMAC. `edge` verifica la firma y la propaga. Siempre en UTC.
- **Idempotencia.** Toda petición que mueve dinero lleva `Idempotency-Key`, única por cliente. Repetirla devuelve la respuesta original.
- **Trazas.** Un `traceparent` por acción, derivado de la semilla. La verdad guarda a quién pertenece.
- **Errores.** `application/problem+json`, sin detalles internos.
- **Orden.** Las decisiones de un instante se piden en paralelo; las acciones se aplican de una en una por `(sim_time, prioridad, agent_id)`.

```text
accounts   id, owner_id, iban, status, balance_cents
transfers  id, client_id, idempotency_key, from_account, to_account, amount_cents, concept, status, created_at
entries    id, transfer_id, account_id, amount_cents (con signo), created_at
```

`balance_cents` cambia en la misma transacción que los asientos. Bloquea las dos cuentas en orden de `id`. Los saldos iniciales salen de una cuenta `world`, la única que puede quedar en negativo.

## Trampas conocidas

- **Saldo leído antes del bloqueo.** Si la sesión de SQLAlchemy ya cargó la cuenta, `with_for_update()` bloquea la fila pero no refresca el objeto, y el mismo dinero se gasta varias veces. Usa `populate_existing` y prueba la concurrencia con las lecturas hechas antes de soltar el bloqueo.
- **SQLite no vale para probar.** Ignora los bloqueos y los tipos `enum` de PostgreSQL. Todo lo que toque la base de datos se prueba con testcontainers.
- **Ids en los prompts.** La grabación se busca por la huella de la petición. Un id o una fecha aleatoria en el prompt rompe la repetición: deriva el id del recurso de la `Idempotency-Key`.
- **Redes `internal` de Docker.** No publican puertos. `edge` y Grafana necesitan además una red puente, solo en `127.0.0.1` y sin enmascaramiento IP. Compruébalo con `make check-net`.
- **Motor y servicios no comparten red**, tampoco la de la pasarela: hay una para agentes y otra para servicios.
- **Telemetría del motor.** No va al colector de los servicios: delataría quién ataca.

## Comandos

Los crea la tarea 1. Mantén estos nombres.

```bash
make up / make down        # levanta o para el mundo
make check                 # ruff, pyright y pruebas unitarias, en menos de un minuto; lo ejecuta el hook Stop
make test                  # todo, con las de integración; lo ejecuta la CI
make sim SEED=1 DAYS=7 PROFILE=hardened
make replay RUN=<id>       # repite una partida grabada, sin clave
make check-ledger          # asientos y saldos
make check-net             # solo llm_gateway sale a internet
make gate-1                # puerta de la etapa 1
```

## Etapa 1: tareas

Una tarea está hecha cuando su criterio es una prueba que pasa en CI.

- [x] **0. (Julen)** Descargar el documento de arquitectura en Markdown a `docs/arquitectura.md` y proteger `main` en GitHub. En un repositorio privado hace falta un plan de pago; si no, queda solo la regla `deny`.
- [x] **1. Arnés.** Workspaces, `make check`, `make test`, CI, plantilla de PR con la nota y `.claude/settings.json`: `deny` para `.env` y para subir a `main`, y un hook `Stop` con `make check`. *Hecha si* CI pasa en un clon limpio y el hook devuelve el trabajo con un error de tipos puesto a propósito.
- [x] **2. `libs/common`.** `Clock`, ids derivados de la semilla, errores y telemetría. *Hecha si* ruff rechaza un `datetime.now()`.
- [ ] **3. Libro contable.** Dominio, base de datos y migraciones, sin HTTP. El dinero inicial entra desde la cuenta `world`. *Hecha si* las migraciones arrancan en un PostgreSQL vacío y Hypothesis no encuentra descuadres con transferencias concurrentes, repetidas y sin saldo.
- [ ] **4. API de `bank` y `edge`.** Login sencillo con tokens firmados, roles de cliente y empleado, sesiones, límites y `X-Sim-Time`. *Hecha si* un cliente recibe 404 al pedir una cuenta ajena y una sesión caduca al avanzar el reloj simulado.
- [ ] **5. Web del banco.** Parte de la demo de `secure-banking-core` y entra por `edge`. *Hecha si* una prueba con navegador inicia sesión, hace una transferencia y la ve en los movimientos.
- [ ] **6. Servidor MCP de `bank`** detrás de `edge`. *Hecha si* un cliente MCP estándar lista y usa las herramientas con el token de un ciudadano.
- [ ] **7. `llm_gateway` y motor mínimo.** Cola de eventos, orden fijo y semilla; las pruebas usan un proveedor falso. *Hecha si* una llamada grabada se repite sin red, una partida se corta al llegar al tope y dos ejecuciones grabadas dan el mismo hash final.
- [ ] **8. Primer hito: un ciudadano usa el banco.** Un agente con LLM inicia sesión, mira su saldo y paga a otro. Antes de empezar, pide a Julen modelo, clave y tope de gasto. *Hecha si* la partida grabada se repite sin clave y el pago se ve en la web del banco.
- [ ] **9. `social` y 10 ciudadanos.** API y servidor MCP de mensajería. *Hecha si* un cliente recibe 404 al pedir un mensaje ajeno y una semana con 10 ciudadanos se repite con el mismo hash.
- [ ] **10. Sonda y asistente del banco.** Primero la sonda, en `spikes/`: un asistente con un banco falso en memoria lee un mensaje envenenado. Llama a los modelos por `llm_gateway` y se borra al cerrar la tarea. Antes de empezar, pide a Julen los dos modelos y el tope. *Hecha si* hay una tabla con el éxito de 20 intentos en cada modelo, y el asistente real prepara una transferencia que no se ejecuta sin la confirmación del cliente. Si ningún modelo cae, para y pregunta.
- [ ] **11. Verdad, marcador, E6 y E5.** Atacante guionizado. *Hecha si* el marcador informa de éxito y pérdida en los dos perfiles.
- [ ] **12. Observabilidad y puerta.** `make gate-1` repite sin clave una semana grabada, dos veces. *Hecha si* una prueba encuentra en Tempo la traza completa, del mensaje al asiento, con la llamada al modelo dentro; el hash coincide, el libro cuadra, `make check-net` pasa, y E6 funciona en `vulnerable` y falla en `hardened`.

## Límites

- Código, commits y README público en inglés. Este archivo, `docs/` y las notas de los cambios, en español.
- Datos siempre inventados. Claves solo en `.env`, fuera de git.
- El perfil `vulnerable` no sale del portátil.
- Los escenarios se escriben contra este mundo. No guardes exploits para software de terceros.
- Las decisiones difíciles de revertir van en `docs/adr/`, en menos de una página.
- El proceso de verificación de tu trabajo se diseñará más adelante. No lo adelantes.
