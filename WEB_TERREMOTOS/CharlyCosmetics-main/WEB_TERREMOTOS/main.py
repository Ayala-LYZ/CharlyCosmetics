import datetime
from datetime import timedelta
from flask import Flask, Response, flash, redirect, render_template, request, session, url_for
from flask_bootstrap import Bootstrap
from flask_login import LoginManager, current_user, login_required, login_user, logout_user
# Traemos Pedido y DetallePedido del DAO para poder registrar las compras en la base de datos
from modelo.Dao import Carrito, Categoria, DetalleCarrito, DetallePedido, Pedido, Producto, Tarjeta, Usuario, db

app = Flask(__name__)
# Inicializa Flask-Bootstrap para usar sus plantillas base y componentes
bootstrap = Bootstrap(app)

app.config['SQLALCHEMY_DATABASE_URI'] = ('mysql+pymysql://root:EzeCuElePasw900@localhost:3306/cherly_cosmetics')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'CharlyCosmeticsSecretKey'

Login_Manager = LoginManager()
Login_Manager.init_app(app)
Login_Manager.login_view = 'login'
Login_Manager.login_message = 'Por favor, inicia sesión para acceder...'
Login_Manager.login_message_category = 'warning'


@Login_Manager.user_loader
def cargar_usuario(id):
    return Usuario.query.get(int(id))


@app.before_request
def session_request():
    session.permanent = True
    app.permanent_session_lifetime = timedelta(minutes=15)


# Inicio y autenticacion
@app.route('/')
def inicio():
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('menu_principal'))
    msg = ''
    if request.method == 'POST':
        correo = request.form.get('Correo', '').strip()
        contraseña = request.form.get('Contraseña', '').strip()
        if not correo or not contraseña:
            msg = 'Debes de llenar todos los campos'
        else:
            userX = Usuario()
            user = userX.validar(correo, contraseña)
            if user is not None:
                login_user(user)
                session['user_name'] = user.nombre
                return redirect(url_for('menu_principal'))
            else:
                msg = 'Correo o contraseña incorrectos, intenta de nuevo'
    return render_template('login.html', msg=msg)
@app.route('/registrarCliente', methods=['GET','POST'])
def registrarCliente():
    if current_user.is_authenticated:
        return redirect(url_for('menu_principal'))
    msg=''
    if request.method=='POST':
        nom= request.form.get('NombreU','').strip()
        corr = request.form.get('CorreoU','').strip()
        contra = request.form.get('ContrasenaU','').strip()
        dir = request.form.get('DireccionU','').strip() or None
        tel = request.form.get('TelefonoU','').strip() or None

        if not nom or not corr or not contra:
            msg='Por favor, completa todos los campos.'
        else:

            u_check = Usuario()
            if u_check.busquedaxcorreo(corr):
                msg='El correo ya está asociado a una cuenta.'
            else:
                foto_binaria = None
                if 'foto' in request.files and request.files['foto'].filename!='':
                    foto_binaria = request.files['foto'].stream.read()

                #creamos el usuario
                usrNvo = Usuario(
                    nombre = nom,
                    correo = corr, 
                    Direccion = dir,
                    Telefono = tel,
                    estatus = 'Activo',
                    Rol='Cliente',
                    foto = foto_binaria
                )
                usrNvo.password = contra #para activar el cifrado
                usrNvo.agregar()
                flash('Cuenta creada con exito, ya puedes iniciar sesion','success')
                return redirect(url_for('login'))
    return render_template('registrarCliente.html', msg=msg)

#perfil individual
@app.route('/verPerfil/<int:idUsuario>')
@login_required
def verPerfil(idUsuario):
    if current_user.idUsuario!= idUsuario and not current_user.is_admin():#si no tiene ID y no es admin lo regresa al menu
        return redirect(url_for('menu_principal'))
    u = Usuario()
    usr = u.consultaIndividual(idUsuario)
    if not usr:
        flash('Usuario no encontrado.','danger')
        return render_template('bd/verPerfil.html', user=usr)
    tarjetas= Tarjeta.query.filter_by(idUsuario=idUsuario).all()
    return render_template('bd/verPerfil.html', user=usr, tarjetas=tarjetas)
#vista para q el usuario edite sus datos
@app.route('/editarPerfil/<int:idUsuario>', methods=['GET', 'POST'])
@login_required
def editarPerfil(idUsuario):
    if current_user.idUsuario!= idUsuario:
        flash('Solo puedes editar tu propio perfil', 'danger')
        return redirect(url_for('menu_principal'))

    msg=''
    u = Usuario()
    usrM = u.consultaIndividual(idUsuario)
    if not usrM:
        flash('Usuario no encontrado', 'danger')
        return redirect(url_for('menu_principal'))

    if request.method=='POST':
        usrM.nombre= request.form.get('NombreU','').strip()
        usrM.correo= request.form.get('CorreoU','').strip()
        usrM.Direccion= request.form.get('DireccionU','').strip() or None
        usrM.telefono= request.form.get('TelefonoU','').strip() or None
        contraNV = request.form.get('ContrasenaU','').strip()
        if contraNV:
            usrM.password= contraNV
        if 'foto' in request.files and request.files['foto'].filename != '':
            usrM.foto = request.files['foto'].stream.read()
        usrM.editar()
        session['user_name']= usrM.nombre
        flash('Perfil actualizado con exito', 'success')
        return redirect(url_for('verPerfil', idUsuario=usrM.idUsuario))
    return render_template('bd/actualizar_usuario_ind.html', user=usrM, msg=msg)

"""u_check = Usuario()
        if corr!= usrM.correo and u_check.busquedaxcorreo(corr):
            msg='Ese correo ya está en uso.'
        else:
            usrM.nombre = nom
            usrM.correo = corr

            if contraNV and contraNV.strip()!='':
                usrM.password = contraNV
            if 'foto' in request.files and request.files['foto'].filename!='':
                usrM.foto=request.files['foto'].stream.read()
            usrM.editar()

            session['user_name']=usrM.nombre
            return redirect(url_for('verPerfil', idUsuario=usrM.idUsuario))
    return render_template('bd/actualizar_usuario_ind.html', user=usrM, msg=msg)
"""

@app.route('/agregarMiTarjeta', methods=['GET','POST'])
@login_required
def agregarMiTarjeta():
    num = request.form.get('NumeroT','').strip()
    banco = request.form.get('BancoT','').strip()
    saldo = request.form.get('SaldoT','0').strip()

    if len(num)!=16 or not num.isdigit():
        flash('El numero de tarjeta debe ser exactamente de 16 digitos.', 'danger')
        return redirect(url_for('verPerfil', idUsuario=current_user.idUsuario))
    nueva_tarjeta = Tarjeta(
        Numero=num,
        Banco=banco,
        Saldo=float(saldo) if saldo else 1000.0,
        Estatus=1,
        idUsuario=current_user.idUsuario
    )
    nueva_tarjeta.agregar()
    flash('Tarjeta agregada con exito.', 'success')
    return redirect(url_for('verPerfil', idUsuario=current_user.idUsuario))

@app.route('/Logout')
@login_required
def Logout():
    logout_user()
    session.clear()
    return redirect(url_for('login'))


@app.route('/menuPrincipal')
@login_required
def menu_principal():
    return render_template('menuPrincipal.html')


# Catálogo por categoría: usamos Categoria.consultarActivas() para pintar los botones de filtro
# y Producto.consultarProductosPorCategoria() o Producto.consultaActivos() según si se eligió categoría
@app.route('/catalogo')
@app.route('/catalogo/<int:idCategoria>')
def catalogo(idCategoria=None):
    cat_dao = Categoria()
    prod_dao = Producto()
    categorias = cat_dao.consultarActivas()

    categoria_actual = None
    if idCategoria:
        categoria_actual = cat_dao.consultaIndividual(idCategoria)
        productos = prod_dao.consultarProductosPorCategoria(idCategoria)
    else:
        productos = prod_dao.consultaActivos()

    return render_template(
        'catalogo.html',
        categorias=categorias,
        productos=productos,
        categoria_actual=categoria_actual
    )


@app.route('/producto/<int:Id>')
def detalleProd(Id):
    p = Producto()
    prod = p.consultaIndividual(Id)
    if prod:
        return render_template('bd/detalleProd.html', prod=prod)
    flash('Producto no encontrado', 'danger')
    return redirect(url_for('catalogo'))


# Ver carrito: obtenemos o creamos el carrito del usuario logueado y sumamos el subtotal de cada detalle
# para mostrar el total general en prodsCarrito.html
@app.route('/verCarrito')
@login_required
def verCarrito():
    carrito = Carrito.obtener_o_crear(current_user.idUsuario)
    total = sum(d.subtotal() for d in carrito.detalles)
    return render_template(
        'carrito/prodsCarrito.html',
        carrito=carrito,
        deseos=carrito.detalles,
        total=total
    )


# Agregar al carrito: consultamos el producto, validamos que esté activo y que haya Existencia
# suficiente; si ya estaba en detallecarrito sumamos cantidad, si no creamos un detalle nuevo
@app.route('/agregarCarrito/<int:idProducto>', methods=['GET', 'POST'])
@login_required
def agregarCarrito(idProducto):
    prod = Producto().consultaIndividual(idProducto)
    if not prod or prod.status != 'Activo':
        flash('El producto no está disponible.', 'danger')
        return redirect(url_for('catalogo'))

    cantidad = 1
    if request.method == 'POST':
        try:
            cantidad = int(request.form.get('cantidad', 1))
        except ValueError:
            cantidad = 1

    if cantidad < 1:
        flash('La cantidad debe ser al menos 1.', 'warning')
        return redirect(url_for('catalogo'))

    carrito = Carrito.obtener_o_crear(current_user.idUsuario)
    detalle = DetalleCarrito.query.filter_by(
        idCarrito=carrito.idCarrito,
        idProducto=idProducto
    ).first()

    nueva_cantidad = (detalle.Cantidad + cantidad) if detalle else cantidad
    if nueva_cantidad > prod.Existencia:
        flash(f'Stock insuficiente para {prod.Nombre}. Disponible: {prod.Existencia}.', 'warning')
        return redirect(request.referrer or url_for('catalogo'))

    if detalle:
        detalle.Cantidad = nueva_cantidad
    else:
        detalle = DetalleCarrito(
            idCarrito=carrito.idCarrito,
            idProducto=idProducto,
            Cantidad=cantidad
        )
        db.session.add(detalle)

    db.session.commit()
    carrito.recalcular_unidades()
    flash(f'"{prod.Nombre}" se agregó a tu carrito.', 'success')
    return redirect(url_for('verCarrito'))


# Actualizar cantidad: verificamos que el detalle pertenezca al usuario actual y no supere el Stock;
# si la cantidad es <= 0 eliminamos el producto del carrito y recalculamos NoUnidades
@app.route('/actualizarCantidadCarrito/<int:idDetalle>', methods=['POST'])
@login_required
def actualizarCantidadCarrito(idDetalle):
    detalle = DetalleCarrito.consultaIndividual(idDetalle)
    if not detalle or detalle.carrito.idUsuario != current_user.idUsuario:
        flash('Elemento del carrito no encontrado.', 'danger')
        return redirect(url_for('verCarrito'))

    try:
        nueva_cant = int(request.form.get('cantidad', 1))
    except ValueError:
        nueva_cant = 1

    carrito = detalle.carrito
    if nueva_cant <= 0:
        db.session.delete(detalle)
        db.session.commit()
        carrito.recalcular_unidades()
        flash('Producto eliminado del carrito.', 'info')
        return redirect(url_for('verCarrito'))

    if nueva_cant > detalle.producto.Existencia:
        flash(f'Solo hay {detalle.producto.Existencia} unidades disponibles de {detalle.producto.Nombre}.', 'warning')
        return redirect(url_for('verCarrito'))

    detalle.Cantidad = nueva_cant
    db.session.commit()
    carrito.recalcular_unidades()
    flash('Cantidad actualizada.', 'success')
    return redirect(url_for('verCarrito'))


# Eliminar del carrito: borramos el renglón del usuario y actualizamos NoUnidades en carrito
@app.route('/eliminarDelCarrito/<int:idDetalle>')
@login_required
def eliminarDelCarrito(idDetalle):
    detalle = DetalleCarrito.consultaIndividual(idDetalle)
    if detalle and detalle.carrito.idUsuario == current_user.idUsuario:
        carrito = detalle.carrito
        db.session.delete(detalle)
        db.session.commit()
        carrito.recalcular_unidades()
        flash('Producto eliminado del carrito.', 'info')
    return redirect(url_for('verCarrito'))


# Vaciar carrito: eliminamos todos los detalles del carrito del usuario y dejamos NoUnidades en 0
@app.route('/vaciarCarrito')
@login_required
def vaciarCarrito():
    carrito = Carrito.obtener_o_crear(current_user.idUsuario)
    for d in list(carrito.detalles):
        db.session.delete(d)
    db.session.commit()
    carrito.recalcular_unidades()
    flash('Tu carrito ha sido vaciado.', 'info')
    return redirect(url_for('verCarrito'))


# [AGREGADO] GET /checkout: traemos el carrito del usuario para verificar que tenga productos,
# calculamos el total en servidor y consultamos las tarjetas activas (Estatus=1) de ese usuario
# para que elija con cuál pagar en checkout.html
@app.route('/checkout', methods=['GET'])
@login_required
def checkout():
    carrito = Carrito.obtener_o_crear(current_user.idUsuario)
    if not carrito.detalles:
        flash('Tu carrito está vacío. Agrega productos antes de comprar.', 'warning')
        return redirect(url_for('catalogo'))
    if not current_user.Direccion or not current_user.telefono:
        flash('Para realizar una compra primedo debes completar tu direccion y telefono.', 'warning')
        return redirect(url_for('editarPerfil', idUsuario=current_user.idUsuario))

    # Traemos solo las tarjetas activas del usuario autenticado para no exponer tarjetas de otros
    tarjetas = Tarjeta.query.filter_by(idUsuario=current_user.idUsuario, Estatus=1).all()
    if not tarjetas:
        flash('Debes registrar una tarjeta activa en tu perfil antes de continuar con la compra.', 'warning')
        return redirect(url_for('verPerfil', idUsuario=current_user.idUsuario))

    # Calculamos el total en Python con los precios de la BD para evitar alteraciones desde el cliente
    total = sum(d.subtotal() for d in carrito.detalles)

    return render_template(
        'carrito/checkout.html',
        carrito=carrito,
        detalles=carrito.detalles,
        total=total,
        tarjetas=tarjetas
    )


# [AGREGADO] POST /finalizarCompra: ejecutamos la compra validando primero tarjeta, saldo y stock;
# luego guardamos Pedido y DetallePedido, descontamos Existencia y Saldo, y vaciamos el carrito
# dentro de una transacción con commit/rollback para mantener la base de datos consistente
@app.route('/finalizarCompra', methods=['POST'])
@login_required
def finalizarCompra():
    carrito = Carrito.obtener_o_crear(current_user.idUsuario)
    if not carrito.detalles:
        flash('Tu carrito está vacío.', 'warning')
        return redirect(url_for('catalogo'))

    # Buscamos la tarjeta elegida verificando que pertenezca al usuario actual y esté activa
    id_tarjeta = request.form.get('idTarjeta')
    tarjeta = Tarjeta.query.filter_by(
        idTarjeta=id_tarjeta,
        idUsuario=current_user.idUsuario,
        Estatus=1
    ).first()

    if not tarjeta:
        flash('Selecciona una tarjeta válida y activa.', 'danger')
        return redirect(url_for('checkout'))

    total = sum(d.subtotal() for d in carrito.detalles)

    # Validamos que el saldo de la tarjeta cubra el monto total antes de hacer cargos
    if float(tarjeta.Saldo) < total:
        flash(
            f'Saldo insuficiente en tu tarjeta {tarjeta.Banco}. Total: ${total:.2f}, Saldo: ${float(tarjeta.Saldo):.2f}.',
            'danger'
        )
        return redirect(url_for('checkout'))

    # Validamos que cada producto siga activo y tenga Existencia suficiente antes de descontar stock
    for d in carrito.detalles:
        prod = d.producto
        if not prod or prod.status != 'Activo' or d.Cantidad > prod.Existencia:
            flash(f'Stock insuficiente o producto no disponible: {prod.Nombre if prod else "Producto"}.', 'danger')
            return redirect(url_for('verCarrito'))

    try:
        # 1. Creamos el registro principal del pedido
        nuevo_pedido = Pedido(
            FechaPedido=request.form.get('FechaPedido') or datetime.date.today(),
            Monto=round(total, 2),
            Estatus=1,
            idUsuario=current_user.idUsuario
        )
        db.session.add(nuevo_pedido)
        # flush() envía el INSERT a la BD para obtener nuevo_pedido.idPedido sin confirmar aún
        db.session.flush()

        # 2. Por cada producto del carrito creamos su DetallePedido y restamos la cantidad al Stock
        for d in carrito.detalles:
            subtotal_renglon = round(d.subtotal(), 2)
            detalle_ped = DetallePedido(
                Precio=d.producto.precio,
                CantidadPedida=d.Cantidad,
                CantidadEnviada=d.Cantidad,
                CantidadAceptada=d.Cantidad,
                CantidadRechazada=0,
                Cometario='Compra realizada desde tienda web',
                SubTotal=subtotal_renglon,
                idPedido=nuevo_pedido.idPedido,
                idProducto=d.idProducto
            )
            db.session.add(detalle_ped)

            # Descontamos del inventario la cantidad comprada
            d.producto.Existencia -= d.Cantidad

        # 3. Cobramos el total descontándolo del Saldo de la tarjeta seleccionada
        tarjeta.Saldo = round(float(tarjeta.Saldo) - total, 2)

        # 4. Vaciamos el carrito porque esos productos ya pasaron a ser un pedido confirmado
        for d in list(carrito.detalles):
            db.session.delete(d)
        carrito.NoUnidades = 0

        # Confirmamos toda la operación en una sola transacción
        db.session.commit()
        flash(f'¡Compra realizada con éxito! Folio de pedido #{nuevo_pedido.idPedido}.', 'success')
        return redirect(url_for('verCarrito'))

    except Exception as e:
        # Si algo truena a mitad, revertimos todo para no dejar cobros o pedidos a medias
        db.session.rollback()
        flash(f'Ocurrió un error al procesar la compra: {str(e)}', 'danger')
        return redirect(url_for('checkout'))

@app.route('/verUsuarios')
@login_required
def verUsuarios():
    if current_user.is_authenticated and current_user.is_admin():
        u = Usuario()
        return render_template('bd/usuarios.html', usuarios=u.consultaActivos())
    return redirect(url_for('menu_principal'))

# CRUD usuarios
@app.route('/usuariosBD')
@login_required
def mostrar_usuarios_BD():
    if current_user.is_authenticated:
        u = Usuario()
        usuariosBD = u.consultaActivos()
        return render_template('bd/mostrarUsuarios.html', usuarios=usuariosBD)
    flash('Acceso denegado, area exclusiva para administradores', 'danger')
    return redirect(url_for('menu_principal'))
@app.route('/AgregarUsuarioBD', methods=['GET', 'POST'])
@login_required
def agregarUsuarioBD():
    if current_user.is_authenticated and current_user.is_admin():
        if request.method == 'POST':
            nom = request.form.get('NombreU')
            u_check = Usuario()
            corr = request.form.get('CorreoU')
            if u_check.busquedaxcorreo(corr):
                flash('El usuario ya existe en el sistema.', 'danger')
                return redirect(url_for('agregarUsuarioBD'))
            contra = request.form.get('ContraseñaU')
            rol = request.form.get('RolU', 'Cliente')
            dir = request.form.get('DireccionU','').strip() or None
            tel = request.form.get('TelefonoU','').strip() or None
            foto_binaria = None
            if 'foto' in request.files and request.files['foto'].filename != '':
                foto_binaria = request.files['foto'].stream.read()
            usrNvo = Usuario(
                nombre=nom,
                correo=corr,
                #contraseña=contra,
                estatus='Activo',
                Rol='Cliente',
                foto=foto_binaria
            )
            usrNvo.password=contra
            usrNvo.agregar()
            flash('Usuario registrado correctamente.', 'success')
            return redirect(url_for('mostrar_usuarios_BD'))
        return render_template('bd/agregarUsuarioBD.html')
    return redirect(url_for('menu_principal'))


@app.route('/actualizarUsuarioBD/<int:id>', methods=['GET', 'POST'])
@login_required
def actualizarUsuarioBD(id):
    if current_user.is_authenticated and current_user.is_admin():
        u = Usuario()
        usrM = u.consultaIndividual(id)
        if not usrM:
            flash('Usuario no encontrado', 'danger')
            return redirect (url_for('mostrar_usuarios_BD'))

        if request.method == 'POST':
            usrM.nombre = request.form.get('NombreU', '').strip()
            usrM.correo = request.form.get('CorreoU','').strip()
            if request.form.get('RolU'):
                usrM.Rol = request.form.get('RolU')
            contraNV = request.form.get('ContraseñaU','').strip()
            if contraNV and contraNV.strip() != '':
                usrM.password = contraNV
            if 'foto' in request.files and request.files['foto'].filename != '':
                usrM.foto = request.files['foto'].stream.read()
            usrM.editar()
            return redirect(url_for('mostrar_usuarios_BD'))
        return render_template('bd/actualizarUsuarios.html', usr=usrM)
    return redirect(url_for('menu_principal'))


@app.route('/EliminarUsuarioBD/<int:id>')
@login_required
def eliminarUsuarioBD(id):
    if current_user.is_authenticated and current_user.is_admin():
        if current_user.idUsuario==id:
            flash('No puedes eliminar tu propia cuenta de administrador', 'warning')
            return redirect(url_for('mostrar_usuarios_BD'))
        u = Usuario()
        u.eliminacionLogica(id)
        flash('Usuario dado de baja', 'info')
        return redirect(url_for('mostrar_usuarios_BD'))
    return redirect(url_for('menu_principal'))


# CRUD productos
@app.route('/prodsBD')
@login_required
def mostrar_productos_BD():
    p = Producto()
    prodsBD = p.consultaActivos()
    return render_template('bd/mostrarProductosBD.html', prods=prodsBD)


@app.route('/AgregarProductoBD', methods=['GET', 'POST'])
@login_required
def agregarProdBD():
    if  current_user.is_authenticated and current_user.is_admin():
        categorias = Categoria().consultarActivas()
        if request.method == 'POST':
            nom = request.form.get('NombreP')
            p_check = Producto()
            if p_check.busquedaxnombre(nom):
                flash('El producto ya existe en el sistema.', 'danger')
                return redirect(url_for('agregarProdBD'))
            precio = float(request.form.get('PrecioP')) if request.form.get('PrecioP') else 0.0
            existencia = int(request.form.get('ExistenciaP')) if request.form.get('ExistenciaP') else 0
            descripcion = request.form.get('DescripcionP')
            especificacion = request.form.get('EspecificacionP')
            id_cat = request.form.get('idCategoriaP')

            foto = None
            if 'foto' in request.files and request.files['foto'].filename != '':
                foto = request.files['foto'].stream.read()

            prodNvo = Producto(
                Nombre=nom,
                precio=precio,
                Existencia=existencia,
                Descripcion=descripcion,
                Especificacion=especificacion,
                idCategoria=int(id_cat) if id_cat else None,
                foto=foto,
                status='Activo'
            )
            prodNvo.agregar()
            return redirect(url_for('mostrar_productos_BD'))

        return render_template('bd/agregarProd.html', categorias=categorias)
    flash('No tiene permisos para agregar productos', 'danger')
    return redirect(url_for('mostrar_productos_BD'))


@app.route('/actualizarProdBD/<int:id>', methods=['GET', 'POST'])
@login_required
def actualizarProductoBD(id):
    if current_user.is_authenticated and current_user.is_admin():
        p = Producto()
        prodM = p.consultaIndividual(id)
        categorias = Categoria().consultarActivas()

        if not prodM:
            return 'Producto no encontrado'

        if request.method == 'POST':
            nom = request.form.get('NombreP')
            prec = request.form.get('PrecioP')
            desc = request.form.get('DescP')
            exis = request.form.get('ExistenciaP')
            id_cat = request.form.get('idCategoriaP')

            if nom:
                prodM.Nombre = nom
            if desc:
                prodM.Descripcion = desc
            if prec and prec.strip() != '':
                prodM.precio = float(prec)
            if exis and exis.strip() != '':
                prodM.Existencia = int(exis)
            if id_cat:
                prodM.idCategoria = int(id_cat)

            if 'foto' in request.files:
                foto_file = request.files['foto']
                if foto_file and foto_file.filename != '':
                    prodM.foto = foto_file.stream.read()

            prodM.editar()
            return redirect(url_for('mostrar_productos_BD'))

        return render_template('bd/actualizarProd.html', prod=prodM, categorias=categorias)
    flash('No tienes perminos para editar productos', 'danger')
    return redirect(url_for('mostrar_productos_BD'))


@app.route('/EliminarProductoBD/<int:Id>')
@login_required
def eliminarProd_Bd(Id):
    if current_user.is_authenticated and current_user.is_admin():
        p = Producto()
        p.eliminacionLogica(Id)
        flash('Producto eliminado', 'info')
        return redirect(url_for('mostrar_productos_BD'))
    flash('No tienes permisos para eliminar productos', 'danger')
    return redirect(url_for('mostrar_productos_BD'))


@app.route('/db/producto/obtenerFoto/<int:idProd>')
def obtenerFoto(idProd):
    producto = Producto()
    img = producto.consultarImagen(idProd)
    if img:
        return Response(img, mimetype='image/jpeg')
    return redirect(url_for('static', filename='0.jpg'))


@app.route('/obtenerFoto/<int:id>')
def obtenerFotoU(id):
    u = Usuario()
    usr = u.consultaIndividual(id)
    if usr and usr.foto:
        return Response(usr.foto, mimetype='image/jpeg')
    return redirect(url_for('static', filename='generic.jpg'))


# CRUD tarjetas
@app.route('/tarjetasBD')
@login_required
def mostrar_tarjetas_BD():
    if current_user.is_authenticated and current_user.is_admin():
        t = Tarjeta()
        tarjetasBD = t.consultaGeneral()
    else:
        tarjetasBD=Tarjeta.query.filter_by(idUsuario=current_user.idUsuario).all
    return render_template('bd/mostrarTarjetas.html', tarjetas=tarjetasBD)


@app.route('/AgregarTarjetaBD', methods=['GET', 'POST'])
@login_required
def agregarTarjetaBD():
    if current_user.is_authenticated and current_user.is_admin():
        if request.method == 'POST':
            num = request.form.get('NumeroT')
            banco = request.form.get('BancoT')
            saldo = request.form.get('SaldoT')
            estatus = request.form.get('EstatusT', 1)
            id_usuario = request.form.get('IdUsuarioT')

            tarNue = Tarjeta(
                Numero=num,
                Banco=banco,
                Saldo=float(saldo),
                Estatus=int(estatus),
                idUsuario=int(id_usuario)
            )
            tarNue.agregar()
            flash('Tarjeta registrada correctamente', 'info')
            return redirect(url_for('mostrar_tarjetas_BD'))

        u = Usuario()
        usuarios = u.consultaActivos()
        return render_template('bd/agregarTarjeta.html', usuarios=usuarios)
    return redirect(url_for('verPerfil', idUsuario=current_user.idUsuario))


@app.route('/actualizarTarjetaBD/<int:id>', methods=['GET', 'POST'])
@login_required
def actualizarTarjetaBD(id):
    if current_user.is_authenticated and current_user.is_admin():
        t = Tarjeta()
        tarN = t.consultaIndividual(id)
        if not tarN:
            return 'Tarjeta no encontrada'
        if request.method == 'POST':
            tarN.Numero = request.form.get('NumeroT')
            tarN.Banco = request.form.get('BancoT')
            tarN.Saldo = float(request.form.get('SaldoT'))
            tarN.Estatus = int(request.form.get('EstatusT'))
            tarN.editar()
            flash('Tarejta actualizada', 'success')
            return redirect(url_for('mostrar_tarjetas_BD'))

        u = Usuario()
        usuarios = u.consultaActivos()
        return render_template('bd/actualizarTarjeta.html', tarjeta=tarN, usuarios=usuarios)
    return redirect(url_for('mostrar_terjetas_BD'))


@app.route('/EliminarTarjetaBD/<int:id>')
@login_required
def eliminarTarjetaBD(id):
    t = Tarjeta()
    tar = t.consultaIndividual(id)
    if tar and (current_user.is_admin() or tar.idUsuario==current_user.idUsuario):
        t.eliminar(id)
        flash('Tarjeta eliminada', 'info')
    else:
        flash('No tienes permiso para eliminar esta tarjeta.', 'danger')
    if current_user.is_admin():
        return redirect(url_for('mostrar_tarjetas_BD'))
    return redirect(url_for('verPerfil', idUsuario=current_user.idUsuario))

@app.errorhandler(404)
def error_404(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def error_500(e):
    return render_template('500.html'), 500


if __name__ == '__main__':
    db.init_app(app)
    app.run(debug=True)