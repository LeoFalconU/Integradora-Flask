"""
Escaneo / mapeo de red (versión Flask).

Propósito:
Descubrir hosts en la red local (de forma simulada o real) y registrar
los resultados en Inventario_Red.jsonl a través de Output.py.
Los datos se muestran en HTML, no en consola.
"""

import platform
import random
import subprocess
import time
from datetime import datetime

from Output import guardar_en_inventario
from validaciones import validar_rango_red

RANGO_POR_DEFECTO = "192.168.1.0/24"
PREFIJOS_HOSTNAME = ["pc", "laptop", "server", "printer", "camara", "switch"]
PUERTOS_COMUNES = [22, 80, 443, 445, 3389, 8080]
MAX_HOSTS_SIMULADOS = 254
MAX_HOSTS_PING_REAL = 20  #límite el ping real


def generar_mac():
    """
    Genera una dirección MAC ficticia.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-25

    Parámetros:
    Ninguno.

    Salida:
    str: MAC con formato xx:xx:xx:xx:xx:xx (empieza con 02 = administrada localmente).
    """
    octetos = [0x02] + [random.randint(0, 255) for _ in range(5)]
    return ":".join(f"{octeto:02x}" for octeto in octetos)


def generar_host_simulado(indice, ip, estado=None):
    """
    Crea un diccionario con datos ficticios de un host de red.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    indice (int): Número de host dentro del escaneo actual.
    ip (str): IP del host (ya generada a partir del rango de red).
    estado (str): "activo" o "inactivo". Si es None se elige al azar.

    Salida:
    dict: Datos del host descubierto.
    """
    # TODO random.choices permite dar "pesos": 75% activo, 25% inactivo.
    if estado is None:
        estado = random.choices(["activo", "inactivo"], weights=[75, 25])[0]

    activo = estado == "activo"

    # TODO campos adicionales (mac, hostname, puerto_abierto, latencia_ms).
    return {
        "timestamp": datetime.now().isoformat(),
        "tipo": "host_descubierto",
        "indice": indice,
        "ip": ip,
        "mac": generar_mac(),
        "hostname": f"{random.choice(PREFIJOS_HOSTNAME)}-{ip.split('.')[-1]}",
        "puerto_abierto": random.choice(PUERTOS_COMUNES) if activo else None,
        "latencia_ms": round(random.uniform(0.5, 120), 1) if activo else None,
        "estado": estado,
    }


def hacer_ping(ip, timeout=1):
    """
    Envía UN ping real a una IP usando el comando del sistema.

    SOLO usar en redes propias o con autorización del docente.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-25

    Parámetros:
    ip (str): IP ya validada (la validación del rango garantiza que es privada).
    timeout (int): Segundos máximos de espera.

    Salida:
    tuple: (responde: bool, latencia_ms: float o None)
    """
    sistema = platform.system().lower()
    if sistema == "windows":
        comando = ["ping", "-n", "1", "-w", str(timeout * 1000), ip]
    elif sistema == "darwin":
        # En macOS -W se da en milisegundos.
        comando = ["ping", "-c", "1", "-W", str(timeout * 1000), ip]
    else:
        # En Linux -W se da en segundos.
        comando = ["ping", "-c", "1", "-W", str(timeout), ip]

    inicio = time.perf_counter()
    try:
        resultado = subprocess.run(
            comando, capture_output=True, text=True, timeout=timeout + 2
        )
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False, None

    # returncode 0 = el host respondió.
    if resultado.returncode == 0:
        return True, round((time.perf_counter() - inicio) * 1000, 1)
    return False, None


def escanear_red(cantidad=3, rango=RANGO_POR_DEFECTO, ping_real=False):
    """
    Descubre hosts y guarda SOLO los que responden.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    cantidad (int): Número de hosts a probar (viene del formulario HTML).
    rango (str): Red en notación CIDR (ej. 192.168.1.0/24).
    ping_real (bool): Si es True hace ping real; si no, simula la respuesta.

    Salida:
    dict: {"ok", "errores", "hosts" (guardados), "probados", "descartados"}
    """
    #validar el rango con expresiones regulares (ver validaciones.py).
    ok, mensaje, red = validar_rango_red(rango or RANGO_POR_DEFECTO)
    if not ok:
        return {"ok": False, "errores": [mensaje], "hosts": [], "probados": 0, "descartados": 0}

    try:
        cantidad = int(cantidad)
    except (TypeError, ValueError):
        cantidad = 3

    #Direcciones usables: se excluyen la de red y la de broadcast.
    disponibles = red.num_addresses - 2
    limite = MAX_HOSTS_PING_REAL if ping_real else MAX_HOSTS_SIMULADOS
    cantidad = max(1, min(cantidad, limite, disponibles))

    #random.sample no repite: así no se prueba la misma IP dos veces por escaneo.
    desplazamientos = random.sample(range(1, disponibles + 1), cantidad)

    hosts = []
    descartados = 0

    for indice, desplazamiento in enumerate(desplazamientos, start=1):
        ip = str(red.network_address + desplazamiento)

        #ping real con subprocess (apagado por defecto).
        if ping_real:
            responde, latencia = hacer_ping(ip)
            host = generar_host_simulado(indice, ip, "activo" if responde else "inactivo")
            host["origen"] = "ping_real"
            if responde:
                host["latencia_ms"] = latencia
        else:
            host = generar_host_simulado(indice, ip)
            host["origen"] = "simulado"

        #Solo se guardan los hosts que responden
        if host["estado"] == "activo":
            hosts.append(host)
            guardar_en_inventario(host)
        else:
            descartados += 1

    return {
        "ok": True,
        "errores": [],
        "hosts": hosts,
        "probados": cantidad,
        "descartados": descartados,
    }
