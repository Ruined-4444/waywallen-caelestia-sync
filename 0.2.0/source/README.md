# Waywallen–Caelestia Dynamic Sync 0.2.0

**Segunda versión del sincronizador para Arch Linux.**

Ruined-Alejandro

## 1. Relación con la versión 0.1.0

La versión 0.2.0 es una evolución de la implementación inicial 0.1.0. Conserva el objetivo y el modelo de ejecución como servicio independiente `systemd --user`, pero amplía la detección de renderizadores y la interpretación de los argumentos que contienen la ruta del proyecto.

La versión anterior y su alcance se documentan en [`README_v0.1.0.md`](file:///mnt/hdd-wd/Descargas/v0.1.0/README.md). Este documento describe únicamente 0.2.0 y contiene sus propios requisitos, instalación, pruebas e historial.

## 2. Descripción

El servicio detecta procesos de renderizado de Wallpaper Engine iniciados por Waywallen, obtiene la ruta del proyecto, localiza una imagen de previsualización y utiliza las funciones Python de Caelestia para calcular, guardar y aplicar la paleta dinámica.

Se ejecuta fuera de Waywallen como servicio `systemd --user`. No es un plugin nativo y no modifica archivos internos de Waywallen, Hyprland ni Caelestia.

## 3. Cambios incorporados respecto a 0.1.0

- Añade reconocimiento de `owe-scene` y `owe-web`.

- Añade reconocimiento de `owe-cli-scene` y `owe-cli-web`.

- Mantiene la compatibilidad con `waywallen-wescene-renderer` y `waywallen-weweb-renderer`.

- Acepta tanto `--path VALOR` como `--path=VALOR`.

- Para `owe-scene` y `owe-cli-scene`, también puede reconocer una ruta posicional terminada en `.pkg`.

- Añade mensajes de depuración que muestran el PID, el nombre del renderizador, la ruta del proyecto y la previsualización encontrada.

- Emite un aviso específico cuando reconoce un renderizador, pero no encuentra una previsualización compatible junto al proyecto.

- Conserva el intervalo de comprobación de tres segundos, configurable mediante `WWCS_INTERVAL`.

## 4. Flujo de funcionamiento

1. El servicio inspecciona los argumentos de los procesos en `/proc`.

2. Compara el nombre del ejecutable con la lista de renderizadores admitidos.

3. Obtiene la ruta desde `--path VALOR`, `--path=VALOR` o, en los ejecutables de escena compatibles, desde un argumento posicional terminado en `.pkg`.

4. Si el proyecto es un paquete `scene.pkg`, busca la previsualización en su carpeta contenedora. No extrae ni interpreta el contenido interno del paquete.

5. Busca `preview.gif`, `preview.png`, `preview.jpg`, `preview.jpeg` o `preview.webp`.

6. Caelestia analiza la previsualización y aplica la paleta mediante `get_colours_for_wall()`, `Scheme` y `apply_colours()`.

7. El servicio repite el proceso para detectar cambios.

## 5. Requisitos

- Arch Linux o una distribución compatible con `pacman` y `systemd`.

- Python disponible en `/usr/bin/python`.

- Waywallen con un renderizador reconocido por esta versión.

- Caelestia instalado para el mismo intérprete Python utilizado por el servicio.

- Esquema `dynamic` disponible en Caelestia.

- Una imagen de previsualización accesible junto al proyecto o una ruta directa a una imagen admitida.

Selecciona el esquema dinámico:

```
caelestia scheme set -n dynamic
```

## 6. Archivos incluidos

- `sync.py`: detector ampliado y aplicación de paletas.

- `waywallen-caelestia-sync-v2.service`: unidad systemd de usuario.

- `PKGBUILD`: receta de construcción del paquete para Arch Linux.

- `.SRCINFO`: metadatos del paquete.

- `README.md`: documentación de esta versión.

- `LICENSE`: licencia del proyecto.

El paquete conserva el nombre `waywallen-caelestia-sync` y la unidad conserva el nombre `waywallen-caelestia-sync-v2.service`. Por ello, instalar 0.2.0 sobre 0.1.0 actualiza el mismo paquete y reemplaza el código instalado; no crea una segunda instalación paralela.

## 7. Construcción, instalación y actualización en Arch Linux

> **Importante:** `makepkg -si` debe ejecutarse dentro del directorio que contiene el archivo `PKGBUILD`. Si lo ejecutas desde `Descargas`, desde la carpeta principal del repositorio o desde otra ubicación que no tenga ese archivo, verás `ERROR: PKGBUILD no existe`.

### 7.1. Descargar el archivo fuente de 0.2.0

Descarga **`waywallen-caelestia-sync-0.2.0.tar.gz`** y guárdalo en (ejemplo) `/home/user/Descargas/.`

El archivo crea el directorio `waywallen-caelestia-sync-0.2.0/`, que contiene `PKGBUILD`, `.SRCINFO`, `sync.py`, la unidad systemd, `README.md` y `LICENSE`.

### 7.2. Extraer y entrar en el directorio que contiene `PKGBUILD`

En Fish, ejecuta:

```
cd /home/user/Descargas/
tar -xzf waywallen-caelestia-sync-0.2.0.tar.gz
cd waywallen-caelestia-sync-0.2.0
```

Comprueba la ubicación y los archivos:

```
pwd
ls -la
```

Debes ver `PKGBUILD` en esa lista. Puedes verificarlo con:

```
if test -f PKGBUILD
    echo "PKGBUILD encontrado. Ya puedes construir/actualizar el paquete."
else
    echo "No estás en la carpeta correcta: aquí no existe PKGBUILD."
end
```

### 7.3. Construir e instalar 0.2.0

Cuando `PKGBUILD` esté presente, ejecuta:

```
makepkg -si
```

El comando construye la versión 0.2.0 e instala el paquete resultante con pacman. Si la versión 0.1.0 ya está instalada, pacman actualizará el mismo paquete `waywallen-caelestia-sync`; no se instalarán dos copias paralelas.

### 7.4. Reiniciar la unidad del servicio

Las versiones 0.1.0 y 0.2.0 usan el mismo nombre de unidad: `waywallen-caelestia-sync-v2.service`. Después de actualizar el paquete, ejecuta:

```
systemctl --user daemon-reload
systemctl --user restart waywallen-caelestia-sync-v2.service
systemctl --user status waywallen-caelestia-sync-v2.service --no-pager -l
```

No necesitas habilitar una segunda unidad. Si la unidad aún no estaba habilitada en una instalación nueva, utiliza:

```
systemctl --user enable --now waywallen-caelestia-sync-v2.service
```

Si conservas un servicio personalizado anterior llamado `waywallen-caelestia-sync.service`, desactívalo para evitar dos sincronizadores simultáneos:

```
systemctl --user disable --now waywallen-caelestia-sync.service
```

No deshabilites `waywallen-caelestia-sync-v2.service` al actualizar de 0.1.0 a 0.2.0: es la misma unidad empaquetada.

### 7.5. Si aparece `ERROR: PKGBUILD no existe`

Significa que la carpeta actual no contiene `PKGBUILD`. Para localizarlo:

```
pwd
find /mnt/hdd-wd/Descargas -maxdepth 4 -type f -name PKGBUILD -print
```

Si aparece:

```
/home/user/Descargas/waywallen-caelestia-sync-0.2.0/PKGBUILD
```

entra en su carpeta contenedora y repite la instalación:

```
cd /home/user/Descargas/waywallen-caelestia-sync-0.2.0
ls -la PKGBUILD
makepkg -si
```

Si no aparece ningún resultado, revisa que el archivo `waywallen-caelestia-sync-0.2.0.tar.gz` se haya descargado completo y extraído. No ejecutes `makepkg` desde el archivo comprimido ni desde una carpeta distinta.

##  


## 8. Pruebas y diagnóstico

### Detección sin aplicar colores

```
/usr/bin/python /usr/lib/waywallen-caelestia-sync/sync.py --once --dry-run --debug
```

### Aplicación manual de una vez

```
/usr/bin/python /usr/lib/waywallen-caelestia-sync/sync.py --once --debug
```

### Estado y registros del servicio

```
systemctl --user status waywallen-caelestia-sync-v2.service --no-pager -l
journalctl --user -u waywallen-caelestia-sync-v2.service -n 40 --no-pager
journalctl --user -u waywallen-caelestia-sync-v2.service -f
```

## 9. Validación documentada de 0.2.0

La validación de esta versión se realizó en Arch Linux el 26 de diciembre de 2026 con un renderizador `owe-scene`.

El diagnóstico del proceso mostró el ejecutable `/usr/bin/owe-scene` y la ruta del proyecto `scene.pkg`. La prueba de detección sin cambios (`--once --dry-run --debug`) reconoció el proceso, resolvió el proyecto y localizó `preview.gif` en la carpeta contenedora.

Después de construir e instalar el paquete con `makepkg -si` y reiniciar la unidad, los registros del servicio mostraron:

```
[INFO] Wallpaper detectado (renderer PID 26013).
[INFO] Paleta aplicada desde: .../3521672017/preview.gif
[INFO] Colores principales: #696727 / #676648
```

La consulta de Caelestia confirmó que el esquema activo era `dynamic` y que los valores `primary` y `secondary` correspondían a los colores informados por el sincronizador. Los valores son el resultado de la previsualización concreta utilizada durante la prueba; cambiarán con otros fondos







## 10. Alcance y limitaciones conocidas

- La detección depende de los nombres de proceso y los formatos de argumentos incluidos en esta versión.

- Para `scene.pkg`, utiliza una previsualización que se encuentre en la carpeta contenedora; no extrae ni analiza el contenido interno del paquete.

- No se debe considerar compatible con todos los renderizadores nativos de imágenes o vídeos sin una prueba específica.

- Cuando hay varias instancias, el PID más alto se usa como aproximación al proceso iniciado más recientemente.

- Caelestia aplica una paleta global; esta versión no administra paletas independientes por monitor.

- No cambia los colores de carpetas Papirus ni solicita privilegios administrativos para aplicar la paleta.

## 11. Desinstalación

Detén y deshabilita la unidad:

```
systemctl --user disable --now waywallen-caelestia-sync-v2.service
```

Retira el paquete:

```
sudo pacman -R waywallen-caelestia-sync
```

La desinstalación no elimina una unidad personalizada anterior que exista en `~/.config/systemd/user/`.

## 12. Historial de la versión 0.2.0

1. Se tomó como base la implementación y el paquete 0.1.0.

2. Se amplió la lista de ejecutables reconocidos para incluir los nombres `owe-*` utilizados por el renderizador presente en el entorno de pruebas.

3. Se amplió el análisis de argumentos para admitir `--path=VALOR` y rutas posicionales `scene.pkg` en los ejecutables de escena compatibles.

4. Se añadieron mensajes de diagnóstico para distinguir entre un renderizador no reconocido, un proyecto identificado y una previsualización encontrada o ausente.

5. Se construyó e instaló el paquete 0.2.0 con `makepkg -si`.

6. Se verificó la detección de `preview.gif`, la aplicación de la paleta y los valores del esquema `dynamic` en Caelestia.

## 13. Licencia

Consulta el archivo `LICENSE` incluido con esta versión.


Si tienes alguna pregunta, propuesta, indignación, ETC, sientete libre de contactarme 

gracias por leer \<3
