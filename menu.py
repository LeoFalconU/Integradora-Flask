"""
Rutas Flask (equivalente al menú de consola).

Propósito:
Exponer en el navegador las mismas acciones del menú numerado,
usando formularios HTML en lugar de input()/print().

Solo hay 2 vistas HTML:
  - templates/dispositivos.html
  - templates/incidencias.html
"""

from flask import Flask, flash, redirect, render_template, request, url_for

from MiDispositivo import GRUPOS_CAMPOS, guardar_comando_red, guardar_info_dispositivo
from configurar_ip import configurar_ip_simulada
from escanear_red import escanear_red
from generador_logs import (
    leer_logs_bloqueados,
    obtener_info_red,
    simular_trafico,
)
from incidencias import (
    ESTADOS_VALIDOS,
    PRIORIDADES_VALIDAS,
    consultar_incidencias,
    registrar_incidencia,
)
from inventario import ver_inventario
from reportes import obtener_reportes

app = Flask(__name__)
app.secret_key = "integradora-utez-cambiar-en-produccion"


def crear_app():
    """
    Devuelve la aplicación Flask configurada.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno

    Salida:
    Flask:Instancia de la aplicación.
    """
    return app


def leer_entero(texto, minimo, maximo, nombre):
    """
    Convierte el texto de un formulario a entero y valida el rango.

    request.form siempre entrega texto, por eso hay que convertirlo.

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-27

    Parámetros:
    texto str: valor recibido del formulario
    minimo int: Valor mínimo permitido.
    maximo int: VAlor máximo permitido.
    nombre str: Nombre del campo, para el mensaje de error

    Salida:
    tuple: (numero, None) si es válido; (None, mensaje_de_error) si no.
    """
    try:
        numero = int(texto)
    except (TypeError, ValueError):
        return None, f"{nombre} debe ser un número entero."
    if not minimo <= numero <= maximo:
        return None, f"{nombre} debe estar entre {minimo} y {maximo}."
    return numero, None


def flash_errores(errores):
    """
    Muestra cada error como mensaje flash de categoría "error".

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-27

    Parámetros:
    errores (list): Mensajes de error.

    Salida:
    None
    """
    for error in errores:
        flash(error, "error")


@app.route("/")
def index():
    """
    Redirige a la vista principal de dispositivos.

    Autor:Cesar Leonardo Falcon Hernandez
    Fecha de creación:2026-11-23

    Parámetros:
    Ninguno (ruta GET "/").

    Salida:
    Response: Redirección HTTP a /dispositivos.
    """
    return redirect(url_for("vista_dispositivos"))


@app.route("/dispositivos", methods=["GET", "POST"])
def vista_dispositivos():
    """
    Página HTML de dispositivos: info local, escaneo, inventario,
    configuración IP simulada, tráfico y reportes.

    Autor:Cesar Leonardo Falcon Hernandez
    Fecha de creación:2026-11-23

    Parámetros:
    Ninguno (lee request.form en POST y request.args en GET).

    Salida:
    str | Response: HTML renderizado (GET) o redirección tras un POST.
    """
    info_red = obtener_info_red()

    if request.method == "POST":
        accion = request.form.get("accion", "")

        #cada formulario se valida antes de ejecutar la acción.
        if accion == "guardar_dispositivo":
            elegidos = request.form.getlist("campos")
            validos = list(GRUPOS_CAMPOS) + ["comando_red"]

            if not elegidos:
                flash("Selecciona al menos un grupo de datos para guardar.", "error")
            elif any(grupo not in validos for grupo in elegidos):
                flash("Se recibió un grupo de datos no válido.", "error")
            else:
                grupos_info = [g for g in elegidos if g in GRUPOS_CAMPOS]
                if grupos_info:
                    guardar_info_dispositivo(grupos=grupos_info)
                if "comando_red" in elegidos:
                    guardar_comando_red()
                flash("Información del dispositivo guardada en Network_Logs.jsonl", "ok")

        elif accion == "escanear":
            cantidad, error = leer_entero(
                request.form.get("cantidad"), 1, 254, "La cantidad de hosts"
            )
            if error:
                flash(error, "error")
            else:
                resultado = escanear_red(
                    cantidad,
                    rango=request.form.get("rango", ""),
                    ping_real=request.form.get("ping_real") == "on",
                )
                if not resultado["ok"]:
                    flash_errores(resultado["errores"])
                else:
                    flash(
                        f"Escaneo: {resultado['probados']} probados, "
                        f"{len(resultado['hosts'])} respondieron y se guardaron, "
                        f"{resultado['descartados']} descartados.",
                        "ok",
                    )

        elif accion == "configurar_ip":
            resultado = configurar_ip_simulada(
                interfaz=request.form.get("interfaz", "Ethernet"),
                nueva_ip=request.form.get("nueva_ip", "192.168.1.50"),
                mascara=request.form.get("mascara", "255.255.255.0"),
                gateway=request.form.get("gateway", "192.168.1.1"),
            )
            if resultado["ok"]:
                flash("Simulación de IP completada (NO se cambió la red real).", "ok")
            else:
                flash_errores(resultado["errores"])

        elif accion == "simular_trafico":
            cantidad, error = leer_entero(
                request.form.get("cantidad_eventos"), 1, 1000, "La cantidad de eventos"
            )
            if error:
                flash(error, "error")
            else:
                simular_trafico(cantidad)
                bloqueados = leer_logs_bloqueados(imprimir=False)
                flash(
                    f"Se generaron {cantidad} eventos. Bloqueados en el log: {len(bloqueados)}.",
                    "ok",
                )

        else:
            flash("Acción no reconocida.", "error")

        return redirect(url_for("vista_dispositivos"))

    buscar_ip = request.args.get("buscar_ip", "")
    inventario = ver_inventario(buscar_ip)
    reportes = obtener_reportes()

    #eventos BLOQUEADO visibles en la página (los 10 más recientes).
    bloqueados = leer_logs_bloqueados(imprimir=False)

    return render_template(
        "dispositivos.html",
        info_red=info_red,
        inventario=inventario,
        reportes=reportes,
        bloqueados=list(reversed(bloqueados))[:10],
        total_bloqueados=len(bloqueados),
        buscar_ip=buscar_ip,
        grupos_campos=list(GRUPOS_CAMPOS),
    )


@app.route("/incidencias", methods=["GET", "POST"])
def vista_incidencias():
    """
    Página HTML de incidencias: registrar y listar (con filtros).

    Autor:Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    noe (lee request.form en POST y request.args en GET).

    Salida:
    str | Response: HTML renderizado GET o redirección tras un POST.
    """
    if request.method == "POST":
        resultado = registrar_incidencia(
            titulo=request.form.get("titulo", ""),
            descripcion=request.form.get("descripcion", ""),
            estado=request.form.get("estado", "abierta"),
            ip_afectada=request.form.get("ip_afectada", ""),
            prioridad=request.form.get("prioridad", "media"),
        )
        if resultado["ok"]:
            #se muestra el id de la incidencia recién guardada.
            flash(
                f"Incidencia guardada con id {resultado['incidencia']['id']} "
                "en Network_Logs.jsonl",
                "ok",
            )
        else:
            flash_errores(resultado["errores"])
        return redirect(url_for("vista_incidencias"))

    #filtros por query string: /incidencias
    filtro_estado = request.args.get("estado", "")
    if filtro_estado not in ESTADOS_VALIDOS:
        filtro_estado = ""
    palabra = request.args.get("q", "")

    lista = consultar_incidencias(estado=filtro_estado, palabra=palabra)
    return render_template(
        "incidencias.html",
        incidencias=lista,
        estados=ESTADOS_VALIDOS,
        prioridades=PRIORIDADES_VALIDAS,
        filtro_estado=filtro_estado,
        palabra=palabra,
    )














"""
if request.method == "POST":
        accion = request.form.get("accion", "crear")

        if accion == "cambiar_estado":
            res = actualizar_estado_incidencia(
                id_incidencia=request.form.get("id_incidencia", ""),
                nuevo_estado=request.form.get("nuevo_estado", ""),
            )
            if not res["ok"]:
                flash(res["error"], "error")
            else:
                flash(f"Incidencia #{res['id']} actualizada a '{res['estado']}'.", "ok")
            return redirect(url_for("vista_incidencias"))
"""