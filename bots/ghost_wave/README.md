# GlobinSlayer

Bot de Highrise para el evento invernal: los participantes entran a las salas para construir un muñeco de nieve y defenderlo de los duendes.

## Configuración del evento

- El intervalo es **global** y se comparte entre todas las salas.
- El valor inicial es **75 minutos**.
- El propietario o un administrador puede cambiarlo con `!ghost intervalo <minutos>`.
- Consultar el intervalo actual: `!ghost intervalo`.
- El cambio se guarda en el archivo de datos y permanece después de reiniciar el bot.
- Al cambiarlo, se recalculan los próximos eventos de las salas activas. Las salas que estén esperando confirmar la hora real aplicarán el nuevo intervalo después de la confirmación.
- Las salas ya no guardan intervalos individuales.

## Comandos del evento

- `!s <sala>` — Envía a los suscriptores el aviso para entrar a la sala, construir el muñeco de nieve y defenderlo de los duendes; también envía la invitación de Highrise.
- `!ghost salas` — Muestra las salas configuradas y el intervalo global.
- `!ghost iniciar <sala> HH:MM` — Inicia el horario de una sala tomando como referencia la última activación real.
- `!ghost hora <sala> HH:MM` — Registra la hora real del evento cuando el bot la solicita.
- `!ghost parar <sala>` — Detiene el horario de una sala.
- `!ghost reanudar` — Detiene todos los horarios para que puedan configurarse nuevamente.
- `!ghost intervalo` — Consulta el intervalo global actual.
- `!ghost intervalo 45` — Ejemplo: cambia el intervalo global a 45 minutos para todas las salas.

## Administración de salas

- `!ghost sala agregar <nombre> <link>` — Agrega una sala.
- `!ghost sala editar <nombre> <link>` — Actualiza el enlace sin perder su horario.
- `!ghost sala borrar <nombre>` — Elimina una sala; si está activa, primero hay que detenerla.
- `!ghost sala principal <nombre>` — Marca una sala principal informativa.

## Accesos y mensajes

- `!ghost permisos` — Muestra propietario, administradores y suscriptores.
- `!ghost usuarios` — Alias de permisos.
- `!ghost admin @usuario` — Da permiso de configuración.
- `!ghost radmin @usuario` — Quita permiso de configuración.
- `!ghost suscribir @usuario` — Autoriza avisos por buzón.
- `!ghost quitar-suscripcion @usuario` — Quita avisos.
- `!m <mensaje>` y `!mp <mensaje>` — Envían mensajes a los suscriptores.
- `!ghost ayuda` — Muestra la ayuda del bot.

Solo el propietario administra los permisos. Los administradores pueden gestionar salas, horarios e invitaciones.

## Compatibilidad de datos

La actualización conserva las salas, enlaces, horarios, estados, propietario, administradores, suscriptores, conversaciones y nombres guardados. Los intervalos individuales antiguos dejan de aplicarse: se usa el intervalo global guardado, si existe, o el valor inicial de 75 minutos.

> El nombre visible del perfil del bot en Highrise se cambia desde la configuración de la cuenta del bot; el código actualiza los mensajes y textos que muestra, pero no puede renombrar el perfil de Highrise por sí solo.
## Pruebas

Desde la raíz del repositorio, ejecuta `pytest -q` para correr las pruebas automatizadas.
