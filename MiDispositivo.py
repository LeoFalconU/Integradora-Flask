import platform
import socket
import subprocess
import uuid
from datetime import datetime, timezone

from Output import ARCHIVO_LOG, guardar_jsonl

try:
    import psutil
except ImportError:
    psutil = None

#Grupos de campos que el usuario puede elegir con los checkbox del HTML
GRUPOS_CAMPOS = {
    "identidad": ["hostname", "fqdn", "ip", "mac"],
    "sistema": ["system", "release", "version", "machine", "processor", "python_version"],
    "hardware": [
        "cpu_count_logical",
        "cpu_count_physical",
        "memory_total",
        "memory_available",
        "disk_partitions",
    ],
    "interfaces": ["network_interfaces"],
}


def _obtener_ip():
    """
    Devuelve la IP asociada al hostname o 'No disponible' si falla.

    En algunas computadoras gethostbyname lanza socket.gaierror y tumbaba
    la página con un error 500.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-25

    Parámetros:
    Ninguno.

    Salida:
    str: Dirección IP o 'No disponible'.
    """
    try:
        return socket.gethostbyname(socket.gethostname())
    except socket.gaierror:
        return "No disponible"


def guardar_info_dispositivo(jsonl_file=ARCHIVO_LOG, grupos=None):
    """
    Obtiene información del dispositivo mediante librerías Python
    y la agrega a un archivo JSONL.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    jsonl_file (str): Archivo de destino.
    grupos (list): Grupos a guardar (claves de GRUPOS_CAMPOS).
            Si es None se guarda todo.

    Salida:
    dict: Datos del dispositivo que se guardaron.
    """
    data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "hostname": socket.gethostname(),
        "fqdn": socket.getfqdn(),
        "ip": _obtener_ip(),
        "mac": ":".join(
            f"{(uuid.getnode() >> ele) & 0xff:02x}"
            for ele in range(40, -1, -8)
        ),
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python_version": platform.python_version(),
    }

    if psutil:
        data.update({
            "cpu_count_logical": psutil.cpu_count(),
            "cpu_count_physical": psutil.cpu_count(logical=False),
            "memory_total": psutil.virtual_memory().total,
            "memory_available": psutil.virtual_memory().available,
            "disk_partitions": [
                {
                    "device": p.device,
                    "mountpoint": p.mountpoint,
                    "fstype": p.fstype,
                }
                for p in psutil.disk_partitions()
            ],
            "network_interfaces": {
                k: [str(addr.address) for addr in v]
                for k, v in psutil.net_if_addrs().items()
            },
        })

    #guardar solo los campos de los grupos elegidos.
    if grupos is not None:
        permitidos = {campo for g in grupos for campo in GRUPOS_CAMPOS.get(g, [])}
        data = {k: v for k, v in data.items() if k == "timestamp" or k in permitidos}

    guardar_jsonl(data, jsonl_file)
    return data


def guardar_comando_red(jsonl_file=ARCHIVO_LOG):
    """
    Ejecuta ipconfig o ifconfig dependiendo del sistema operativo
    y guarda la salida en JSONL.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    jsonl_file (str): Archivo de destino.

    Salida:
    dict: Registro con el comando y su salida, o con el error ocurrido.
    """
    sistema = platform.system()

    try:
        if sistema == "Windows":
            resultado = subprocess.run(
                ["ipconfig", "/all"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="ignore",
            )
            salida = resultado.stdout
            comando = "ipconfig /all"
        else:
            resultado = subprocess.run(
                ["ifconfig"],
                capture_output=True,
                text=True,
            )
            salida = resultado.stdout
            comando = "ifconfig"

        data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "command": comando,
            "output": salida,
        }

        guardar_jsonl(data, jsonl_file)
        return data

    except Exception as e:
        error = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error": str(e),
        }
        guardar_jsonl(error, jsonl_file)
        return error
