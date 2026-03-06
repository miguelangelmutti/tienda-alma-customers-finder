import googlemaps
import pandas as pd
import numpy as np
import time
import math
import os
from datetime import datetime
from dotenv import load_dotenv



# 1. Configuración
load_dotenv()
API_KEY = os.getenv("API_KEY")
gmaps = googlemaps.Client(key=API_KEY)

ADDRESS_STREET_NAME = os.getenv("ADDRESS_STREET_NAME")
ADDRESS_STREET_NUMBER = os.getenv("ADDRESS_STREET_NUMBER")
ADDRESS_CITY_NAME = os.getenv("ADDRESS_CITY_NAME")
ADDRESS_COUNTRY = os.getenv("ADDRESS_COUNTRY", "AR")
PLACE_KEYWORD = os.getenv("PLACE_KEYWORD", "salón de fiestas")

# Obtener coordenadas desde la API de Google Maps
print(f"Obteniendo coordenadas para: {ADDRESS_STREET_NAME} {ADDRESS_STREET_NUMBER}, {ADDRESS_CITY_NAME}, {ADDRESS_COUNTRY}...")
geocode_result = gmaps.geocode(
    address=f"{ADDRESS_STREET_NAME} {ADDRESS_STREET_NUMBER}",
    components={
        "locality": ADDRESS_CITY_NAME,
        "country": ADDRESS_COUNTRY
    }
)

if geocode_result:
    location = geocode_result[0]['geometry']['location']
    CENTER_LAT = location['lat']
    CENTER_LNG = location['lng']
    print(f"Coordenadas obtenidas: Lat {CENTER_LAT}, Lng {CENTER_LNG}")
else:
    raise ValueError("No se pudieron obtener las coordenadas para la dirección proporcionada.")

# Configuración de búsqueda
RADIO_TOTAL_METROS = 3000  # Radio total a cubrir
RADIO_GRID_METROS = 500    # Radio de cada "burbuja" de búsqueda
STEP_METROS = 450          # Distancia entre centros de burbujas (menor a 2*RADIO_GRID para solapamiento)

def generate_grid(center_lat, center_lng, max_radius, step_meters):
    """
    Genera una lista de coordenadas (lat, lng) que cubren un área circular
    definida por max_radius, utilizando una cuadrícula con separación step_meters.
    """
    points = []
    
    # Aproximación de metros a grados
    # 1 grado latitud ~= 111.32 km
    # 1 grado longitud ~= 40075 km * cos(lat) / 360
    lat_step = step_meters / 111320.0
    lng_step = step_meters / (40075000.0 * math.cos(math.radians(center_lat)) / 360.0)
    
    # Calcular cuántos pasos caben en el radio (hacemos un cuadrado que cubra el círculo)
    steps_count = int(math.ceil(max_radius / step_meters))
    
    print(f"Generando cuadrícula de búsqueda...")
    print(f"Centro: {center_lat}, {center_lng}")
    print(f"Radio total: {max_radius}m | Radio burbuja: {RADIO_GRID_METROS}m | Paso: {step_meters}m")

    for i in range(-steps_count, steps_count + 1):
        for j in range(-steps_count, steps_count + 1):
            # Calcular offset en metros
            dy = i * step_meters
            dx = j * step_meters
            
            # Verificar si el punto está dentro del radio de interés (+ un margen)
            dist_from_center = math.sqrt(dx*dx + dy*dy)
            
            # Si el punto está razonablemente dentro del área de interés
            # (Usamos max_radius + RADIO_GRID_METROS/2 para no descartar bordes)
            if dist_from_center <= (max_radius + RADIO_GRID_METROS/2):
                new_lat = center_lat + (i * lat_step)
                new_lng = center_lng + (j * lng_step)
                points.append((new_lat, new_lng))
                
    print(f"-> Se generaron {len(points)} puntos de búsqueda.")
    return points

def calculate_distance(lat1, lon1, lat2, lon2):
    # Haversine formula
    R = 6371000  # Radio de la Tierra en metros
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = math.sin(delta_phi / 2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def obtener_comercios_google():
    comercios_dict = {}  # Diccionario para deduplicar por place_id
    
    grid_points = generate_grid(CENTER_LAT, CENTER_LNG, RADIO_TOTAL_METROS, STEP_METROS)
    
    print(f"--- Iniciando búsqueda en {len(grid_points)} puntos ---")
    
    total_found = 0
    total_new = 0
    
    for idx, (lat, lng) in enumerate(grid_points):
        print(f"[{idx+1}/{len(grid_points)}] Buscando en {lat:.5f}, {lng:.5f}...")
        
        # Búsqueda en este punto del grid
        try:
            resultado = gmaps.places_nearby(
                location=(lat, lng),
                radius=RADIO_GRID_METROS,
                keyword=PLACE_KEYWORD
            )
        except Exception as e:
            print(f"Error buscando en punto {idx+1}: {e}")
            continue

        while True:
            results_list = resultado.get('results', [])
            for place in results_list:
                place_id = place['place_id']
                total_found += 1
                
                # Si ya lo tenemos, saltar
                if place_id in comercios_dict:
                    continue
                
                # Obtener detalles
                try:
                    detalles = gmaps.place(
                        place_id=place_id,
                        fields=['name', 'formatted_address', 'formatted_phone_number', 'website', 'rating', 'user_ratings_total', 'url', 'geometry'],
                        language='es'
                    ).get('result', {})
                    
                    # Calcular distancia
                    loc = detalles.get('geometry', {}).get('location', {})
                    place_lat = loc.get('lat')
                    place_lng = loc.get('lng')
                    
                    dist_metros = 0
                    if place_lat and place_lng:
                         dist_metros = calculate_distance(CENTER_LAT, CENTER_LNG, place_lat, place_lng)

                    info = {
                        "Nombre": detalles.get('name'),
                        "Dirección": detalles.get('formatted_address'),
                        "Teléfono": detalles.get('formatted_phone_number', 'No disponible'),
                        "Sitio Web": detalles.get('website', 'No disponible'),
                        "Google Maps Link": detalles.get('url'),
                        "Calificación": detalles.get('rating', 'Sin calificar'),
                        "Cantidad de reseñas": detalles.get('user_ratings_total', 0),
                        "Distancia (m)": int(round(dist_metros, 0)),
                        "Place ID": place_id,
                        "Lat Búsqueda": lat,
                        "Lng Búsqueda": lng
                        
                    }
                    
                    comercios_dict[place_id] = info
                    total_new += 1
                    print(f"  + Nuevo encontrado: {info['Nombre']}")
                    
                except Exception as e:
                    print(f"  ! Error obteniendo detalles de {place_id}: {e}")

            # Paginación dentro de este punto del grid
            next_page_token = resultado.get('next_page_token')
            if not next_page_token:
                break
            
            time.sleep(2)
            try:
                resultado = gmaps.places_nearby(page_token=next_page_token)
            except Exception as e:
                print(f"Error en paginación: {e}")
                break
        
        # Pequeña pausa para no saturar demasiado rápido (opcional, client lo maneja bien usualmente)
        # time.sleep(0.5) 

    print(f"\n--- Búsqueda finalizada ---")
    print(f"Total bruto encontrados (con duplicados): {total_found}")
    print(f"Total únicos guardados: {len(comercios_dict)}")
    
    # 4. Guardar en Excel
    comercios_data = list(comercios_dict.values())
    df = pd.DataFrame(comercios_data)
    
    if not df.empty:
        # --- CÁLCULO DE SCORE COMPUESTO Y RANKING ---
        
        # Convertir 'Calificación' a numérico (los 'Sin calificar' pasan a ser NaN)
        df['Calificación_num'] = pd.to_numeric(df['Calificación'], errors='coerce')
        
        # 1. Rating bayesiano
        C = df['Calificación_num'].mean()
        if pd.isna(C):
            C = 0.0  # Por si no hay ningún comercio calificado
            
        v = df['Cantidad de reseñas'].astype(float) # Cantidad de reseñas
        m = 50 # Mínimo de reseñas de confianza
        R = df['Calificación_num'].fillna(C) # Si no tiene rating asignamos el promedio global
        
        df['rating_bayesiano'] = (v / (v + m)) * R + (m / (v + m)) * C
        
        # 2. Score de cantidad de reseñas
        # Usamos np.log1p que equivale a np.log(x + 1)
        log_reviews = np.log1p(v)
        min_lr = log_reviews.min()
        max_lr = log_reviews.max()
        
        # Min-max scaling
        if max_lr > min_lr:
            df['log_reviews_norm'] = (log_reviews - min_lr) / (max_lr - min_lr)
        else:
            df['log_reviews_norm'] = 0.0
            
        # 3. Score de distancia
        dist_km = df['Distancia (m)'] / 1000.0
        df['distance_score'] = np.exp(-dist_km / 2.0)
        
        # 4. Score final
        df['score'] = (0.5 * df['rating_bayesiano']) + (0.3 * df['log_reviews_norm']) + (0.2 * df['distance_score'])
        
        # 5. Ranking final
        df = df.sort_values(by='score', ascending=False)
        
        # Reordenar columnas para cumplir con el output esperado manteniendo el resto al final
        cols_esperadas = [
            'Calificación', 'Cantidad de reseñas', 'Distancia (m)',
            'rating_bayesiano', 'log_reviews_norm', 'distance_score', 'score'
        ]
        otras_cols = [c for c in df.columns if c not in cols_esperadas and c != 'Calificación_num']
        df = df[otras_cols + cols_esperadas]
        
        # --- FIN CÁLCULO ---
        
        fecha_hoy = datetime.now().strftime('%Y_%m_%d')
        keyword_limpio = PLACE_KEYWORD.replace(' ', '_').replace('/', '_')
        ciudad_limpia = ADDRESS_CITY_NAME.replace(' ', '_')
        archivo = f"{keyword_limpio}_{ciudad_limpia}_{fecha_hoy}.xlsx"
        
        df.to_excel(archivo, index=False)
        print(f"¡Éxito! Se guardaron {len(df)} comercios en '{archivo}'")
    else:
        print("No se encontraron resultados en toda la cuadrícula.")

# Ejecutar
if __name__ == "__main__":
    obtener_comercios_google()
