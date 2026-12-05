"""
Gestión de incidencias de red (versión Flask).

Propósito:
Registrar y consultar incidencias. La captura de datos se hace en
templates/incidencias.html (ya no se usa XML).
"""

import json
import uuid
from datetime import datetime

from Output import ARCHIVO_LOG, guardar_jsonl
from validaciones import es_ipv4

ESTADOS_VALIDOS = ("abierta", "en_proceso", "cerrada")
PRIORIDADES_VALIDAS = ("baja", "media", "alta")


def registrar_incidencia(
    titulo="",
    descripcion="",
    estado="abierta",
    ip_afectada="",
    prioridad="media",
):
    """
    Valida y guarda una incidencia con datos del formulario HTML.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    titulo (str): Título corto de la incidencia.
    descripcion (str): Detalle de lo ocurrido.
    estado (str): abierta | en_proceso | cerrada.
    ip_afectada (str): IP del equipo relacionado (opcional).
    prioridad (str): baja | media | alta.

    Salida:
    dict :   {"ok": bool, "errores": list, "incidencia": dict o None}
    """
    titulo = (titulo or "").strip()
    descripcion = (descripcion or "").strip()
    estado = (estado or "abierta").strip()
    ip_afectada = (ip_afectada or "").strip()
    prioridad = (prioridad or "media").strip()

    #validar estado (y prioridad, campo nuevo del HTML).
    errores = []
    if not titulo:
        errores.append("El título es obligatorio.")
    if not descripcion:
        errores.append("La descripción es obligatoria.")
    if estado not in ESTADOS_VALIDOS:
        errores.append(f"Estado inválido. Usa: {', '.join(ESTADOS_VALIDOS)}.")
    if prioridad not in PRIORIDADES_VALIDAS:
        errores.append(f"Prioridad inválida. Usa: {', '.join(PRIORIDADES_VALIDAS)}.")
    if ip_afectada and not es_ipv4(ip_afectada):
        errores.append(f"La IP afectada '{ip_afectada}' no es una IPv4 válida.")

    if errores:
        return {"ok": False, "errores": errores, "incidencia": None}

    #ID único. uuid4 es aleatorio; tomamos 8 caracteres para que sea legible.
    incidencia = {
        "id": uuid.uuid4().hex[:8],
        "timestamp": datetime.now().isoformat(),
        "tipo": "incidencia",
        "titulo": titulo,
        "descripcion": descripcion,
        "estado": estado,
        "prioridad": prioridad,
        "ip_afectada": ip_afectada,
    }

    guardar_jsonl(incidencia, ARCHIVO_LOG)
    return {"ok": True, "errores": [], "incidencia": incidencia}


def consultar_incidencias(estado="", palabra=""):
    """
    Lee Network_Logs.jsonl y devuelve solo registros tipo incidencia.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    estado (str): Si no está vacío, solo incidencias con ese estado.
    palabra (str): Si no está vacío, solo las que lo contengan en el título.

    Salida:
    list: Incidencias encontradas (las más recientes primero).
    """
    estado = (estado or "").strip()
    palabra = (palabra or "").strip().lower()
    encontradas = []

    try:
        with open(ARCHIVO_LOG, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    registro = json.loads(linea)
                except json.JSONDecodeError:
                    continue  # línea corrupta: se ignora
                if registro.get("tipo") != "incidencia":
                    continue
                #filtro por estado.
                if estado and registro.get("estado") != estado:
                    continue
                #búsqueda por palabra clave en el título.
                if palabra and palabra not in registro.get("titulo", "").lower():
                    continue

                encontradas.append(registro)
    except FileNotFoundError:
        return []

    encontradas.reverse()
    return encontradas




"""
                tipo = registro.get("tipo")
                                id_inc = registro.get("id")

                                if tipo == "incidencia" and id_inc:
                                    por_id[id_inc] = registro
                                elif tipo == "incidencia_estado" and id_inc in por_id:
                                    por_id[id_inc]["estado"] = registro.get("estado", por_id[id_inc]["estado"])
                                    por_id[id_inc]["ultima_actualizacion"] = registro.get("timestamp")
                    except FileNotFoundError:
                        return []
"""

#cambiar estado de una incidencia (no se borra ni se edita la original, solo se agrega un evento de cambio de estado
#def actualizar_estado_incidencia(id_incidencia="", nuevo_estado=""):
"""
    Registra un evento de cambio de estado para una incidencia existente limitado escritura append-only en Network_Logs.jsonl.

    Autor: Cesar Leonardo
    Fecha de propuesta:2026-11-29

    Parámetros:
    id_incidencia: id corto de la incidencia.
    nuevo_estado: abierta|en_proceso|cerrada.

    Salida:
    dict: resultado con 'ok' o 'error'.
"""

#   id_incidencia = (id_incidencia or "").strip()
#    nuevo_estado = (nuevo_estado or "").strip()

#    if not id_incidencia:
#        return {"ok": False, "error": "Falta el ID de la incidencia."}

#    if nuevo_estado not in ESTADOS_VALIDOS:
#        return {
#            "ok": False,
#            "error": f"Estado no permitido: '{nuevo_estado}'."}

    # Verificar que la incidencia exista antes de registrar el cambio
#    todas = consultar_incidencias()
#    if not any(inc.get("id") == id_incidencia for inc in todas):
#        return {
#            "ok": False,
#            "error": f"No se encontró la incidencia #{id_incidencia}."}

#    evento_cambio = {
#        "timestamp": datetime.now().isoformat(),
#        "tipo": "incidencia_estado",
#        "id": id_incidencia,
#        "estado": nuevo_estado}

#    guardar_jsonl(evento_cambio, ARCHIVO_LOG)
#    return {"ok": True, "id": id_incidencia, "estado": nuevo_estado}
