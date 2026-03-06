# 🎉 Buscador de Salones de Fiesta - Tienda Alma

Un proyecto desarrollado para **Tienda Alma**, la tienda online especializada en velas y souvenirs ubicada en Lanús, que facilita la búsqueda y gestión de salones de fiesta en el área para clientes interesados en adquirir velas decorativas y souvenirs para sus eventos.

---

## 📋 Descripción del Proyecto

Este proyecto utiliza dos enfoques complementarios para identificar y mapear salones de fiesta, centros de eventos y espacios de celebración en un radio de 3 kilómetros desde la ubicación de Tienda Alma (Ituzaingó 2546, Lanús).

### Métodos de Búsqueda

1. **Google Maps API (`gm-main.py`)**
   - Utiliza la API de Google Maps para búsquedas precisas y actualizadas
   - Implementa un sistema de cuadrículas de búsqueda con solapamiento
   - Cubre un área circular mediante múltiples "burbujas" de búsqueda

2. **OpenStreetMap Overpass (`osm-main.py`)**
   - Utiliza datos abiertos de OpenStreetMap
   - Búsqueda mediante la API Overpass
   - Procesa datos de salones de eventos, centros comunitarios y espacios de celebración

---

## 🚀 Características

- ✅ Búsqueda automática de salones de fiesta en un área específica
- ✅ Integración con Google Maps y OpenStreetMap
- ✅ Recopilación de información detallada: nombre, categoría, dirección, teléfono, sitio web
- ✅ Exportación de datos a archivos Excel (`.xlsx`)
- ✅ Sistema de cuadrículas inteligente para cobertura completa
- ✅ Integra cálculo automático de "Score Compuesto" (Rating Bayesiano + Reseñas Normalizadas + Distancia)
- ✅ Deduplicación y limpieza de datos

---

## 📦 Estructura del Proyecto

```
tienda-alma-customers-finder/
├── gm-main.py              # Script principal de Google Maps API
├── osm-main.py             # Script principal de OpenStreetMap
├── README.md               # Este archivo
└── xls/                    # Carpeta para exportar resultados en Excel
```

---

## 🛠️ Requisitos

### Dependencias

```
googlemaps>=2.5.1
pandas>=1.3.0
geopy>=2.2.0
requests>=2.26.0
openpyxl>=3.6.0
```

### Configuración Previa

1. **Para Google Maps API (`gm-main.py`)**
   - Obtener una API Key de [Google Cloud Console](https://console.cloud.google.com/)
   - Habilitar Google Maps API
   - Configurar la clave en la variable `API_KEY` en el archivo `.env`
   - Completar las variables de dirección y término de búsqueda (ver sección Uso)

2. **Para OpenStreetMap (`osm-main.py`)**
   - No requiere autenticación
   - Usa datos públicos de OpenStreetMap

---

## ⚙️ Instalación

1. **Clonar o descargar el proyecto:**
```bash
cd tienda-alma-customers-finder
```

2. **Crear un entorno virtual (opcional pero recomendado):**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. **Instalar las dependencias:**
```bash
pip install -r requirements.txt
```

---

## 📊 Uso

### Opción 1: Google Maps API

```bash
python gm-main.py
```

**Configuración en archivo `.env` (crear uno basado en `.env.example`):**
- `API_KEY`: Tu clave de Google Maps
- `ADDRESS_STREET_NAME`: Nombre de la calle (ej: *Ituzaingó*)
- `ADDRESS_STREET_NUMBER`: Altura de la calle (ej: *2546*)
- `ADDRESS_CITY_NAME`: Ciudad o Localidad (ej: *Lanús*)
- `ADDRESS_COUNTRY`: Código de país, por defecto AR
- `PLACE_KEYWORD`: Tipo de comercio a buscar (ej: *salón de fiestas*, *cotillón*)

**Configuración ajustable en el script (`gm-main.py`):**
- `RADIO_TOTAL_METROS`: Radio total a cubrir (ej: 3000m)
- `RADIO_GRID_METROS`: Radio de cada burbuja de búsqueda (ej: 500m)
- `STEP_METROS`: Distancia entre centros de burbujas (ej: 450m)

### Opción 2: OpenStreetMap

```bash
python osm-main.py
```

---

## 📈 Resultados

Los resultados se exportan directamente en el directorio raíz en formato Excel (`.xlsx`) con un nombre dinámico como `{TIPO_DE_COMERCIO}_{CIUDAD}_{AÑO_MES_DIA}.xlsx` con la siguiente información clave (las columnas varían levemente dependiendo el script):

| Campo | Descripción |
|-------|-------------|
| Nombre | Nombre del comercio o centro de eventos |
| Calificación | Rating promedio del establecimiento |
| Cantidad de reseñas | Total de reviews recibidas |
| Distancia (m) | Distancia desde el punto de origen (metros) |
| rating_bayesiano | Rating ajustado matemáticamente por volumen de reseñas |
| log_reviews_norm | Score normalizado de cantidad de reseñas recibidas |
| distance_score | Puntuación penalizando la distancia de manera exponencial |
| score | **Score Compuesto Final** para ranking (0.5 * Rating + 0.3 * Reviews + 0.2 * Distancia) |
| Dirección | Ubicación completa |
| Teléfono | Número de contacto (si está disponible) |

---

## 🎯 Casos de Uso

- 📍 Identificar salones cercanos a la tienda para estrategias de marketing
- 🤝 Generar listados de contacto para ofertas corporativas
- 💼 Análisis de competencia y distribución de espacios de eventos
- 📞 Base de datos para contactar clientes potenciales interesados en velas y souvenirs

---

## 🔐 Notas de Seguridad

- **Google Maps API Key**: La clave API incluida es un ejemplo. Cámbiala por tu propia clave para producción
- **Rate Limiting**: Los scripts incluyen pausas para respetar los límites de las APIs
- **Datos Personales**: Maneja los datos recopilados de acuerdo con GDPR y normativas locales

---

## 🐛 Solución de Problemas

### Error: "API Key inválida"
- Verifica que la Google Maps API Key sea correcta
- Asegúrate de que la API esté habilitada en Google Cloud Console

### Error: "No se encontró ubicación"
- Verifica las coordenadas de búsqueda
- Asegúrate de tener conexión a internet
- En OSM, verifica que el nombre del barrio/ciudad sea correcto

### Resultados limitados
- Aumenta el `RADIO_TOTAL_METROS`
- Disminuye `RADIO_GRID_METROS` para mayor precisión
- Verifica que los salones estén correctamente etiquetados en Google Maps/OSM

---

## 📝 Licencia

Este proyecto es de uso privado para Tienda Alma. 

---

## 📧 Contacto

**Tienda Alma**
- Ubicación: Ituzaingó 2546, Lanús
- Especialidad: Velas y souvenirs de calidad
- 🕯️ Tus eventos merecen el detalle perfecto

---

## 🙏 Créditos

- Google Maps API
- OpenStreetMap y Nominatim
- Comunidad de desarrolladores Python

---

**Última actualización:** Enero 2026
