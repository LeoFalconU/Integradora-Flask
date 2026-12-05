"""
Validaciones reutilizables del proyecto.

Propósito de este archivo:
centralizar la validación de direcciones ipv4, máscaras y
rangos de red en CIDR. Se usan en configurar_ip.py, escanear_red.py e incidencias.py, para no repetir el mismo código en cada archivo.
"""

import ipaddress
import re

# Cuatro grupos de 1 a 3 dígitos separados por puntos.
PATRON_IPV4 = re.compile(r"^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$")

# Una IPv4 seguida de "/" y un prefijo de 1 o 2 dígitos. Ej. 192.168.1.0/24
PATRON_CIDR = re.compile(r"^(\d{1,3}(?:\.\d{1,3}){3})/(\d{1,2})$")


def es_ipv4(valor):
    """
    Indica si un texto es una dirección IPv4 válida.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-28

    Parámetros:
    valor(str):Texto a revisar.

    Salida:
    bool:True si tiene formato ABCD y entre 0 y 255.
    """
    coincidencia = PATRON_IPV4.match((valor or "").strip())
    if not coincidencia:
        return False
    return all(0 <= int(octeto) <= 255 for octeto in coincidencia.groups())


def es_mascara_valida(valor):
    """
    Indica si un texto es una máscara de subred válida.

    Una máscara válida, escrita en binario, son unos seguidos de ceros
    (ej. 255.255.255.0=24 unos y 8 ceros). 
    255.0.255.0 NO es válida.

    Autor:Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-28

    Parámetros:
    valor(str):Máscara en formato decimal con puntos.

    Salida:
    bool:True si es una máscara contigua válida.
    """
    if not es_ipv4(valor):
        return False
    bits = "".join(f"{int(octeto):08b}" for octeto in valor.strip().split("."))
    return re.fullmatch(r"1+0*", bits) is not None


def validar_rango_red(rango):
    """
    Valida un rango de red en notación CIDR y lo convierte en objeto.

    Reglas: formato correcto, 0-255, prefijo entre /16 y /30 y red privada (para no escanear redes ajenas por accidente).

    Autor:Cesar Leonardo Falcon Hernandez
    Fecha de creación:2026-11-28

    Parámetros:
    rango(str):Texto como "192.168.1.0/24".

    Salida:
    tuple:(ok, mensaje_de_error, red). Si ok es False, red es None.
    """
    rango = (rango or "").strip()
    coincidencia = PATRON_CIDR.match(rango)
    if not coincidencia:
        return False, "Rango inválido. Usa notación CIDR, ej. 192.168.1.0/24.", None

    ip, prefijo = coincidencia.groups()
    if not es_ipv4(ip):
        return False, "La IP del rango no es válida (octetos de 0 a 255).", None

    if not 16 <= int(prefijo) <= 30:
        return False, "El prefijo debe estar entre /16 y /30.", None

    red = ipaddress.ip_network(rango, strict=False)
    if not red.is_private:
        return (
            False,
            "Solo se permiten redes privadas (192.168.x.x, 10.x.x.x, 172.16-31.x.x).",
            None,
        )

    return True, "", red
