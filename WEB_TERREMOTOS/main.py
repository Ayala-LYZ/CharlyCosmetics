from flask import Flask, render_template, request, redirect, url_for, Response, session 
from modelo.Dao import Producto, db, Usuario, Tarjeta
from flask_login import LoginManager, login_user, login_required, current_user, logout_user
from datetime import timedelta
from flask_bootstrap import Bootstrap
app = Flask(__name__)
#Me dio chorrooooooo

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:EzeCuElePasw900@localhost:3306/cherly_cosmetics'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.secret_key='CharlyCosmeticsSecretKey'
Login_Manager=LoginManager()
Login_Manager.init_app(app)
Login_Manager.login_view='login'
Login_Manager.login_message='Por favor, inicia sesion para acceder...'

@Login_Manager.user_loader
def cargar_usuario(id):
    return Usuario.query.get(int(id))
@app.before_request
def session_request():
    session.permanent=True
    app.permanent_session_lifetime=timedelta(minutes=15)

@app.route("/")
def inicio():
    return render_template("index.html")

@app.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('menu_principal'))
    msg=''
    if request.method=='POST':
        correo=request.form.get('Correo','').strip()
        contraseña=request.form.get('Contraseña','').strip()
        if not correo or not contraseña:
            msg='Debes de llenar todos los campos'
        else:
            userX=Usuario()
            user=userX.validar(correo,contraseña)
            if user is not None:
                login_user(user)
                session['user_name']=user.nombre
                return redirect(url_for('menu_principal'))
            else:
                msg='Demonios, correo o contraseña incorrectos, intenta de nuevo'
    return render_template('login.html',msg=msg)
@app.route('/Logout')
@login_required
def Logout():
    logout_user()
    session.clear()
    return redirect(url_for('login'))


@app.route("/menuPrincipal")
@login_required
def menu_principal():
    return render_template("menuPrincipal.html")


@app.route("/producto/<int:Id>")
def detalleProd(Id):
    p = Producto()
    prod = p.consultaIndividual(Id)
    if prod:
        return render_template("bd/detalleProd.html", prod=prod)
    return "Producto no encontrado"

@app.route("/usuariosBD")
def mostrar_usuarios_BD():
    u=Usuario() #este es el read/leer
    usuariosBD=u.consultaActivos()
    return render_template("bd/mostrarUsuariosBD.html", usuarios=usuariosBD) 
@app.route("/AgregarUsuarioBD", methods=["GET","POST"])
def agregarUsuarioBD():
    if request.method=="POST":
        nom=request.form.get("NombreU")
        u_check=Usuario()
        corr=request.form.get("CorreoU")
        if u_check.busquedaxcorreo(corr):
            #
            return "<h3>Error: El usuario ya existe en el sistema</h3><br><a href='/AgregarUsuarioBD'>Regresar</a>"
        contra=request.form.get("ContraseñaU")
        # Procesar la foto por si también se sube al registrar
        foto_binaria = None
        if "foto" in request.files and request.files["foto"].filename != "":
            foto_binaria = request.files["foto"].stream.read()
        usrNvo = Usuario(nombre=nom, correo=corr, contraseña=contra, Estatus='Activo', Rol='Cliente', foto=foto_binaria)
        usrNvo.agregar()
        return redirect(url_for("mostrar_usuarios_BD"))
    return render_template("bd/agregarUsuarioBD.html")

@app.route("/actualizarUsuarioBD/<int:id>", methods=["GET", "POST"])
def actualizarUsuarioBD(id):
    u = Usuario()
    usrM = u.consultaIndividual(id)
    if not usrM:
        return "Usuario no encontrado"

    if request.method == "POST":
        usrM.nombre = request.form.get("NombreU")
        usrM.correo = request.form.get("CorreoU")

        contraNV = request.form.get("ContraseñaU")
        if contraNV and contraNV.strip() != "":
            usrM.contraseña = contraNV
        if "foto" in request.files and request.files["foto"].filename != "":
            usrM.foto = request.files["foto"].stream.read()
        usrM.editar()
        return redirect(url_for("mostrar_usuarios_BD"))
    return render_template("bd/actualizarUsuarios.html", usr=usrM)

@app.route("/EliminarUsuarioBD/<int:id>")
def eliminarUsuarioBD(id):
    u=Usuario()
    u.eliminacionLogica(id)
    return redirect(url_for("mostrar_usuarios_BD"))
@app.route("/prodsBD")
def mostrar_productos_BD():
    p = Producto()
    prodsBD = p.consultaActivos()
    return render_template("bd/mostrarProductosBD.html", prods=prodsBD)

# 2. CREATE (Crear / Agregar producto)
@app.route("/AgregarProductoBD", methods=["GET", "POST"])
def agregarProdBD():
    if request.method == "POST":
        nom = request.form.get("NombreP")
        p_check=Producto()
        if p_check.busquedaxnombre(nom):
            return "<h3>Error: El producto ya existe en el sistema</h3><br><a href='AgregarProductoBD'>Regresar</a>"
        precio = float(request.form.get("PrecioP")) if request.form.get("PrecioP") else 0.0
        existencia = float(request.form.get("ExistenciaP")) if request.form.get("ExistenciaP") else 0.0
        descripcion = request.form.get("DescripcionP")
        especificacion = request.form.get("EspecificacionP") # 1. Capturar la especificación del formulario
        
        # Lectura de la imagen si fue enviada
        foto = None
        if "foto" in request.files and request.files["foto"].filename != "":
            foto = request.files["foto"].stream.read()
            
        prodNvo = Producto()
        prodNvo.Nombre = nom
        prodNvo.precio = precio
        prodNvo.Existencia = existencia
        prodNvo.Descripcion = descripcion
        prodNvo.Especificacion = especificacion # 2. Asignarla al modelo
        prodNvo.foto = foto
        prodNvo.status = 'Activo' # 3. Definir el estatus para que aparezca en la consulta activa
        prodNvo.agregar()
        return redirect(url_for("mostrar_productos_BD"))

    return render_template("bd/agregarProd.html")

    #return render_template("bd/agregarProd.html")
@app.route('/actualizarProdBD/<int:id>', methods=['GET', 'POST'])
def actualizarProductoBD(id):
    p = Producto()
    prodM = p.consultaIndividual(id)

    if not prodM:
        return 'Producto no encontrado'

    if request.method == 'POST':
        # Leemos del formulario
        nom = request.form.get('NombreP')
        prec = request.form.get('PrecioP')
        desc = request.form.get('DescP')
        exis = request.form.get('ExistenciaP')

        # Asignamos respetando mayúsculas/minúsculas de Dao.py
        if nom:
            prodM.Nombre = nom
        if desc:
            prodM.Descripcion = desc
        if prec and prec.strip() != "":
            prodM.precio = float(prec)
        if exis and exis.strip() != "":
            prodM.Existencia = int(exis)

        # Si se subió una foto nueva
        if 'foto' in request.files:
            foto_file = request.files['foto']
            if foto_file and foto_file.filename != '':
                prodM.foto = foto_file.stream.read()

        # Guardar en MySQL
        prodM.editar()
        return redirect(url_for('mostrar_productos_BD'))

    return render_template('bd/actualizarProd.html', prod=prodM) 
"""
@app.route('/actualizarProdBD/<int:id>', methods=['GET', 'POST'])
def actualizarProductoBD(id):
    p = Producto()
    prodM = p.consultaIndividual(id)
    
    if not prodM:
        return 'Producto no encontrado'
        
    if request.method == 'POST':
        prodM.nombre = request.form.get('NombreP')
        prodM.precio = request.form.get('PrecioP')
        prodM.descripcion = request.form.get('DescP')
        prodM.existencia = request.form.get('Existencia')
        prodM.Especificacion = request.form.get('EspecificacionP')
        if prec and prec.strip() != "":
            prodM.precio = float(prec)
            
        if exis and exis.strip() != "":
            prodM.existencia = int(exis)        
        
        if 'foto' in request.files:
            foto = request.files['foto']
            if foto and foto.filename != '':
                prodM.foto = foto.stream.read()      
        prodM.editar()  # Guarda los cambios en la BD
        return redirect(url_for('mostrar_productos_BD'))

    #c1 = Categoria()
    #catsBD = c1.consultarActivas()
    return render_template('bd/actualizarProd.html', prod=prodM)
"""
"""
@app.route("/EliminarProductoBD/<int:Id>")
def eliminarProd_Bd(Id):
    p = Producto()
    pElim = p.consultaIndividual(Id)
    if pElim:
        pElim.eliminacionLogica(Id)
    return redirect(url_for("mostrar_productos_BD"))
"""
@app.route("/EliminarProductoBD/<int:Id>")
def eliminarProd_Bd(Id):
    p=Producto()
    p.eliminacionLogica(Id)
    return redirect(url_for("mostrar_productos_BD"))

@app.route('/db/producto/obtenerFoto/<int:idProd>')
def obtenerFoto(idProd):
    producto = Producto()
    return producto.consultarImagen(idProd)

@app.route("/obtenerFoto/<int:id>")
def obtenerFotoU(id):
    u = Usuario()
    usr = u.consultaIndividual(id)
    if usr and usr.foto:
        return Response(usr.foto, mimetype="image/jpeg") # O image/png según subas
    return "Sin foto", 404

#Tarjeta
@app.route("/tarjetasBD")
def mostrar_tarjetas_BD():
    t=Tarjeta()
    tarjetasBD=t.consultaGeneral()
    return render_template ("bd/mostrarTarjetas.html", tarjetas=tarjetasBD)

@app.route("/AgregarTarjetaBD", methods=["GET", "POST"])
def agregarTarjetaBD():
    if request.method=="POST":
        num=request.form.get("NumeroT")
        banco=request.form.get("BancoT")
        saldo=request.form.get("SaldoT")
        estatus=request.form.get("EstatusT",1)
        id_usuario = request.form.get("IdUsuarioT") #Que te falta la pinche T

        tarNue=Tarjeta(
            Numero=num, Banco=banco, Saldo=float(saldo),
            Estatus=int(estatus), idUsuario=int(id_usuario)
        )
        tarNue.agregar()
        return redirect(url_for("mostrar_tarjetas_BD"))

    #Aqui son los usuarios activos para asociar la tarjeta
    u=Usuario()
    usuarios=u.consultaActivos()
    return render_template("bd/agregarTarjeta.html", usuarios=usuarios)

@app.route("/actualizarTarjetaBD/<int:id>", methods=["GET","POST"])
def actualizarTarjetaBD(id):
    t=Tarjeta()
    tarN=t.consultaIndividual(id)
    if not tarN:#joooo
        return "Tarjeta no encontrada"
    if request.method=="POST":
        tarN.Numero=request.form.get("NumeroT")
        tarN.Banco = request.form.get("BancoT")
        tarN.Saldo = float(request.form.get("SaldoT"))
        tarN.Estatus = int(request.form.get("EstatusT"))
        tarN.editar()
        return redirect(url_for("mostrar_tarjetas_BD"))

    u=Usuario()
    usuarios=u.consultaActivos() 
    return render_template("bd/actualizarTarjeta.html",tarjeta=tarN, usuarios=usuarios)

@app.route("/EliminarTarjetaBD/<int:id>")
def eliminarTarjetaBD(id): #Dale otra vez
    t=Tarjeta()
    t.eliminar(id) #Tambien podemos usar Eliminacion logica
    return redirect(url_for("mostrar_tarjetas_BD"))


@app.errorhandler(404)
def error_404(e):
    return render_template("404.html")

@app.errorhandler(500)
def error_500(e):
    return render_template("500.html")


if __name__ == "__main__":
    db.init_app(app)
    app.run(debug=True)