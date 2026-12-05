"""
Configuración de IP del dispositivo (versión Flask).

Propósito:
Permitir practicar el flujo de cambio de dirección IP.
IMPORTANTE: en este proyecto SOLO se SIMULA el cambio.
Los datos se capturan desde un formulario HTML.

==============================================================================
ADVERTENCIA DE SEGURIDAD / LABORATORIO
------------------------------------------------------------------------------
NO ejecutes comandos reales de cambio de IP, máscara o gateway en las
computadoras del laboratorio. Eso puede romper la conectividad del aula,
afectar a otros Cesar Leonardo Falcon Hernandezs y violar las políticas institucionales.

Este módulo SOLO puede usarse con cambios REALES en:
  - Tu propia computadora personal
  - Una máquina virtual de práctica que TÚ controles
  - Un entorno autorizado explícitamente por el docente

En clase: usa únicamente la función configurar_ip_simulada().
==============================================================================
"""

import ipaddress
import socket
from datetime import datetime

from Output import ARCHIVO_LOG, guardar_en_inventario, guardar_jsonl
from validaciones import es_ipv4, es_mascara_valida


def _ejemplo_cambio_real_comentado():
    """
    Referencia COMENTADA de cómo se cambiaría la IP en Windows.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    None
    """
    # ----------------------------------------------------------------------
    # COMANDO REAL (NO DESCOMENTAR EN LABORATORIO)
    # Solo para equipos propios / VM personal.
    #
    # import subprocess
    #
    # interfaz = "Ethernet"
    # nueva_ip = "192.168.1.50"
    # mascara = "255.255.255.0"
    # gateway = "192.168.1.1"
    #
    # subprocess.run([
    #     "netsh", "interface", "ip", "set", "address",
    #     f"name={interfaz}", "static", nueva_ip, mascara, gateway
    # ], check=True)
    # ----------------------------------------------------------------------
    pass


def validar_datos_ip(nueva_ip, mascara, gateway):
    """
    Valida los tres datos de red y devuelve la lista de errores.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-25

    Parámetros:
    nueva_ip (str): IP propuesta.
    mascara (str): Máscara propuesta.
    gateway (str): Gateway propuesto.

    Salida:
    list: Mensajes de error amigables. Lista vacía si todo es válido.
    """
    errores = []

    if not es_ipv4(nueva_ip):
        errores.append(f"La IP '{nueva_ip}' no tiene formato IPv4 válido (ej. 192.168.1.50).")
    if not es_mascara_valida(mascara):
        errores.append(f"La máscara '{mascara}' no es válida (ej. 255.255.255.0).")
    if not es_ipv4(gateway):
        errores.append(f"El gateway '{gateway}' no tiene formato IPv4 válido (ej. 192.168.1.1).")

    # Solo si los tres son válidos tiene sentido comparar subredes.
    if not errores:
        red = ipaddress.ip_network(f"{nueva_ip}/{mascara}", strict=False)
        if ipaddress.ip_address(gateway) not in red:
            errores.append(
                f"El gateway {gateway} no está en la misma subred que {nueva_ip} ({red})."
            )

    return errores


def configurar_ip_simulada(
    interfaz="Ethernet",
    nueva_ip="192.168.1.50",
    mascara="255.255.255.0",
    gateway="192.168.1.1",
):
    """
    Simula el proceso de cambiar la IP con datos del formulario HTML
    y registra el intento en Network_Logs.jsonl e Inventario_Red.jsonl.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    interfaz (str): Nombre del adaptador de red.
    nueva_ip (str): Dirección IP simulada.
    mascara (str): Máscara de subred.
    gateway (str): Puerta de enlace.

    Salida:
    dict: {"ok": bool, "errores": list, "registro": dict o None}
    """
    interfaz = (interfaz or "Ethernet").strip()
    nueva_ip = (nueva_ip or "192.168.1.50").strip()
    mascara = (mascara or "255.255.255.0").strip()
    gateway = (gateway or "192.168.1.1").strip()

    #Validar formato IPv4 y devolver errores amigables.
    errores = validar_datos_ip(nueva_ip, mascara, gateway)
    if errores:
        return {"ok": False, "errores": errores, "registro": None}

    _ejemplo_cambio_real_comentado()

    #Hostname actual del equipo.
    hostname = socket.gethostname()

    registro = {
        "timestamp": datetime.now().isoformat(),
        "tipo": "configuracion_ip_simulada",
        "hostname": hostname,
        "interfaz": interfaz,
        "ip": nueva_ip,
        "mascara": mascara,
        "gateway": gateway,
        "resultado": "simulado",
        "aviso": "No ejecutar en equipos del laboratorio",
        "pasos": [
            f"Seleccionando interfaz: {interfaz}",
            f"Asignando IP estática: {nueva_ip}",
            f"Aplicando máscara: {mascara}",
            f"Configurando gateway: {gateway}",
        ],
    }

    guardar_jsonl(registro, ARCHIVO_LOG)

    #Resumen en el inventario. Se guarda con tipo "host_descubierto"
    # para que inventario.py (que filtra por ese tipo) lo muestre en la tabla.
    resumen = {
        "timestamp": registro["timestamp"],
        "tipo": "host_descubierto",
        "origen": "configuracion_ip_simulada",
        "hostname": hostname,
        "ip": nueva_ip,
        "mascara": mascara,
        "gateway": gateway,
        "estado": "activo",
    }
    guardar_en_inventario(resumen)

    return {"ok": True, "errores": [], "registro": registro}
