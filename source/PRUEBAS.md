# Pruebas del motor en Scarab

## 1.0.1 · Imágenes de consola

Mismo motor (`52ea8861…`), vigilante, actualizador y adaptador que 1.0.0; el servicio sólo cambia el resumen del inventario que sella. El tema trae imágenes de consola para 32 sistemas en `art/hardware`, abajo a la derecha de cada tarjeta de consola, como en la consola de referencia: dibujos de NSO Menu Interpreted (CC BY-NC-SA 2.0), casi todos recortados por `hardware.py` de los iconos de Szymon Kulak (crédito y aviso MIT en `art/hardware/README.md`). Dreamcast sale del dibujo de NSO y Cave Story no lleva imagen, porque los de Kulak no proceden de ese tema. Una imagen propia en `/userdata/decorations/canica/hardware/` sigue teniendo preferencia.

## 1.0.0 · Primera versión pública

Mismo motor (`52ea8861…`), servicio, vigilante, actualizador y adaptador que RC44. Cambian el número de versión, que se ve en Inicio, en START → Canica y en los avisos de actualización («Canica 1.0.0»), y las guías. Los actualizadores desde RC36 aceptan esa etiqueta: comparan la serie del canal, no el nombre. La prueba en Linux ARM64 ya no supone que la etiqueta empieza por «RC»: compara la del kit instalado.

## RC44 · Canica, el menú en cada encendido, y comprobaciones más cortas

Ejecutable nuevo (parche 0140), servicio y vigilante nuevos; mismo adaptador que RC43.

**Al encender.** KNULLI arranca su menú antes que los servicios de usuario. En el primer `start` tras encender (sin `/var/run/canica/powered-on`), en cuanto Canica está en su sitio, el servicio detiene ese menú con SIGTERM si:
- todavía carga (su API rechaza conexiones);
- no hay un juego en marcha (un proceso `emulatorlaunche`);
- el bucle de KNULLI existe, para que lo vuelva a abrir, ya como Canica.

Con un juego reservado por la reanudación rápida (`global.bootgame.path` con su archivo), el menú lo lanza antes de abrir su ventana. Entonces el servicio espera además a que el menú tenga abierta la pantalla (`/dev/fb0` o `/dev/disp`). Antes de la señal lo vuelve a comprobar todo con el candado tomado. Los inicios posteriores (el reinicio del actualizador, activar Canica en Servicios) sólo piden salir a un menú de fábrica ocioso, como en RC43. El servicio no cambia ningún ajuste de KNULLI: sin él, la consola enciende con el menú de KNULLI.

**Comprobaciones más cortas.** El servicio lee el kit completo sólo cuando cambió algo: guarda una firma del índice y de tamaño, fechas de modificación y de cambio, inodo y dispositivo de cada archivo listado. Una escritura con las fechas repuestas cambia la fecha de cambio del inodo, así que se lee completo. El motor, el lanzador, el vigilante y el manifiesto que se copian a `/var/run/canica` se comprueban en cada arranque contra el índice. El frontend de fábrica se lee completo sólo cuando cambia su identidad (dispositivo, inodo, tamaño y fechas). El logo de arranque se escribe al final del arranque del servicio.

**Motor.** Los nombres de MAME se cargan en un hilo mientras se crean la ventana y las vistas, y se esperan justo antes de leer los juegos. Sin hilo disponible se cargan como antes. La única salida entre el hilo y la espera (si la ventana no se crea) también lo espera. Las cachés que comparte (rutas de recursos, archivos) tienen candado, y los nombres sólo se leen después de esperarlo. Las marcas de arranque van a `/var/run/canica-launch-timing.log` sólo si ese archivo existe.

**Vigilante.** No cuenta el tiempo mientras corre un juego (un proceso `emulatorlaunche`). El menú abre el juego reservado antes de su API, por ejemplo tras `knulli-es-swissknife --restart`.

**Revisión.** Dos revisores independientes, en una ronda.
- El de dominio dijo «publicar tras corregir».
- El adversario dijo «no publicar así». La versión revisada preparaba el siguiente encendido al apagar (`system.es.atstartup=0`). Una consola cuyo servicio no llegara a correr (borrado desde un PC, una actualización de KNULLI) encendería sin menú.

Medido en la consola, detener el menú de fábrica mientras carga deja Canica listo al mismo tiempo (23,7 s) que el encendido preparado. Por eso se quitó el encendido preparado entero, y con él varias piezas: el plazo de 30 s, el arranque del menú por el servicio y las dos escrituras de `knulli.conf` por encendido. Se corrigió además:
- con un juego reservado, la señal sólo después de la ventana del menú, para no perder la reanudación;
- la comprobación repetida con el candado tomado;
- los avisos del lector de ajustes, leídos aparte de su valor (este firmware no imprime ninguno al leer una clave);
- el tiempo de un juego, que el vigilante ya no cuenta;
- la firma con fecha de cambio y dispositivo;
- las copias a `/var/run` comprobadas contra el índice;
- el hilo de MAME con reserva.

Descartados:
- Que un juego del lanzador precalentado cuente para el vigilante: los juegos que lanza conservan el nombre `emulatorlaunche`.
- Que el hilo de MAME pueda salir sin esperarse o competir por una caché (véase **Motor**).

Residual: si el menú de fábrica termina de cargar antes de que Canica esté en su sitio, se le pide salir cuando está ocioso y se ve un momento, como en RC43. No ocurrió en la consola: tarda más de 8 s en abrir su ventana, y al servicio le bastan de 3 a 4 s.

**Comprobado fuera de la consola.** `probar-servicio.sh` cubre:
- al encender, el menú de fábrica detenido mientras carga, con la pantalla abierta o todavía sin ella;
- con un juego reservado, el menú respetado hasta que abre su ventana; un reservado sin archivo no cuenta;
- un juego reanudado respetado hasta que termina;
- los inicios posteriores, que no detienen un menú que carga;
- el menú de fábrica cuando Canica no puede activarse o su kit está retenido;
- ningún ajuste de KNULLI cambiado al apagar ni con `knulli-services restart` y `stop`, y ningún menú arrancado por el servicio;
- el logo de KNULLI devuelto al apagar Canica con `system.services` vacío o ausente, y no con una línea mal formada en los ajustes;
- la firma ante una escritura con fechas repuestas, un lanzador modificado con firma falsificada y un frontend de fábrica cambiado.

No cubre la comprobación repetida con el candado tomado: no se puede intercalar sin un gancho de prueba en el servicio. El vigilante suma una prueba (21, en un contenedor Linux): un juego de 4 s con plazo de 2 s no cuenta.

**En la consola**, con el servicio final sobre el kit RC43 (su motor), medido desde el kernel:
- Reinicio limpio:
  - KNULLI abrió su menú a los 12,2 s.
  - El servicio colocó Canica a los 15,7 s y detuvo el menú de fábrica antes de que leyera los sistemas (su registro quedó vacío).
  - El bucle abrió Canica a los 18,1 s, que respondió a los 23,75 s.
  - Un solo bucle, un solo menú y `knulli.conf` sin `system.es.atstartup`.
- Reinicio forzado (`reboot -f`, como el botón de reinicio): igual; Canica respondió a los 23,87 s y el registro del menú de fábrica quedó vacío.
- Una versión intermedia que esperaba siempre a la pantalla tardó 28,9 s. El menú de fábrica abre su ventana unos 8 s después de arrancar (antes carga los nombres de MAME), y para entonces ya leía los sistemas. Eso confirma la señal que se usa con un juego reservado: antes de su ventana, el menú no tiene abierta la pantalla.
- Con el menú abierto no hay ningún proceso `emulatorlaunche`: el lanzador precalentado corre como `canica-warm`.
- RC43, en la misma consola, respondió a los 22,8 s y a los 29,0 s en dos encendidos.
- La reanudación rápida al encender se probó en el contenedor, no en la consola.

La consola quedó con el servicio de RC43 (`26725279…`) y sin `system.es.atstartup`.

## RC43 · Logo de arranque y pantalla al abrir un juego

Ejecutable nuevo (parches 0137 a 0139) y adaptador nuevo.

**Logo.** El servicio escribe en `/boot/bootlogo.bmp` el logo de Canica en la variante del menú, con «FORK · KNULLI SCARAB»: un BMP de 640×480 y 32 bits con la misma cabecera que el de KNULLI. Sólo lo escribe desde un kit ya verificado, nunca cuando el actualizador reinicia el servicio y nunca con menos de 20 % de batería sin cargador. Si el tamaño coincide, lo sobrescribe en el sitio con fsync, sin cambiar la tabla de la FAT; si no, copia y renombra. Antes guarda el que encuentre (el de KNULLI o el que traiga una actualización) en `system/canica-boot/knulli.bmp`. Lo devuelve sólo cuando Canica se apaga en Servicios (KNULLI hace `disable` y luego `stop`), no en cada apagado, aunque KNULLI llama `stop` en cada servicio activo al apagarse. `/boot` vuelve a sólo lectura. La pantalla de carga (`splash.xml`, una vista por variante) repite esa imagen con la barra.

**Al abrir un juego** (`gamesplash.xml`) se ve la captura de su ficha a su tamaño. Si es mayor que la pantalla, sale a la mitad exacta (o a un tercio), promediada al cargar. Si cabe en 600×318 va enmarcada; si no, centrada con una sombra al pie. Debajo van el nombre, el sistema y la barra. El motor muestra esa pantalla al momento y en las dos páginas de la pantalla, también con la ventana oculta para el juego, y la cierra antes de soltar la pantalla. Sus fuentes e imágenes, compartidas con el menú, siguen en la lista de recarga. El lanzador llena la barra en cuatro pasos (20, 45, 70 y 90 %) en la página visible y repone la pantalla después de que configgen la borra al fijar el modo de vídeo. Sólo dibuja con el motor de Canica y su tema.

**Al encender**, KNULLI arranca primero el menú de fábrica. En los dos primeros minutos el servicio lo detiene, en vez de esperar a que cargue completo, sólo si su API todavía rechaza conexiones, no hay un juego reservado por el «Reanudar rápido» (`global.bootgame.path`), no ha lanzado nada y el bucle de KNULLI sigue activo.

**Arreglo de un fallo desde RC41.** `knulli-es-swissknife --emukill`, con el que el vigía guarda y apaga, sólo termina los hijos del `emulatorlauncher` más reciente. El juego del lanzador precalentado no lo era, así que no se cerraba. Ahora el cliente deja un suplente (`sleep`) como hijo; si `emukill` lo termina, el lanzador manda SIGTERM a lo que lanzó el juego, del más profundo al más alto, y el lanzamiento sigue con sus scripts de cierre.

**Revisión.** Dos revisores independientes, en una ronda, dijeron «publicar tras corregir». Se corrigieron sus hallazgos altos y medios: el logo devuelto en cada apagado, el juego del «Reanudar rápido» detenido al encender, la escritura en `/boot` (en el sitio, con batería, sólo desde el kit verificado), el menú de fábrica detenido sólo si rechaza conexiones, los recursos de la pantalla de juego y el modo actual de la pantalla para la barra.

**Comprobado fuera de la consola.** `validate.py` revisa por variante la pantalla de carga y la de abrir un juego. `probar-servicio.sh` cubre:
- el menú de fábrica detenido al encender, y no detenido con un juego reservado;
- el logo: se pone, sigue la variante, se queda al apagar y con el actualizador, no se escribe con batería baja ni en el reinicio del actualizador, guarda el de una actualización de KNULLI y vuelve al apagar Canica, sin copias a medias.

Actualizador 31, vigía 11, instalador 16, adaptador 35 (ocho de la barra y de `emukill`). Tema, kit y fuentes se reproducen byte a byte desde el ZIP de fuentes.

**En la consola**, con vista previa en tmpfs (retirada después):
- La pantalla de carga en Iris coincide con el mockup.
- Al abrir Pokémon Yellow, su captura de 160×144 aparece enmarcada con el nombre, «Game Boy Color» y la barra; los colores medidos van de `ffe7b7` a `cfcbff`.
- Una captura con filtro de 534×480 sale idéntica píxel a píxel a su archivo. Una de 1024×896 (EarthBound) sale a 512×448, igual a su reducción 2:1 promediada.
- Tras abrir y cerrar dos juegos, el menú queda idéntico salvo el reloj.
- `--emukill` cerró un juego precalentado: RetroArch guardó su `.srm` y el menú volvió.
- Con el servicio nuevo (contra el inventario de RC42), al encender cargando se escribió el logo de Canica y se guardó el de KNULLI. Tras otro apagado y encendido, el logo seguía sin reescribirse. Al apagar Canica en Servicios volvió el de KNULLI, con `/boot` en sólo lectura.
- Arranque medido desde el kernel: antes, el menú de Canica empezaba a los 25,2 s y respondía a los 27,7 s; ahora empieza a los 17,9 s y responde a los 22,8 s.
- La pantalla del cargador de arranque no se puede capturar desde el sistema.

La consola quedó en RC42.

## RC42 · Canica en inglés

Ejecutable nuevo (parche 0136); mismo adaptador que RC41.2. Canica habla el idioma de la consola: español si `system.language` es `es` o `es_*`, inglés con cualquier otro. El tema lleva sus textos en `strings.py` y los aplica con bloques `<variables>` en inglés y en español (`lang="es"`); las posiciones que dependen del ancho de una palabra (título de la pestaña, pistas de L1/R1, botones) se calculan para cada idioma, y los logotipos con palabras tienen versión inglesa en `art/logos/` y la española en `art/logos/es/`. El motor, el actualizador (avisos, terminal, `detail_en` para START → Canica y la nota `note_en` del manifiesto), el vigía, el servicio, el aviso del vigilante y el instalador eligen igual.

Comprobado fuera de la consola: el tema resuelto en español es idéntico al de RC41.3 salvo un candidato `logos/es/` en cuatro rutas de logotipo, con los logotipos españoles byte a byte iguales; `validate.py` revisa las 32 configuraciones en los dos idiomas y falla si queda español en inglés. Pruebas: actualizador 31 y vigía 11 (cinco de ellas en inglés), instalador 16 (dos en inglés) y adaptador de partidas 27.

En la consola, con tema y motor en tmpfs: en español, Inicio, Extras, Portátiles, la lista de Game Boy, Partidas, Buscar, START → Canica, Actividad y Continuar coinciden píxel a píxel con RC41.3 salvo la hora, la etiqueta de versión, vídeos, textos que se desplazan y el suavizado de letras acentuadas. En inglés (`en_US`), las mismas pantallas más las opciones del tema, Herramientas, Emuladores, Capturas, SUGGESTION con «Play», el aviso «Canica is up to date», la terminal de progreso y la pregunta «LATER / UPDATE NOW» con su nota, sin cortes ni solapes (recortes al doble). La consola quedó en `es_MX` con RC41.3.

## RC41.3 · Los vídeos de Game Boy, en verde también en las tarjetas

Mismo ejecutable y mismo adaptador que RC41.2. En la vista de consolas, la columna de detalles ya mostraba la captura y el vídeo de un juego de Game Boy desaturados y teñidos de verde (`C9E23C`), y los de WonderSwan en tono crema (`F2EAD8`). En la lista de juegos de esas consolas, el vídeo de la tarjeta se reproducía en gris. Ahora la tarjeta usa el mismo tinte (`SCREEN_TINT` en `layout.py`, con `if="{system.theme} == …"` en `gridtile.video`). Las colecciones (Últimos jugados, Todos los juegos…) mezclan consolas y siguen mostrando el vídeo tal cual. Revisado en la consola: Balloon Kid se reproduce en verde en su tarjeta.

## RC41.2 · Salir con el atajo no es un error

Mismo ejecutable que RC41. El atajo de salida de eduke32, GZDoom, Flycast, PPSSPP y otros emuladores independientes los cierra con `killall` (señal 9 o 15); configgen devolvía ese −9 y el menú mostraba «ERROR DESCONOCIDO : 247» (igual en el lanzador de fábrica). El adaptador cuenta ahora esas dos señales como una salida normal; un fallo real (otra señal o código) conserva su aviso. Probado en la consola con Duke Nukem 3D: FN + START, «Emulator ended by signal 9 (its exit hotkey): a normal exit», configgen sale con 0 y el menú vuelve sin aviso.

## RC41.1 · El lanzador precalentado no parece un juego

Mismo ejecutable que RC41. El lanzador precalentado de RC41, arrancado por el menú, se llamaba `emulatorlaunche` y llevaba `emulatorlauncher` en su línea de órdenes, como un juego en curso. Las comprobaciones de la consola lo tomaban por un juego abierto todo el tiempo: el actualizador no habría vuelto a instalar nada, y la copia de la tarjeta, la sincronización periódica y el aligerado de vídeos esperaban sin fin. Ahora se vuelve a ejecutar como `canica-warm` (un enlace al adaptador en `/var/run/canica`); sólo los juegos que lanza conservan el nombre del lanzador. Probado en la consola con una copia aislada: ninguna comprobación lo ve. RC41 no llegó a instalarse en ninguna consola.

## RC41 · Abrir y cerrar juegos más rápido

Ejecutable nuevo (parche 0135) y adaptador de partidas nuevo. El menú arranca el lanzador mientras suelta la pantalla y el sonido, y el lanzador espera a que termine antes de abrir el emulador. El adaptador se queda precalentado: configgen queda cargado y cada juego corre en una copia de ese proceso, con los cinco archivos que configgen lee ya analizados mientras no cambien. Sin él, el juego arranca como antes y deja uno listo. Los scripts del juego corren a la vez, evmapy arranca junto con el emulador y desaparece la espera fija de medio segundo. El menú vuelve en cuanto el emulador termina, mientras siguen los scripts de salida, y sus fuentes se recargan de una sola vez (de 0,5–0,7 s a menos de 0,01 s). Los juegos sin estados guardados también pasan por el adaptador, sin la reanudación. Medido en la consola con Metroid: Zero Mission por FN + START, tres pruebas espaciadas 60 s: abrir tarda 2,73–2,90 s de la pulsación a la imagen (antes 6,1 s) y cerrar 1,63–1,69 s hasta ver el menú (antes 2,5 s). Lo que queda es sobre todo RetroArch: 1,2–1,4 s hasta su primera imagen y ~0,7 s en cerrar.

Las tarjetas de consola oscurecen la captura de juego que llevan detrás (50 % del color de fondo en Iris, 35 % en Ámbar, que ya tiene su velo), así que el logotipo y la consola se leen sobre cualquier captura; las tarjetas sin captura y las de Extras no cambian. Revisado en la consola en las siete pestañas, con recortes al doble antes y después.

## RC40 · Tarjetas de consola sin franjas, L2/R2 en las vistas previas y FN + START

El ejecutable es nuevo (parche 0134). En una tarjeta enfocada cuyo panel recorre varias vistas previas, L2 y R2 muestran la anterior o la siguiente al momento; donde no las hay siguen pasando filas de tarjetas. El atajo para continuar el último juego pasa de FN + A a FN + START (la insignia de la barra superior lo dice). Los fondos de las tarjetas de consola (`card_screens.py`) ya no dejan una franja: la captura, a la proporción de su consola, cubre toda la tarjeta y se recorta al centro. En la consola, con una vista previa: las siete pestañas sin franjas (16 BITS y Portátiles revisadas al doble); en Nintendo, R2, R2 y L2 llevan el panel de Adventure Island 3 a The Punisher, Bomberman y de vuelta a The Punisher; la barra dice «FN + START ▶ Gunpey · WonderSwan». FN + START no se probó lanzando un juego para no tocar partidas ni el historial de RomM. 27 pruebas del actualizador y 10 del vigía.

## RC39 · Un «sí» que espera a poder instalarse

Mismo ejecutable que RC38. Si el dueño elige «Actualizar ahora» y algo lo impide (batería baja, un juego abierto, la pantalla apagada u otra actualización), el actualizador guarda esa respuesta: avisa una vez cuándo seguirá («Se instalará al conectar el cargador»), lo muestra en START → Canica, revisa sólo esa condición cada dos minutos sin descargar nada ni volver a preguntar, e instala en cuanto puede. «Más tarde» o una versión más nueva descartan esa respuesta. La fila que el menú añade al responder dice «inicio · arrancando el actualizador»: «actualizador» ocupaba toda la columna de 12 letras y se leía pegado al valor. Pruebas: 27 del actualizador (tres nuevas: el «sí» guardado hasta el cargador, «más tarde» y una versión nueva lo descartan, ninguna etiqueta llena su columna) y 10 del vigía.

## RC38 · Continuar en orden y con su rótulo

El ejecutable es nuevo (parche 0133): la colección «continue» se ordena antes de recortarse a quince, así que guarda los quince juegos jugados más recientes, y su vista previa recorre el historial del más reciente al más antiguo, como Últimos jugados; en RC37 podía guardar quince juegos jugados cualesquiera y mostraba uno al azar. Extras → Continuar lleva el rótulo «PARTIDAS POR CONTINUAR», dibujado como los otros rótulos en español. La pantalla de actualización corta la nota a 46 letras, lo que cabe entre su sangría y la columna «ok»; con RC37 una nota de 51 letras se salía del recuadro. Los bucles del actualizador y del vigía trabajan desde `/`. En la consola, con una vista previa sobre RC37 instalada por su propio actualizador: Continuar muestra el rótulo nuevo y Link’s Awakening («Hoy · 20:54»), el mismo juego que Últimos jugados; A abre el selector, R1 pasa al siguiente juego y B vuelve. Pruebas: 24 del actualizador (una nueva para la nota larga) y 10 del vigía.

## RC37 · El selector con la columna de la lista de juegos y en Extras

El ejecutable es nuevo (parche 0132): el selector toma la vista «switcher» del tema y enlaza sus elementos al juego mostrado, como la lista de juegos enlaza los suyos; el tema le da la misma columna que la lista, sin los gatillos que cambian de consola, con L1 y R1 bajo la captura. Una colección automática nueva, «continue», abre el selector desde Extras → Continuar. La vista de la lista de juegos del tema es idéntica a la de RC36. En la consola, con una vista previa: Extras muestra «Continuar» primero, A abre el selector y B vuelve; FN + SELECT sigue igual.

## RC36 · Selector, actividad, batería y actualizaciones para todos

El ejecutable es nuevo (parches 0129 a 0131). FN + SELECT abre el selector de juegos, que dibuja el tema; START → Canica tiene «Continuar un juego», «Actividad» y, con el actualizador del kit, la versión y las actualizaciones; una actualización se muestra como una terminal (`POST /job-console`) y pregunta «Más tarde / Actualizar ahora». El tiempo de juego cuenta sólo con la consola despierta. El kit añade `updater.py` (preguntar, automáticas o desactivadas; firma con las llaves del kit) y `guard.py` (FN + SELECT dentro de un juego; guardar y apagar con la batería agotada), que el servicio arranca antes de sus comprobaciones.

Pruebas: actualizador 23, vigía 10, instalador 14 y adaptador 7, fuera de la consola; ensayo del servicio y ensayo de una actualización completa en el entorno ARM64 de la imagen de fábrica (el actualizador de un kit instala el siguiente con su instalador real). En la consola, con una vista previa sin instalar (24 nov): FN + SELECT dentro de un juego de Game Boy cerró el juego, RetroArch escribió su partida automática con su captura, el archivo de la partida del juego no cambió y el menú abrió el selector con ese juego.

## RC35 · El progreso como aviso del tema

El panel de RC34 usaba la caja de descargas del menú, que con este tema queda sin fondo, estrecha y sobre la cabecera. El ejecutable nuevo muestra el progreso de un trabajo externo como un aviso del tema que se queda en pantalla: título, detalle y barra (`POST /progress-notice`). El lanzador, el vigilante y el servicio son los mismos; el ensayo del servicio en Linux ARM64 se repitió con este ejecutable.

## RC34 · Panel de progreso

El ejecutable es nuevo: añade al menú una entrada (`POST /progress`) con la que un trabajo externo abre, actualiza y cierra el panel de progreso del propio menú. El instalador y el generador de tarjetas dicen por dónde van, y el actualizador del kit lo muestra en un solo panel en vez de avisos repetidos. El lanzador, el vigilante y el servicio son los mismos; el ensayo del servicio en Linux ARM64 se repitió con este ejecutable.

## RC33 · Sugerencias fijas por día y versión a la vista

El ejecutable es nuevo: se compiló desde estas fuentes con el cambio 0126, que da a cada estante su propia secuencia según la fecha local. «Todos los juegos», «Sugerencias del chef» y las sugerencias de cada consola salen en el mismo orden cada vez que arranca el menú ese día, y cambian al día siguiente. El Inicio muestra la versión del kit bajo la lista de la biblioteca. El lanzador, el vigilante y el servicio son los mismos; el ensayo del servicio en Linux ARM64 se repitió con este ejecutable.

## RC32 · Logos de consola

El tema lleva los logos de consola de Art Book Next (CC BY-NC-SA 2.0) en `art/logos` y los usa cuando no hay un PNG propio en la carpeta de decoraciones. Comparada con RC31, cambian `theme.xml`, la guía, los avisos y el inventario que sella el servicio; el ejecutable, el lanzador y el vigilante son los mismos.

## RC31 · Esquinas de la tarjeta enfocada

En la tarjeta enfocada, el vídeo y la captura que lo precede se recortan con el mismo radio que la imagen. En Iris, el aro de selección llega al borde de la tarjeta y cubre ese recorte. Comparada con RC30.1, cambian `theme.xml`, `art/iris/focus.png`, la guía y el inventario que sella el servicio; el ejecutable, el lanzador y el vigilante son los mismos.

## RC30.1 · Licencias

Comparada con RC30, conserva el ejecutable, el lanzador, el vigilante y todos los recursos visuales y de navegación del tema. Cambian los avisos, la guía del tema y el inventario que sella el servicio, y se añaden los textos de CC BY-SA 4.0 y MIT. Las pruebas en consola de las secciones siguientes corresponden a las candidatas que nombran.

## RC29.1 · Canica con los forks

La galería pública muestra el framebuffer físico de la RG35XX H en Iris y Ámbar. La comprobación de partidas usa Adventure Island III con el núcleo FCEUmm y copias aisladas de las ranuras de la tarjeta. El arranque desde una microSD limpia sigue pendiente. [Grabaciones y controles](https://github.com/eduarbo/canica/blob/main/docs/canica-en-accion.md)

## RC28 · Prueba histórica del tema compatible

En una RG35XX H con Scarab del 11 de mayo de 2026 se verificó la huella del EmulationStation de fábrica y la selección de Canica Ámbar. El menú mostró 617 juegos en Arcade y 313 en Arcade TATE. La cuadrícula de consolas recuperó los fondos a partir del catálogo y de las ilustraciones locales. Las tarjetas con vídeo atenúan las insignias desde que reciben el foco. El frontend ampliado añade los eventos de reproducción y la búsqueda por palabras.

Las capturas públicas de ambas rutas usan ilustraciones de muestra renderizadas a 640 × 480 en ARM64 de escritorio. También se probó el tema de formato 3 en el EmulationStation original de Aloshi, revisión `9cc42ad`. El arranque del paquete ampliado desde una microSD física limpia sigue pendiente.

## Historial de pruebas anteriores

La revisión RC27.1 aclara la compatibilidad. Comparada con RC27, conserva el ejecutable, el servicio, el tema visual y sus controles. Las pruebas de RC27 que siguen corresponden al paquete con frontend modificado.

## Compatibilidad con versiones oficiales

Se extrajo `/usr/bin/emulationstation` de la imagen oficial Scarab 20260511 de la RG35XX-H y se comparó con el binario incluido en Canica. Para cada fila se verificó que la clave está en el XML del tema, que el código C++ de Canica la consulta y que la clave está en el ejecutable de Canica y ausente del de fábrica. Es una comparación de implementación. La prueba gráfica de RC27 corresponde al frontend modificado.

| Función de Canica | Clave que lee el frontend modificado |
| --- | --- |
| X abre Partidas | `esGameListXAction` |
| Tarjetas para completar palabras | `esWordComplete` |
| Avance de las vistas previas de consolas y colecciones | `esRotateConsolePreview`, `esRotateCollectionPreview` |
| Fundido al abrir el juego | `esGameLaunchTransition` |

El Scarab oficial sí ofrece búsqueda por texto. Su implementación invoca el teclado de filtro y carece de las tarjetas de palabras de Canica. [Código del filtro de Scarab](https://github.com/knulli-cfw/batocera-emulationstation/blob/4041b56a714265de81de8165b34fbd10f313a891/es-app/src/views/gamelist/ISimpleGameListView.cpp#L457) · [Versión de EmulationStation que fija KNULLI](https://github.com/knulli-cfw/knulli-linux/blob/20260511/package/emulationstation/knulli-emulationstation/knulli-emulationstation.mk)

Las mismas claves también están ausentes del código C/C++ consultado en la rama oficial de [KNULLI](https://github.com/knulli-cfw/batocera-emulationstation/tree/f7c5ae103815761ccd34bc55b021c6e150442c96) y en el [EmulationStation original](https://github.com/Aloshi/EmulationStation/tree/9cc42adff67946175d2b7e25c6ae69cc374e98a0). La compatibilidad se declara por distribución, versión y modelo probados.

## Comprobaciones del paquete combinado

| Superficie | Comprobación |
| --- | --- |
| Consola habitual, RG35XX-H | Las candidatas RC25, RC26 y RC27 comparten el mismo ejecutable ARM64. La navegación, búsqueda por palabras, partidas, reproducción y las variantes se probaron físicamente en RC25. La nueva identidad y el nuevo servicio corresponden a la prueba de laboratorio de RC27. |
| Instalador de RC27 | En un entorno Linux ARM64 aislado con el ejecutable y las herramientas originales de la imagen Scarab 20260511, se copió el ZIP, se descubrió el servicio con KNULLI, se activó dos veces y se ejecutó el binario a través del lanzador. Tras desactivarlo se ejecutó el frontend original y se comprobó su hash. |
| Instalaciones incompatibles | Un archivo omitido, otro modelo, otra versión del firmware y dos servicios de frontend alternativos, activados por separado impidieron el montaje. Con procesos ARM64 reales y respuestas HTTP simuladas se comprobó que la activación pide un reinicio limpio cuando el menú está libre, respeta un juego activo e informa del estado correcto tras desactivar y reactivar el servicio. |
| Interfaz con una biblioteca nueva | El frontend de escritorio compilado desde las mismas fuentes renderizó Iris y Ámbar a 640 × 480. Se abrió la búsqueda y se recorrió la cuadrícula con arte de demostración y sin las decoraciones personales de la consola. |
| Conservación del perfil | En el menú del frontend se cambió de RC25 a un tema de prueba, se duplicó el perfil con el nombre de Canica y se eligió Canica. EmulationStation recuperó Ámbar y la cuadrícula. |
| Decoraciones personales | El frontend dibujó el logo de GBA desde la carpeta histórica. Al agregar la carpeta de Canica, dibujó el logo nuevo en la misma posición. |
| Fuentes | Desde el ZIP de fuentes de Canica se reprodujeron byte por byte el tema, el instalable y el ZIP de fuentes usando el binario cualificado. El frontend ARM64 se recompiló desde estas fuentes en la cualificación de RC26. El instalable RC27 conserva el ejecutable cualificado. El verificador del tema recorrió las 32 combinaciones de ajustes. |

La instalación desde cero en una **microSD física independiente**, el orden de arranque de los servicios después de un apagado y la vuelta al menú original por ese mismo camino quedan pendientes. La prueba del instalador usó el arranque del lanzador con `--help` en el entorno aislado. La prueba gráfica usó Mesa y un framebuffer virtual. Los archivos se distribuyen como candidata.

El servicio se limita a la compilación de firmware cuyo frontend original tiene SHA-256 `d02c1f349952151ba5cd5b67125e848e95279483230d1582203efd44cf37af64`. El material propio usa CC BY-SA 4.0 y MIT; ver `AVISOS.md`.
