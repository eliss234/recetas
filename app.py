from flask import Flask, render_template, request, redirect, session, url_for, flash
import mysql.connector
from flask_session import Session
from werkzeug.security import generate_password_hash

app = Flask(__name__)

# Configuración de la sesión
app.secret_key = 'tu_clave_secreta_aqui'
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)

# Configuración de la base de datos

db_config = {
    'host': 'localhost',
    'user': 'saol',
    'password': 'saol_dulcery',
    'database': 'formulario',  # nombre de la base de recetas
}

conn = mysql.connector.connect(
    host="localhost",
    user="saol",
    password="saol_dulcery",
    database="formulario",
)
cursor = conn.cursor()
# Conexión inicial con la base de datos





@app.route('/malteadas')
def malteadas():
    return render_template('malteadas.html')

@app.route('/galletas')
def galletas():
    return render_template('galletas.html')

@app.route('/postres')
def postres():
    return render_template('postres.html')

@app.route('/tortas')
def tortas():
    return render_template('tortas.html')




@app.route('/favoritos')
def favoritos():
    return render_template('favoritos.html')































# Ruta principal
@app.route('/')
def index():
    return render_template('index.html')

# Funciones auxiliares
def insertar_usuario(nombre, email, contrasena):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO usuarios (nombre, email, contrasena) VALUES (%s, %s, %s)',
            (nombre, email, contrasena)
        )
        conn.commit()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash('Error al insertar el usuario.')
    finally:
        conn.close()

def obtener_usuarios():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute('SELECT id, nombre, email FROM usuarios')
        usuarios = cursor.fetchall()
        return usuarios
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash('Error al obtener los usuarios.')
        return []
    finally:
        conn.close()



@app.route('/formulario')
def formulario():
    return render_template('formulario.html')

@app.route('/procesar_formulario', methods=['POST'])
def procesar_formulario():
    nombre = request.form['nombre']
    email = request.form['email']
    contrasena = request.form['contrasena']
    
 
    if not nombre or not email or not contrasena:
        flash('Todos los campos son obligatorios.')
        return redirect(url_for('formulario'))
    
    insertar_usuario(nombre, email, contrasena)
    return redirect(url_for('exito'))

@app.route('/usuarios')
def mostrar_usuarios():
    usuarios = obtener_usuarios()
    return render_template('usuarios.html', usuarios=usuarios)

@app.route('/eliminar_usuario/<int:id>', methods=['POST'])
def eliminar_usuario(id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM usuarios WHERE id = %s', (id,))
        conn.commit()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash('Error al eliminar el suario.')
    finally:
        conn.close()
    return redirect(url_for('mostrar_usuarios'))






#Rutas para actualizar usuarios 
@app.route('/actualizar_usuario/<int:id>', methods=['GET'])
def mostrar_formulario_actualizar_usuario(id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute('SELECT nombre, email FROM usuarios WHERE id = %s', (id,))
        usuario = cursor.fetchone()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash('Error al obtener los recetas del usuario.')
        usuario = None
    finally:
        conn.close()

    if usuario:
        return render_template('actualizar_usuario.html', id=id, nombre=usuario[0], email=usuario[1])
    else:
        return redirect(url_for('mostrar_usuarios'))
    
@app.route('/actualizar_usuario/<int:id>', methods=['POST'])
def actualizar_usuario(id):
    nuevo_nombre = request.form['nuevo_nombre']
    nuevo_email = request.form['nuevo_email']
    nueva_contrasena = request.form['nueva_contrasena']



    if not nuevo_nombre or not nuevo_email or not nueva_contrasena:
        flash('todos los campos son obliatorios.')
        return redirect(url_for('mostrar_formulario_actualizar_usuario', id=id))
    
    try:
        conn =  mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE usuarios SET nombre = %s, email = %s, contrasena = %s WHERE id = %s',
            (nuevo_nombre, nuevo_email, nueva_contrasena, id)
        )
        conn.commit()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash('Error al actualizar usuario.')
    finally:
        conn.close()

    return redirect(url_for('mostrar_usuarios'))







# Ruta de exito
@app.route('/exito')
def exito():
    return render_template('exito.html')



# Rutas para recetas
def insertar_receta(titulo, descripcion, ingredientes, preparacion, decoracion, tips, imagen):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO recetas (titulo, descripcion, ingredientes, preparacion, decoracion, tips, imagen) VALUES (%s, %s, %s, %s, %s, %s, %s)',
            (titulo, descripcion, ingredientes, preparacion, decoracion, tips, imagen)
        )
        conn.commit()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash('Error al insertar la receta.')
    finally:
        conn.close()

        
@app.route('/agregar_recetas', methods=['GET', 'POST'])
def agregar_recetas():
    if request.method == 'POST':
        titulo = request.form['titulo']
        descripcion = request.form['descripcion']
        ingredientes = request.form['ingredientes']
        preparacion = request.form['preparacion']
        decoracion = request.form['decoracion']
        tips = request.form['tips']
        imagen = request.form['imagen']

        if not titulo or not descripcion or not ingredientes or not preparacion or not decoracion or not imagen:
            flash('Todos los campos son obligatorios.')
            return redirect(url_for('agregar_recetas'))

        insertar_receta(titulo, descripcion, ingredientes, preparacion, decoracion, tips, imagen)
        return redirect(url_for('recetas'))  # Redirige a la lista de recetas

    return render_template('agregar_recetas.html')

@app.route('/recetas')
def recetas():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM recetas")
        recetas = cursor.fetchall()
        return render_template('recetas.html', recetas=recetas)
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash('Error al obtener las recetas.')
        return redirect(url_for('index'))
    finally:
        conn.close()

# Otras rutas (ejemplo, eliminar receta)
@app.route('/eliminar_recetas/<int:id>', methods=['POST'])
def eliminar_recetas(id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM recetas WHERE id = %s', (id,))
        conn.commit()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash('Error al eliminar la recetas.')
    finally:
        conn.close()
    return redirect(url_for('recetas'))








@app.route('/actualizar_recetas/<int:id>', methods=['GET'])
def mostrar_formulario_actualizar_recetas(id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute('SELECT titulo, descripcion, ingredientes, preparacion, decoracion, tips  FROM recetas WHERE id = %s', (id,))
        usuario = cursor.fetchone()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash('Error al obtener  recetas .')
        usuario = None
    finally:
        conn.close()

    if usuario:
        return render_template('actualizar_recetas.html', id=id, titulo=usuario[0], descripcion=usuario[1], ingredientes=usuario[2], preparacion=usuario[3], decoracion=usuario[4], tips=usuario[5]   )
    else:
        return redirect(url_for('recetas'))
    



@app.route('/actualizar_recetas/<int:id>', methods=['POST'])
def actualizar_recetas(id):
    nuevo_titulo = request.form['nuevo_titulo']
    nueva_descripcion = request.form['nueva_descripcion']
    nuevo_ingredientes = request.form['nuevo_ingredientes']
    nueva_preparacion = request.form['nueva_preparacion']
    nueva_decoracion = request.form['nueva_decoracion']
    nuevo_tips = request.form['nuevo_tips']


    if not nuevo_titulo or not nueva_descripcion or not nuevo_ingredientes or not nueva_preparacion  or not nueva_decoracion or not nuevo_tips:
        flash('todos los campos son obliatorios.')
        return redirect(url_for('mostrar_formulario_actualizar_recetas', id=id))
    
    try:
        conn =  mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE recetas SET titulo = %s, descripcion = %s, ingredientes = %s, preparacion = %s, decoracion = %s, tips = %s  WHERE id = %s',
            (nuevo_titulo, nueva_descripcion, nuevo_ingredientes, nueva_preparacion, nueva_decoracion, nuevo_tips, id)
        )
        conn.commit()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash('Error al actualizar recetas.')
    finally:
        conn.close()

    return redirect(url_for('recetas'))
    









#contactenos


@app.route('/contactenos', methods=['GET'])
def contactenos():
    return render_template('contactenos.html')

@app.route('/procesar_contactenos', methods=['POST'])
def procesar_contactenos():
    nombre = request.form['nombre']
    email = request.form['email']
    mensaje = request.form['mensaje']

    if not nombre or not email or not mensaje:
        flash("Todos los campos son obligatorios.")
        return redirect(url_for('contactenos'))

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        # Verificar si el correo ya existe
        cursor.execute("SELECT id FROM mensajes WHERE email = %s", (email,))
        existe = cursor.fetchone()

        if existe:
            flash("Ya has enviado un mensaje, te contestaremos muy pronto.")
        else:
            cursor.execute(
                "INSERT INTO mensajes (nombre, email, mensaje) VALUES (%s, %s, %s)",
                (nombre, email, mensaje)
            )
            conn.commit()
            flash("¡Tu mensaje fue enviado con éxito!")

    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash("Ocurrió un error al enviar tu mensaje.")
    finally:
        conn.close()

    return redirect(url_for('contactenos'))



















# Ruta de cierre de sesión
@app.route('/logout')
def logout():
    session.pop('nombre', None)
    session.pop('email', None)
    return redirect(url_for('index'))

# Iniciar la aplicación
if __name__ == '__main__':
    app.run(debug=True)
