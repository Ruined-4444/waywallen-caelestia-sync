# Waywallen–Caelestia Dynamic Sync 0.1.0

**Primera versión publicada del sincronizador para Arch Linux.**

Ruined-Alejandro

## 1. Descripción

Waywallen–Caelestia Dynamic Sync 0.1.0 es una herramienta de sincronización de paletas que funciona como servicio independiente `systemd --user`. Su objetivo es adaptar el esquema de colores dinámicos de Caelestia a la imagen de previsualización del proyecto de Wallpaper Engine que está ejecutando Waywallen.

El servicio inspecciona los procesos de renderizado, identifica los argumentos del proyecto, busca una imagen `preview` y utiliza las funciones Python de Caelestia para generar y aplicar la paleta. Se ejecuta en la sesión del usuario y no modifica los archivos internos de Waywallen, Hyprland ni Caelestia.

Esta entrega constituye la implementación inicial del proyecto. No se carga dentro de Waywallen como plugin nativo.

## 2. Funciones de la versión

La versión 0.1.0 incluye las siguientes funciones:

- Detecta procesos cuyo ejecutable contiene `waywallen-wescene-renderer` o `waywallen-weweb-renderer`.

- Lee la ruta del proyecto mediante el argumento separado `--path VALOR`.

- Acepta como ruta directa una imagen compatible.

- Cuando la ruta corresponde a un proyecto o archivo de proyecto, busca las previsualizaciones en su carpeta.

- Busca, en orden, `preview.gif`, `preview.png`, `preview.jpg`, `preview.jpeg` y `preview.webp`; también realiza una búsqueda sin distinguir mayúsculas y minúsculas.

- Comprueba cambios cada 3 segundos de forma predeterminada. El intervalo se puede modificar con la variable `WWCS_INTERVAL`.

- Si encuentra varias instancias compatibles, selecciona la de PID más alto como aproximación al renderizador iniciado más recientemente.

- Aplica una sola paleta global mediante las funciones Python de Caelestia.

- Ofrece los modos `--once`, `--dry-run` y `--debug` para pruebas y diagnóstico.

## 3. Flujo de funcionamiento

1. El servicio lee las líneas de comandos de los procesos disponibles en `/proc`.

2. Comprueba si el nombre del ejecutable pertenece a los renderizadores admitidos.

3. Localiza el valor situado después de `--path` y resuelve la ruta del proyecto.

4. Busca una previsualización compatible en la ubicación del proyecto.

5. Caelestia analiza la imagen mediante `get_colours_for_wall()`.

6. El objeto `Scheme` guarda los datos y `apply_colours()` aplica los colores a la sesión.

7. El servicio espera el intervalo configurado y repite el proceso para detectar cambios.

## 4. Requisitos

- Arch Linux o una distribución compatible con `pacman` y `systemd`.

- Python instalado en `/usr/bin/python`.

- Waywallen ejecutando uno de los renderizadores reconocidos por esta versión.

- Caelestia instalado para el mismo intérprete Python utilizado por el servicio.

- Esquema `dynamic` disponible en Caelestia.

- Una imagen de previsualización compatible en la carpeta del proyecto, o una ruta `--path` que apunte directamente a una imagen admitida.

Activar el esquema dinámico:

```
caelestia scheme set -n dynamic
```

## 5. Archivos incluidos

- `sync.py`: detector de proyectos y aplicación de paletas.

- `waywallen-caelestia-sync-v2.service`: unidad de usuario de systemd.

- `PKGBUILD`: receta de construcción del paquete para Arch Linux.

- `.SRCINFO`: metadatos del paquete.

- `README.md`: documentación de esta versión.

- `LICENSE`: licencia del proyecto.

El paquete se llama `waywallen-caelestia-sync`. La unidad instalada se llama `waywallen-caelestia-sync-v2.service`; el sufijo `v2` pertenece al nombre de la unidad y no cambia el número de versión del paquete, que es 0.1.0.

## 6. Construcción e instalación en Arch Linux

> **Importante:** `makepkg -si` no se ejecuta desde cualquier carpeta. Debe ejecutarse dentro del directorio que contiene el archivo `PKGBUILD`. Si se ejecuta desde `Descargas`, desde la carpeta del README o desde otra ubicación, aparecerá `ERROR: PKGBUILD no existe`.

### 6.1. Descargar el archivo fuente

Descarga el archivo **`waywallen-caelestia-sync-0.1.0.tar.gz`** y guárdalo en la carpeta de tu preferencia o en Descargas indicada en este ejemplo: `/home/user/Descargas/`

El archivo fuente contiene una carpeta llamada `waywallen-caelestia-sync-0.1.0/`. Dentro de esa carpeta se encuentran `PKGBUILD`, `.SRCINFO`, `sync.py`, la unidad systemd, `README.md` y `LICENSE`.

### 6.2. Extraer el archivo y entrar en la carpeta correcta

En una terminal Fish, ejecuta los comandos uno por uno:

```
cd /home/user/Descargas/
tar -xzf waywallen-caelestia-sync-0.1.0.tar.gz
cd waywallen-caelestia-sync-0.1.0
```

### 6.3. Comprobar que `PKGBUILD` está presente

Ejecuta:

```
pwd
ls -la
```

La lista debe incluir, como mínimo:

```
PKGBUILD
.SRCINFO
sync.py
waywallen-caelestia-sync-v2.service
README.md
LICENSE
```

También puedes comprobarlo directamente en Fish:

```
if test -f PKGBUILD
    echo "PKGBUILD encontrado. Ya puedes construir el paquete."
else
    echo "No estás en la carpeta correcta: aquí no existe PKGBUILD."
end
```

### 6.4. Construir e instalar

**Solo después de confirmar que `PKGBUILD` aparece en `ls -la`, ejecuta:**

```
makepkg -si
```

`makepkg` construye el paquete en el directorio actual y `-s` instala las dependencias necesarias disponibles en los repositorios; `-i` solicita instalar el paquete resultante con pacman. Lee la información que muestra la terminal y confirma la instalación cuando lo solicite.

### 6.5. Activar el servicio por primera vez

Después de instalar el paquete, ejecuta:

```
systemctl --user daemon-reload
systemctl --user enable --now waywallen-caelestia-sync-v2.service
systemctl --user status waywallen-caelestia-sync-v2.service --no-pager -l
```

El último comando debe mostrar `Active: active (running)` si el servicio pudo iniciarse. La detección del fondo requiere que Waywallen tenga activo un renderizador compatible con esta versión.

### 6.6. Si aparece `ERROR: PKGBUILD no existe`

Ese mensaje significa que `makepkg` no encuentra un archivo llamado exactamente `PKGBUILD` en la carpeta actual. No significa necesariamente que el paquete esté dañado.

Comprueba tu ubicación y busca el archivo:

```
pwd
find /home/user/Descargas/ -maxdepth 4 -type f -name PKGBUILD -print
```

El resultado podría ser, por ejemplo:

```
/home/user/Descargas/waywallen-caelestia-sync-0.1.0/PKGBUILD
```

En ese caso, entra en la carpeta que contiene el archivo (sin añadir `/PKGBUILD` al comando `cd`):

```
cd /home/user/Descargas/waywallen-caelestia-sync-0.1.0
ls -la PKGBUILD
makepkg -si
```

Si `find` no devuelve ninguna ruta, comprueba que descargaste el archivo fuente completo y que lo extrajiste. No ejecutes `makepkg -si` desde la carpeta del archivo comprimido sin extraerlo.

## 7. Pruebas y diagnóstico

### Detectar sin aplicar colores

```
/usr/bin/python /usr/lib/waywallen-caelestia-sync/sync.py --once --dry-run --debug
```

Este modo permite comprobar la detección y la ruta de la previsualización sin modificar el esquema de Caelestia.

### Aplicar una vez

```
/usr/bin/python /usr/lib/waywallen-caelestia-sync/sync.py --once --debug
```

### Consultar el servicio y los registros

```
systemctl --user status waywallen-caelestia-sync-v2.service --no-pager -l
journalctl --user -u waywallen-caelestia-sync-v2.service -n 40 --no-pager
journalctl --user -u waywallen-caelestia-sync-v2.service -f
```

Una ejecución correcta debe registrar que encontró un proyecto o una previsualización y, cuando aplica la paleta, mostrar la ruta de la imagen utilizada y los colores principales. Los valores de color dependen del fondo activo y no son constantes del programa.

## 8. Configuración

El intervalo predeterminado es de tres segundos. Para cambiarlo en una ejecución manual:

```
WWCS_INTERVAL=5 /usr/bin/python /usr/lib/waywallen-caelestia-sync/sync.py --debug
```

El servicio empaquetado define `WWCS_INTERVAL=3` en su unidad systemd. Para cambiar ese valor de forma persistente se puede crear un override de usuario:

```
systemctl --user edit waywallen-caelestia-sync-v2.service
```

Ejemplo de contenido del override:

```
[Service]
Environment=WWCS_INTERVAL=5
```

Después de guardar:

```
systemctl --user daemon-reload
systemctl --user restart waywallen-caelestia-sync-v2.service
```

## 9. Alcance y limitaciones

- Solo reconoce los dos marcadores de ejecutable indicados en la sección de funciones.

- Solo extrae la ruta del formato `--path VALOR`; no interpreta `--path=VALOR` ni rutas posicionales `scene.pkg`.

- No extrae ni analiza el interior de paquetes `scene.pkg`.

- Necesita que el renderizador exponga una ruta válida y que exista una previsualización accesible.

- El esquema de Caelestia es global; esta versión no mantiene paletas separadas por monitor.

- La selección por PID más alto es una heurística cuando hay varios renderizadores, no una garantía sobre el fondo visible en cada pantalla.

- No administra los iconos ni los colores de carpetas Papirus.

- No afirma compatibilidad con renderizadores nativos de imagen o vídeo que no estén entre los nombres admitidos.

## 10. Historial de la versión 0.1.0

1. Se definió una integración externa entre Waywallen y Caelestia para sincronizar paletas a partir de previsualizaciones de Wallpaper Engine.

2. Se desarrolló el primer sincronizador en Python, con lectura de procesos mediante `/proc`.

3. Se incorporó la búsqueda de distintos nombres de previsualización y la aplicación de paletas mediante las funciones de Caelestia.

4. Se añadió ejecución periódica como servicio `systemd --user`, junto con opciones de prueba y diagnóstico.

5. Se preparó el paquete `waywallen-caelestia-sync` para construir e instalar en Arch Linux mediante `makepkg -si`.

La versión 0.1.0 debe entenderse conforme a este alcance: es una primera entrega funcional para los renderizadores y formatos de argumentos que reconoce, con las limitaciones descritas en este documento.

## 11. Desinstalación

Detén y deshabilita el servicio:

```
systemctl --user disable --now waywallen-caelestia-sync-v2.service
```

Retira el paquete:

```
sudo pacman -R waywallen-caelestia-sync
```

La desinstalación del paquete no elimina archivos de configuración personalizados que el usuario haya creado en `~/.config/systemd/user/`.

## 12. Licencia

Consulta el archivo `LICENSE` incluido con esta versión.


(tengo sueño, gracias por leer espero que quede mas que claro si no, puedes contactarme igualmente)

