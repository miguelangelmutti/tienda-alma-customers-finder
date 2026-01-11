import googlemaps
import pandas as pd
import time

# 1. Configuración
API_KEY = 'AIzaSyCF4GEREeZYS5laYt9Wd8nB3RZEP9NaGJs'
gmaps = googlemaps.Client(key=API_KEY)

# Coordenadas de "Tienda Alma" (Ituzaingó 2546, Lanús)
CENTER_LAT = -34.7170609
CENTER_LNG = -58.37529

def obtener_salones_google():
    salones_data = []
    
    print("--- Buscando salones cerca de Tienda Alma ---")
    
    # 2. Búsqueda inicial (Nearby Search)
    # Usamos keyword para captar 'salón de fiestas', 'multieventos', etc.
    resultado = gmaps.places_nearby(
        location=(CENTER_LAT, CENTER_LNG),
        radius=3000,
        keyword='salón de fiestas'
    )
    
    while True:
        for place in resultado.get('results', []):
            place_id = place['place_id']
            
            # 3. Obtener detalles específicos (Place Details)
            # Esto es lo que nos da el teléfono y la web
            detalles = gmaps.place(
                place_id=place_id,
                fields=['name', 'formatted_address', 'formatted_phone_number', 'website', 'rating', 'url'],
                language='es'
            ).get('result', {})
            
            info = {
                "Nombre": detalles.get('name'),
                "Dirección": detalles.get('formatted_address'),
                "Teléfono": detalles.get('formatted_phone_number', 'No disponible'),
                "Sitio Web": detalles.get('website', 'No disponible'),
                "Google Maps Link": detalles.get('url'),
                "Calificación": detalles.get('rating', 'Sin calificar'),
                "Place ID": place_id
            }
            salones_data.append(info)
            print(f"Procesado: {info['Nombre']}")

        # Manejo de paginación (Google da max 60 resultados en tandas de 20)
        next_page_token = resultado.get('next_page_token')
        if not next_page_token:
            break
        
        time.sleep(2) # Pausa obligatoria para que el token sea válido
        resultado = gmaps.places_nearby(page_token=next_page_token)

    # 4. Guardar en Excel
    df = pd.DataFrame(salones_data)
    if not df.empty:
        archivo = "Salones_Lanus_GoogleMaps.xlsx"
        df.to_excel(archivo, index=False)
        print(f"\n¡Éxito! Se guardaron {len(df)} salones en '{archivo}'")
    else:
        print("No se encontraron resultados.")

# Ejecutar
obtener_salones_google()