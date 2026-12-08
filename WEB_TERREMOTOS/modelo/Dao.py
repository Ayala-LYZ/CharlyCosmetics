#BD
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, Integer, String, Float, Date, BLOB, ForeignKey, Float, Date
from sqlalchemy.orm import relationship
from flask_login import UserMixin
db=SQLAlchemy()

class Categoria(db.Model):
    __tablename__='CATEGORIAS'
    idCategoria= Column(Integer,primary_key=True)
    nombre = Column(String)
    status = Column(String)
    imagen=Column(BLOB)

    def consultaGeneral(self):
        return self.query.all()
        #return self.query.filter(Categoria.estatus=='Activa').all()

    def consultarActivas(self):
        #return self.query.all()
        return self.query.filter(Categoria.status=='Activo').all()


    def consultaIndividual(self,id):
        return Categoria.query.get(id)

    def consultarImagen(self,id):
        return self.consultaIndividual(id).imagen

    def agregar(self):
        db.session.add(self)
        db.session.commit()

    def editar(self):
        db.session.merge(self)
        db.session.commit()

    def eliminar(self,id):
        cat=self.consultaIndividual(id)
        db.session.delete(cat)
        db.session.commit()

    def eliminacionLogica(self,id):
        cat = self.consultaIndividual(id)
        cat.status='Inactiva'
        cat.editar()


class Producto(db.Model):
    __tablename__ = 'productos'
    idProducto = Column(Integer, primary_key = True)
    Nombre = Column(String(100))
    Descripcion = Column(String(255))
    precio = Column('PrecioVenta',Float)
    Existencia = Column('Stock',Float)
    Especificacion=Column(String(255))
    foto=Column(BLOB)
    status = Column(String)
    def busquedaxnombre(self,nombre):
        return Producto.query.filter_by(Nombre=nombre).first()
    def consultaGeneral(self):
        return self.query.all()
    def consultarProductosPorCategoria(self,idCategoria):
        return self.query.filter(Producto.idCategoria==idCategoria,Producto.status=='Activo').all()
        #return self.query.filter_by(estatus='Activo').all()
    def consultarImagen(self,id):
        return self.consultaIndividual(id).foto
    def consultaIndividual(self, id):
        return Producto.query.get(id)
    def agregar(self):
        db.session.add(self)
        db.session.commit()
    def editar(self):
        db.session.merge(self)
        db.session.commit()
    def eliminacionLogica(self, id):
        p = self.consultaIndividual(id)
        p.status='Inactivo'
        p.editar()
    def eliminar(self, id):
        p = self.consultaIndividual(id)
        if p:
            db.session.delete(p)
            db.session.commit()
    def consultaGeneral(self):
        return self.query.all()
    def consultaActivos(self):
        return self.query.filter_by(status='Activo').all()
    
class Usuario(UserMixin,db.Model):
    __tablename__='usuarios'
    idUsuario=db.Column(Integer, primary_key=True)
    nombre=Column('NombreCompleto',String)
    correo=Column('Email',String)
    contraseña=Column(String)
    Estatus=Column('Estatus',String)
    foto = Column('Foto', BLOB)
    Rol = Column('Rol', String)
    def consultaGeneral(self):
        return self.query.all()
    def consultaActivos(self):
        # Usamos una consulta más flexible para que traiga los 'Activo', nulos o vacíos
        # mientras normalizamos los datos en tu BD.
        return self.query.filter(
            db.or_(
                Usuario.Estatus == 'Activo',
                Usuario.Estatus == 'activo',
                Usuario.Estatus == None,
                Usuario.Estatus == ''
            )
        ).all()
    def busquedaxcorreo(self,correo):
        return Usuario.query.filter_by(correo=correo).first()
    def consultaIndividual(self,id):
        return Usuario.query.get(id)
    def agregar(self):
        db.session.add(self)
        db.session.commit()
    def editar(self):
        db.session.commit()
    def eliminar(self, id):
        usr=self.consultaIndividual(id)
        db.session.delete(usr)
        db.session.commit()
    def eliminacionLogica(self, id):
        usr=self.consultaIndividual(id)
        usr.Estatus='Inactivo'
        usr.editar()
    def get_id(self):
        return str(self.idUsuario)
    def validar(self,correo,contraseña):
        return Usuario.query.filter_by(correo=correo, contraseña=contraseña).first()
    def validar(self, correo, contraseña):
        usuario = Usuario.query.filter_by(correo=correo, contraseña=contraseña).first()
        if usuario is not None and usuario.Estatus == 'Activo':
            return usuario
        return None

class Tarjeta(db.Model):
    __tablename__='tarjetas'
    idTarjeta=Column(Integer, primary_key=True, autoincrement=True)
    Numero= Column(String)
    Banco=Column(String)
    Estatus=Column(Integer)
    Saldo=Column(Float)
    idUsuario=Column(Integer,ForeignKey('usuarios.idUsuario'))

    def consultaGeneral(self):
        return self.query.all()
    
    def consultaIndividual(self,id):
        return Tarjeta.query.get(id)

    def agregar(self):
        db.session.add(self)
        db.session.commit()

    def editar(self):
        db.session.merge(self)
        db.session.commit()

    def eliminar(self,id):
        tarjeta=self.consultaIndividual(id)
        if tarjeta:
            db.session.delete(tarjeta)
            db.session.commit()
    def eliminacionLogica(self,id):
        tarjeta=self.consultaIndividual(id)
        if tarjeta:
            tarjeta.Estatus=0
            tarjeta.editar()

