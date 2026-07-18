# Buscador de Precios — ChileMaquina

Página pública de consulta de precios con cotización directa por WhatsApp,
que se **actualiza sola todos los días** desde el catálogo de Jumpseller.

Resultado final: **https://precios.chilemaquina.pro**

## Cómo funciona

```
Jumpseller (catálogo) ──> GitHub Actions (cada día 05:00 Chile)
                              │  ejecuta generate.py
                              ▼
                        site/index.html ──> GitHub Pages ──> precios.chilemaquina.pro
```

- `generate.py` descarga todos los productos por la API de Jumpseller y arma la página.
- `template.html` es el diseño de la página (datos y fecha se insertan automáticamente).
- `.github/workflows/actualizar.yml` corre el proceso a diario y publica.
- Si la API falla o devuelve pocos productos, **no** se publica nada (la versión anterior queda intacta).

## Instalación (una sola vez)

### 1. Crear el repositorio
Crea un repositorio en GitHub (puede ser privado) llamado por ejemplo `precios-chilemaquina`
y sube estos archivos manteniendo la estructura:

```
generate.py
template.html
README.md
.github/workflows/actualizar.yml
```

### 2. Guardar las credenciales de la API de Jumpseller
En el panel de Jumpseller: icono de **cuenta** (abajo a la izquierda) → tu cuenta de
administrador → copia **API Login** y **Auth Token**.

En GitHub: el repositorio → **Settings → Secrets and variables → Actions → New repository secret**.
Crea dos secretos:

| Nombre | Valor |
|---|---|
| `JUMPSELLER_LOGIN` | tu API Login |
| `JUMPSELLER_AUTHTOKEN` | tu Auth Token |

### 3. Activar GitHub Pages
Repositorio → **Settings → Pages** → en "Build and deployment", origen (**Source**):
**GitHub Actions**.

### 4. Primera ejecución
Pestaña **Actions** → workflow "Actualizar buscador de precios" → **Run workflow**.
Al terminar (≈1 minuto) la página queda publicada en `https://TU-USUARIO.github.io/precios-chilemaquina/`.

### 5. Conectar el subdominio
1. En GitHub: **Settings → Pages → Custom domain** → escribe `precios.chilemaquina.pro`
   y guarda. Marca **Enforce HTTPS** cuando esté disponible (puede tardar unos minutos).
2. En Jumpseller: **Configuración → Dominios** → tres puntos junto a chilemaquina.pro →
   **Editar dominio** → agrega un registro:

   | Nombre | Tipo | Valor |
   |---|---|---|
   | `precios` | CNAME | `TU-USUARIO.github.io` |

   (referencia: [Set Up Your Domain with Jumpseller](https://jumpseller.com/support/set-up-domain/))
3. La propagación DNS puede tardar de 1 a 24 horas.

## Mantención

Ninguna. El workflow corre solo cada día. Si quieres forzar una actualización
inmediata (por ejemplo tras cambiar muchos precios), entra a **Actions → Run workflow**.

## Cambiar la frecuencia

Edita `.github/workflows/actualizar.yml`, línea `cron`. Ejemplos:
- `"0 9 * * *"` → una vez al día a las 05:00 Chile (actual)
- `"0 9,17 * * *"` → dos veces al día (05:00 y 13:00 Chile)
- `"0 9 * * 1"` → solo los lunes
