"""
Reportes a partir de archivos JSONL (versión Flask).

Propósito:
Leer Network_Logs.jsonl e Inventario_Red.jsonl y devolver resúmenes
para mostrarlos en la página HTML de dispositivos.
"""

import json
from collections import Counter

from Output import ARCHIVO_INVENTARIO, ARCHIVO_LOG


def leer_jsonl(nombre_archivo):
    """
    Lee un archivo JSONL completo y devuelve una lista de dicts.

    Autor:Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    nombre_archivo (str):Ruta del archivo .jsonl.

    Salida:
    list:Registros leídos(lista vacía si el archivo no existe).
    """
    registros = []
    try:
        with open(nombre_archivo, "r", encoding="utf-8") as archivo:
            for numero, linea in enumerate(archivo, start=1):
                linea = linea.strip()
                if not linea:
                    continue
                # TODO una línea corrupta ya no tumba todo el reporte.
                try:
                    registros.append(json.loads(linea))
                except json.JSONDecodeError:
                    print(f"Línea {numero} corrupta en {nombre_archivo}; se omitió.")
    except FileNotFoundError:
        return []
    return registros


def resumen_por_tipo(registros):
    """
    Cuenta cuántos registros hay de cada 'tipo', con porcentaje.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    registros (list): Lista de diccionarios leídos del JSONL.

    Salida:
    list: [{"tipo", "cantidad", "porcentaje"}] de mayor a menor cantidad.
    """
    conteo = {}
    for registro in registros:
        tipo = registro.get("tipo", registro.get("estado", "sin_tipo"))
        conteo[tipo] = conteo.get(tipo, 0) + 1

    #rdenar de mayor a menor y calcular porcentajes.
    total = len(registros)
    ordenado = sorted(conteo.items(), key=lambda par: par[1], reverse=True)
    return [
        {"tipo": tipo, "cantidad": cantidad, "porcentaje": round(cantidad * 100 / total, 1)}
        for tipo, cantidad in ordenado
    ]


def resumir_registro(registro):
    """
    Reduce un registro a tres datos legibles: fecha, tipo y detalle.

    Los registros de ifconfig/ipconfig son enormes; así la tabla no se rompe.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación:2026-11-28

    Parámetros:
    registro (dict):Un registro cualquiera del JSONL.

    Salida:
    dict:{"timestamp", "tipo", "detalle"}
    """
    detalle = ""
    for clave in ("titulo", "ip_origen", "ip", "hostname", "command", "error"):
        if clave in registro:
            detalle = f"{clave}: {registro[clave]}"
            break

    return {
        "timestamp": registro.get("timestamp", ""),
        "tipo": registro.get("tipo", registro.get("estado", "sin_tipo")),
        "detalle": detalle[:80],
    }


def ultimos_registros(registros, cantidad=5):
    """
    Devuelve los últimos N registros resumidos, el más reciente primero.

    Autor:Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-28

    Parámetros:
    registros (list):Lista completa.
    cantidad (int):Cuántos devolver.

    Salida:
    list: Lista de resúmenes.
    """
    return [resumir_registro(r) for r in reversed(registros[-cantidad:])]


def detectar_ips_repetidas(inventario):
    """
    Busca IPs que aparecen más de una vez en el inventario.

    Autor:Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-28

    Parámetros:
    inventario (list):Registros del inventario.

    Salida:
    list:[{"ip", "veces"}] ordenado de más a menos repeticiones.
    """
    conteo = Counter(
        r.get("ip") for r in inventario if r.get("tipo") == "host_descubierto" and r.get("ip")
    )
    repetidas = [{"ip": ip, "veces": veces} for ip, veces in conteo.items() if veces > 1]
    return sorted(repetidas, key=lambda item: item["veces"], reverse=True)


def obtener_reportes():
    """
    Genera un diccionario con resúmenes para la vista HTML.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    dict: Conteos, bloqueados, últimos registros e IPs repetidas.
    """
    logs = leer_jsonl(ARCHIVO_LOG)
    inventario = leer_jsonl(ARCHIVO_INVENTARIO)
    bloqueados = [r for r in logs if r.get("estado") == "BLOQUEADO"]

    return {
        "total_logs": len(logs),
        "tipos_logs": resumen_por_tipo(logs),
        "bloqueados": len(bloqueados),
        "total_inventario": len(inventario),
        "tipos_inventario": resumen_por_tipo(inventario),
        "ultimo_log": logs[-1] if logs else None,
        "ultimo_inventario": inventario[-1] if inventario else None,
        #últimos 5 registros de cada archivo.
        "ultimos_logs": ultimos_registros(logs),
        "ultimos_inventario": ultimos_registros(inventario),
        #IPs repetidas en el inventario.
        "ips_repetidas": detectar_ips_repetidas(inventario),
    }
