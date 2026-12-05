"""
Inventario de dispositivos descubiertos (versión Flask).

Propósito:
Leer Inventario_Red.jsonl y devolver los datos para mostrarlos
en templates/dispositivos.html.
"""

import ipaddress
import json
from collections import Counter

from Output import ARCHIVO_INVENTARIO


def _clave_ip(registro):
    """
    Clave de ordenamiento numérica para una IP.

    Ordenar como texto pondría "192.168.1.100" antes que "192.168.1.20".
    Convertida a entero se ordena correctamente. Las IP inválidas van al final.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-27

    Parámetros:
    registro (dict): Registro con la clave ip

    Salida:
    tuple:(0, número) si la IP es válida; (1, 0) si no.
    """
    try:
        return (0, int(ipaddress.ip_address(str(registro.get("ip", "")))))
    except ValueError:
        return (1, 0)


def leer_inventario(nombre_archivo=ARCHIVO_INVENTARIO):
    """
    Lee línea por línea el archivo de inventario JSONL.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    nombre_archivo(str): Ruta del archivo Inventario_Red.jsonl.

    Salida:
    list:hosts descubiertos, ordenados por IP
    """
    registros = []

    try:
        with open(nombre_archivo, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    registro = json.loads(linea)
                except json.JSONDecodeError:
                    continue

                # TODO solo registros de tipo host_descubierto.
                if registro.get("tipo") == "host_descubierto":
                    registros.append(registro)
    except FileNotFoundError:
        return []

    #ordenar por IP.
    registros.sort(key=_clave_ip)
    return registros


def contar_activos(registros):
    """
    Cuenta cuántos registros tienen estado "activo".

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-27

    Parámetros:
    registros List:Lista de hosts.

    Salida:
    Int: Cantidad de hosts activos
    """
    return sum(1 for registro in registros if registro.get("estado") == "activo")


def marcar_duplicados(registros):
    """
    Agrega la clave duplicado (True/False) a cada registro.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-27

    Parámetros:
    registros (list): list de hosts

    Salida:
    list: La misma lista con la clave "duplicado" en cada registro
    """
    conteo = Counter(registro.get("ip") for registro in registros)
    for registro in registros:
        ip = registro.get("ip")
        registro["duplicado"] = ip is not None and conteo[ip] > 1
    return registros


def ver_inventario(busqueda=""):
    """
    Obtiene el inventario para mostrarlo en la vista HTML.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    busqueda (str): Texto a buscar dentro de la IP (opcional).

    Salida:
    dict: Registros, total, activos e ips_duplicada
    """
    registros = marcar_duplicados(leer_inventario())

    #Las IP duplicadas se calculan ANTES de filtrar, sobre el inventario completo.
    ips_duplicadas = sorted({r["ip"] for r in registros if r["duplicado"]}, key=lambda ip: _clave_ip({"ip": ip}))

    #búsqueda por IP.
    busqueda = (busqueda or "").strip()
    if busqueda:
        registros = [r for r in registros if busqueda in str(r.get("ip", ""))]

    return {
        "registros": registros,
        "total": len(registros),
        "activos": contar_activos(registros),
        "ips_duplicadas": ips_duplicadas,
    }
