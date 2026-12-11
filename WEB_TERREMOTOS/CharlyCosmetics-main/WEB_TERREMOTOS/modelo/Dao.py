import datetime
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import BLOB, Column, Date, Float, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship
from werkzeug.security import generate_password_hash, check_password_hash
db = SQLAlchemy()


# Modelo ORM para la tabla 'categorias': agrupa los cosméticos en el catálogo
class Categoria(db.Model):
    __tablename__ = 'categorias'
    idCategoria = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(60), nullable=False)
    status = Column(String(20), nullable=False, default='Activo')
    def consultaGeneral(self):
        return Categoria.query.all()
    # Traemos solo categorías activas para llenar el menú/barra de filtros del catálogo
    # y no mostrar categorías desactivadas al cliente
    def consultarActivas(self):
        return Categoria.query.filter_by(status='Activo').all()

    def consultaIndividual(self, id):
        return Categoria.query.get(id)

    def agregar(self):
        db.session.add(self)
        db.session.commit()

    def editar(self):
        db.session.merge(self)
        db.session.commit()

    def eliminacionLogica(self, id):
        cat = self.consultaIndividual(id)
        if cat:
            cat.status = 'Inactivo'
            db.session.commit()


# Modelo ORM para la tabla 'productos': almacena catálogo, precios, stock e imagen
class Producto(db.Model):
    __tablename__ = 'productos'
    idProducto = Column(Integer, primary_key=True, autoincrement=True)
    # Llave foránea hacia 'categorias' para saber a qué colección pertenece cada producto
    idCategoria = Column(Integer, ForeignKey('categorias.idCategoria'), nullable=True)
    Nombre = Column(String(80), nullable=False)
    Descripcion = Column(Text)
    # Se usa Numeric(10, 2) para manejar dinero con exactitud decimal sin redondeos raros de float
    precio = Column('PrecioVenta', Numeric(10, 2), nullable=False)
    Existencia = Column('Stock', Integer, nullable=False, default=0)
    Especificacion = Column(Text)
    foto = Column(BLOB)
    status = Column(String(20), default='Activo')

    # Relación bidireccional para leer prod.categoria.nombre en plantillas y cat.productos desde categoría
    categoria = relationship('Categoria', backref='productos', lazy='select')

    def busquedaxnombre(self, nombre):
        return Producto.query.filter_by(Nombre=nombre).first()

    def consultaGeneral(self):
        return Producto.query.all()

    # Traemos todos los productos activos para el catálogo general o el panel de administración
    def consultaActivos(self):
        return Producto.query.filter_by(status='Activo').all()

    # Filtramos productos activos por idCategoria para que al elegir una colección solo salgan
    # los productos disponibles de esa categoría
    def consultarProductosPorCategoria(self, idCategoria):
        return Producto.query.filter(
            Producto.idCategoria == idCategoria,
            Producto.status == 'Activo'
        ).all()

    def consultaIndividual(self, id):
        return Producto.query.get(id)

    def consultarImagen(self, id):
        prod = self.consultaIndividual(id)
        return prod.foto if prod else None

    def agregar(self):
        db.session.add(self)
        db.session.commit()

    def editar(self):
        db.session.merge(self)
        db.session.commit()

    def eliminacionLogica(self, id):
        p = self.consultaIndividual(id)
        if p:
            p.status = 'Inactivo'
            db.session.commit()

    def eliminar(self, id):
        p = self.consultaIndividual(id)
        if p:
            db.session.delete(p)
            db.session.commit()


class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'
    idUsuario = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column('NombreCompleto', String(60), nullable=False)
    Rol = Column('Rol', String(15), nullable=False, default='Cliente')
    Direccion = Column('Direccion', String(50))
    telefono = Column('telefono', String(10))
    correo = Column('Email', String(50))
    contraseña = Column('contraseña', String(255))
    foto = Column('foto', BLOB)
    estatus = Column('estatus', String(20), default='Activo')

    # Puente por si alguna plantilla HTML llama a user.Estatus con E mayúscula
    @property
    def Estatus(self):
        return self.estatus

    @Estatus.setter
    def Estatus(self, valor):
        self.estatus = valor

    # Cifrado de contraseñas con pbkdf2:sha256
    @property
    def password(self):
        raise AttributeError('El password no tiene acceso de lectura')

    @password.setter
    def password(self, password):
        self.contraseña = generate_password_hash(password, method='pbkdf2:sha256')

    def validarPassword(self, password):
        if self.contraseña and self.contraseña.startswith('pbkdf2:sha256'):
            return check_password_hash(self.contraseña, password)
        return self.contraseña == password

    # Perfilamiento y Flask-Login
    def is_active(self):
        return self.estatus in ('Activo', 'activo', None, '')

    def get_id(self):
        return str(self.idUsuario)

    def is_admin(self):
        return self.Rol == 'Administrador'

    def is_cliente(self):
        return self.Rol == 'Cliente'

    def is_vendedor(self):
        return self.Rol == 'Vendedor'

    # Autenticación y consultas
    def validar(self, correo, contraseña):
        usuario = Usuario.query.filter_by(correo=correo).first()
        if usuario is not None and usuario.validarPassword(contraseña) and usuario.is_active():
            return usuario
        return None

    def validarCorreoExistente(self, email):
        return Usuario.query.filter_by(correo=email).first() is not None

    def consultaGeneral(self):
        return Usuario.query.all()

    def consultaActivos(self):
        return Usuario.query.filter(
            db.or_(
                Usuario.estatus == 'Activo',
                Usuario.estatus == 'activo',
                Usuario.estatus.is_(None),
                Usuario.estatus == ''
            )
        ).all()

    def busquedaxcorreo(self, correo):
        return Usuario.query.filter_by(correo=correo).first()

    def consultaIndividual(self, id):
        return Usuario.query.get(id)

    def agregar(self):
        db.session.add(self)
        db.session.commit()

    def editar(self):
        db.session.commit()

    def eliminacionLogica(self, id):
        usr = self.consultaIndividual(id)
        if usr:
            usr.estatus = 'Inactivo'
            usr.editar()

    def eliminar(self, id):
        usr = self.consultaIndividual(id)
        if usr:
            db.session.delete(usr)
            db.session.commit()

class Tarjeta(db.Model):
    __tablename__ = 'tarjetas'
    idTarjeta = Column(Integer, primary_key=True, autoincrement=True)
    Numero = Column(String(16), nullable=False)
    Banco = Column(String(30), nullable=False)
    Estatus = Column(Integer, nullable=False, default=1)
    Saldo = Column(Float, nullable=False, default=0.0)
    idUsuario = Column(Integer, ForeignKey('usuarios.idUsuario'), nullable=False)

    def consultaGeneral(self):
        return Tarjeta.query.all()

    def consultaIndividual(self, id):
        return Tarjeta.query.get(id)

    def agregar(self):
        db.session.add(self)
        db.session.commit()

    def editar(self):
        db.session.merge(self)
        db.session.commit()

    def eliminar(self, id):
        tarjeta = self.consultaIndividual(id)
        if tarjeta:
            db.session.delete(tarjeta)
            db.session.commit()

    def eliminacionLogica(self, id):
        tarjeta = self.consultaIndividual(id)
        if tarjeta:
            tarjeta.Estatus = 0
            tarjeta.editar()


# Cabecera del carrito: guarda el total de unidades y fecha ligada al usuario
class Carrito(db.Model):
    __tablename__ = 'carrito'
    idCarrito = Column(Integer, primary_key=True, autoincrement=True)
    NoUnidades = Column('NoUnidades', Integer, nullable=False, default=0)
    Fecha = Column('Fecha', Date, default=datetime.date.today)
    idUsuario = Column('idUsuario', Integer, ForeignKey('usuarios.idUsuario'), nullable=False)
    usuario = relationship('Usuario', backref='carritos', lazy='select')
    # cascade='all, delete-orphan' asegura que si se elimina el carrito se limpien sus detalles
    detalles = relationship(
        'DetalleCarrito',
        backref='carrito',
        lazy='select',
        cascade='all, delete-orphan')
    # Buscamos el último carrito del usuario o creamos uno nuevo si aún no tiene ninguno,
    # para que el usuario siempre tenga un carrito listo al entrar o agregar productos
    @classmethod
    def obtener_o_crear(cls, idUsuario):
        carrito_actual = cls.query.filter_by(idUsuario=idUsuario).order_by(cls.idCarrito.desc()).first()
        if not carrito_actual:
            carrito_actual = cls(idUsuario=idUsuario, NoUnidades=0, Fecha=datetime.date.today())
            db.session.add(carrito_actual)
            db.session.commit()
        return carrito_actual
    # Recalculamos NoUnidades sumando Cantidad de cada detallecarrito para mantener sincronizao
    # el contador del carrito con lo que realmente hay dentro
    def recalcular_unidades(self):
        self.NoUnidades = sum(int(d.Cantidad) for d in self.detalles)
        self.Fecha = datetime.date.today()
        db.session.commit()

# Detalle del carrito: cada fila representa un producto y la cantidad que el usuario quiere llevar
class DetalleCarrito(db.Model):
    __tablename__ = 'detallecarrito'
    idDetalleCarrito = Column(Integer, primary_key=True, autoincrement=True)
    Cantidad = Column('Cantidad', Integer, nullable=False, default=1)
    idProducto = Column('idProducto', Integer, ForeignKey('productos.idProducto'), nullable=False)
    idCarrito = Column('idCarrito', Integer, ForeignKey('carrito.idCarrito'), nullable=False)
    producto = relationship('Producto', backref='detalles_carrito', lazy='select')

    @classmethod
    def consultaIndividual(cls, id):
        return cls.query.get(id)

    # Calculamos el subtotal del renglón multiplicando el precio vigente del producto por su cantidad
    def subtotal(self):
        if self.producto and self.producto.precio is not None:
            return float(self.producto.precio) * int(self.Cantidad)
        return 0.0


# [AGREGADO] Cabecera del pedido: guarda el registro general de una compra ya realizada
# (fecha, monto total pagado, estatus y qué usuario hizo la compra)
class Pedido(db.Model):
    __tablename__ = 'pedidos'
    idPedido = Column(Integer, primary_key=True, autoincrement=True)
    FechaPedido = Column('FechaPedido', Date, nullable=False, default=datetime.date.today)
    Monto = Column('Monto', Numeric(10, 2), nullable=False, default=0.00)
    Estatus = Column('Estatus', Integer, nullable=False, default=1)
    idUsuario = Column('idUsuario', Integer, ForeignKey('usuarios.idUsuario'), nullable=False)

    usuario = relationship('Usuario', backref='pedidos', lazy='select')
    detalles = relationship(
        'DetallePedido',
        backref='pedido',
        lazy='select',
        cascade='all, delete-orphan'
    )


# [AGREGADO] Detalle del pedido: guarda el desglose de cada producto comprado en un pedido
# (precio al momento de comprar, cantidades, comentario y subtotal por producto)
class DetallePedido(db.Model):
    __tablename__ = 'detallepedido'
    idDetallePedido = Column(Integer, primary_key=True, autoincrement=True)
    Precio = Column('Precio', Numeric(10, 2), nullable=False)
    CantidadPedida = Column('CantidadPedida', Integer, nullable=False)
    CantidadEnviada = Column('CantidadEnviada', Integer, nullable=False, default=0)
    CantidadAceptada = Column('CantidadAceptada', Integer, nullable=False, default=0)
    CantidadRechazada = Column('CantidadRechazada', Integer, nullable=False, default=0)
    # Nombre exacto de la columna en la tabla SQL ('Cometario')
    Cometario = Column('Cometario', Text)
    SubTotal = Column('SubTotal', Numeric(10, 2), nullable=False)
    idPedido = Column('idPedido', Integer, ForeignKey('pedidos.idPedido'), nullable=False)
    idProducto = Column('idProducto', Integer, ForeignKey('productos.idProducto'), nullable=False)

    producto = relationship('Producto', backref='detalles_pedido', lazy='select')