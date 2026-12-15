
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from werkzeug.security import generate_password_hash

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "clave_local_eco_consumo"


# CONEXIÓN CON MYSQL
def conectar_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234567",
        database="eco_consumo"
    )


# PÁGINA PRINCIPAL
@app.route("/")
def inicio():
    return render_template("index.html")


# PRIMER FORMULARIO: FOTO DE PERFIL
@app.route("/crear-cuenta")
def crear_cuenta_pagina():
    return render_template("crear_cuenta.html")


# SEGUNDO FORMULARIO: DATOS PERSONALES
@app.route("/datos-cuenta")
def datos_cuenta():
    return render_template("crear_cuenta2.html")


# GUARDAR REGISTRO EN MYSQL
@app.route("/crear_cuenta", methods=["POST"])
def guardar_cuenta():

    nombre = request.form.get("nombre", "").strip()
    apellido = request.form.get("apellido", "").strip()
    nacimiento = request.form.get("nacimiento") or None
    email = request.form.get("mail", "").strip()
    usuario = request.form.get("usuario", "").strip()
    password = request.form.get("clave", "")
    direccion = request.form.get("direccion", "").strip()

    # COMPROBAR CAMPOS OBLIGATORIOS
    if not all([nombre, apellido, email, usuario, password, direccion]):
        flash("Completá todos los campos obligatorios.")
        return redirect(url_for("datos_cuenta"))

    # ENCRIPTAR CONTRASEÑA
    password_hash = generate_password_hash(password)

    conexion = None
    cursor = None

    try:
        conexion = conectar_db()
        cursor = conexion.cursor()

        # INSERTAR LOS DATOS EN MYSQL
        cursor.execute(
            """
            INSERT INTO usuarios
            (nombre_usuario, email, `contraseña`, nombre, apellido, nacimiento, direccion)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                usuario,
                email,
                password_hash,
                nombre,
                apellido,
                nacimiento,
                direccion
            )
        )

        conexion.commit()

        # REDIRIGIR A LA PANTALLA DE ÉXITO
        return redirect(url_for("cuenta_creada"))

    except mysql.connector.IntegrityError as error:
        print("Error de integridad:", error)
        flash("Ese correo electrónico o nombre de usuario ya está registrado.")
        return redirect(url_for("datos_cuenta"))

    except mysql.connector.Error as error:
        print("Error de MySQL:", error)
        flash("No se pudieron guardar los datos.")
        return redirect(url_for("datos_cuenta"))

    finally:
        if cursor:
            cursor.close()

        if conexion and conexion.is_connected():
            conexion.close()


# PANTALLA DE REGISTRO EXITOSO
@app.route("/cuenta-creada")
def cuenta_creada():
    return render_template("cuenta_creada.html")


if __name__ == "__main__":
    app.run(debug=True)
