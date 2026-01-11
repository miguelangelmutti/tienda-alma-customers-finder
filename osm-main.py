import requests
import pandas as pd
from geopy.geocoders import Nominatim
import time

def obtener_datos_eventos(barrio_o_ciudad):
    print(f"--- Iniciando búsqueda para: {barrio_o_ciudad} ---")
    
    # 1. Obtener coordenadas del lugar
    geolocator = Nominatim(user_agent="event_finder_arg")
    location = geolocator.geocode(barrio_o_ciudad)
    if not location:
        print("No se encontró la ubicación.")
        return
    
    lat, lon = location.latitude, location.longitude
    print(f"Coordenadas encontradas: {lat}, {lon}")

    # 2. Consulta a Overpass (OSM)
    # Buscamos salones de eventos, salones de fiestas y peloteros
    overpass_url = "http://overpass-api.de/api/interpreter"
    overpass_query = f"""
    [out:json];
    (
      node["amenity"~"events_venue|party_hall|community_centre"](around:3000,{lat},{lon});
      node["leisure"~"party_hall|playground"](around:3000,{lat},{lon});
      way["amenity"~"events_venue|party_hall"](around:3000,{lat},{lon});
    );
    out center;
    """
    
    response = requests.get(overpass_url, params={'data': overpass_query})
    data = response.json()
    elementos = data.get('elements', [])
    
    # 3. Procesar y Limpiar la información
    lista_final = []
    
    for e in elementos:
        tags = e.get('tags', {})
        
        # Construir dirección amigable
        calle = tags.get('addr:street', 'S/D')
        altura = tags.get('addr:housenumber', '')
        direccion_completa = f"{calle} {altura}".strip()
        
        info = {
            "Nombre": tags.get('name', 'Sin nombre'),
            "Categoría": tags.get('amenity') or tags.get('leisure') or "Salón",
            "Dirección": direccion_completa if calle != 'S/D' else "No disponible en mapa",
            "Teléfono": tags.get('phone') or tags.get('contact:phone') or "No disponible",
            "Web/Redes": tags.get('website') or tags.get('contact:facebook') or "No disponible",
            "Latitud": e.get('lat') or e.get('center', {}).get('lat'),
            "Longitud": e.get('lon') or e.get('center', {}).get('lon'),
            "OSM_ID": e.get('id')
        }
        lista_final.append(info)

    # 4. Crear DataFrame y Exportar a Excel
    df = pd.DataFrame(lista_final)
    
    if not df.empty:
        nombre_archivo = f"Salones_Eventos_{barrio_o_ciudad.replace(' ', '_')}.xlsx"
        df.to_excel(nombre_archivo, index=False)
        print(f"¡Éxito! Se encontraron {len(df)} lugares.")
        print(f"Archivo guardado como: {nombre_archivo}")
    else:
        print("No se encontraron salones con esas etiquetas en esa zona.")

# EJECUCIÓN
obtener_datos_eventos("Lanús, Buenos Aires")