import googlemaps
import pandas as pd
import time
import math
import os
from dotenv import load_dotenv



# 1. Configuración
load_dotenv()
API_KEY = os.getenv("load_dotenv")
gmaps = googlemaps.Client(key=API_KEY)

# Coordenadas de "Tienda Alma" (Ituzaingó 2546, Lanús)
CENTER_LAT = -34.7170609
CENTER_LNG = -58.37529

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

def obtener_salones_google():
    salones_dict = {}  # Diccionario para deduplicar por place_id
    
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
                keyword='salón de fiestas' # Ingresar keyword de tipo de negocio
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
                if place_id in salones_dict:
                    continue
                
                # Obtener detalles
                try:
                    detalles = gmaps.place(
                        place_id=place_id,
                        fields=['name', 'formatted_address', 'formatted_phone_number', 'website', 'rating', 'url', 'geometry'],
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
                        "Distancia (m)": int(round(dist_metros, 0)),
                        "Place ID": place_id,
                        "Lat Búsqueda": lat,
                        "Lng Búsqueda": lng
                        
                    }
                    
                    salones_dict[place_id] = info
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
    print(f"Total únicos guardados: {len(salones_dict)}")
    
    # 4. Guardar en Excel
    salones_data = list(salones_dict.values())
    df = pd.DataFrame(salones_data)
    if not df.empty:
        archivo = "Salones_Lanus_GoogleMaps_Grid.xlsx"
        df.to_excel(archivo, index=False)
        print(f"¡Éxito! Se guardaron {len(df)} salones en '{archivo}'")
    else:
        print("No se encontraron resultados en toda la cuadrícula.")

# Ejecutar
if __name__ == "__main__":
    obtener_salones_google()
