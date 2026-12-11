CREATE DATABASE IF NOT EXISTS charly_cosmetics_db CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE charly_cosmetics_db;

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

DROP TABLE IF EXISTS `carrito`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `carrito` (
  `idCarrito` int NOT NULL AUTO_INCREMENT,
  `NoUnidades` int NOT NULL,
  `Fecha` date DEFAULT NULL,
  `idUsuario` int NOT NULL,
  PRIMARY KEY (`idCarrito`),
  KEY `fk_Carrito_Usuarios1_idx` (`idUsuario`),
  CONSTRAINT `fk_Carrito_Usuarios1` FOREIGN KEY (`idUsuario`) REFERENCES `usuarios` (`idUsuario`),
  CONSTRAINT `chk_nounidades_carrito` CHECK ((`NoUnidades` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `carrito` WRITE;
/*!40000 ALTER TABLE `carrito` DISABLE KEYS */;
INSERT INTO `carrito` VALUES (1,2,'2026-10-26',1),(2,1,'2026-10-27',2),(3,4,'2026-10-28',3),(4,3,'2026-10-29',4),(5,1,'2026-10-30',5),(6,4,'2026-10-31',6),(7,2,'2026-11-01',7),(8,3,'2026-11-01',8),(9,1,'2026-11-02',9),(10,4,'2026-11-02',10);
/*!40000 ALTER TABLE `carrito` ENABLE KEYS */;
UNLOCK TABLES;

DROP TABLE IF EXISTS `detallecarrito`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `detallecarrito` (
  `idDetalleCarrito` int NOT NULL AUTO_INCREMENT,
  `Cantidad` int NOT NULL,
  `idProducto` int NOT NULL,
  `idCarrito` int NOT NULL,
  PRIMARY KEY (`idDetalleCarrito`),
  KEY `fk_DetalleCarrito_Productos1_idx` (`idProducto`),
  KEY `fk_DetalleCarrito_Carrito1_idx` (`idCarrito`),
  CONSTRAINT `fk_DetalleCarrito_Carrito1` FOREIGN KEY (`idCarrito`) REFERENCES `carrito` (`idCarrito`),
  CONSTRAINT `fk_DetalleCarrito_Productos1` FOREIGN KEY (`idProducto`) REFERENCES `productos` (`idProducto`),
  CONSTRAINT `chk_cantidad_detallecarrito` CHECK ((`Cantidad` > 0))
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `detallecarrito` WRITE;
/*!40000 ALTER TABLE `detallecarrito` DISABLE KEYS */;
INSERT INTO `detallecarrito` VALUES (1,3,1,1),(2,2,2,2),(3,6,3,3),(4,3,4,4),(6,12,6,6),(7,3,7,7),(8,7,8,8),(9,8,9,9),(10,5,10,10);
/*!40000 ALTER TABLE `detallecarrito` ENABLE KEYS */;
UNLOCK TABLES;

DROP TABLE IF EXISTS `detallepedido`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `detallepedido` (
  `idDetallePedido` int NOT NULL AUTO_INCREMENT,
  `Precio` decimal(10,2) NOT NULL,
  `CantidadPedida` int NOT NULL,
  `CantidadEnviada` int NOT NULL,
  `CantidadAceptada` int NOT NULL,
  `CantidadRechazada` int NOT NULL,
  `Cometario` text,
  `SubTotal` decimal(10,2) NOT NULL,
  `idPedido` int NOT NULL,
  `idProducto` int NOT NULL,
  PRIMARY KEY (`idDetallePedido`),
  KEY `fk_DetallePedido_Pedidos1_idx` (`idPedido`),
  KEY `fk_DetallePedido_Productos1_idx` (`idProducto`),
  CONSTRAINT `fk_DetallePedido_Pedidos1` FOREIGN KEY (`idPedido`) REFERENCES `pedidos` (`idPedido`),
  CONSTRAINT `fk_DetallePedido_Productos1` FOREIGN KEY (`idProducto`) REFERENCES `productos` (`idProducto`),
  CONSTRAINT `chk_cantidades_detallepedido` CHECK (((`CantidadPedida` > 0) and (`CantidadEnviada` >= 0) and (`CantidadAceptada` >= 0) and (`CantidadRechazada` >= 0))),
  CONSTRAINT `chk_precio_detallepedido` CHECK ((`Precio` > 0))
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `detallepedido` WRITE;
/*!40000 ALTER TABLE `detallepedido` DISABLE KEYS */;
INSERT INTO `detallepedido` VALUES (1,189.50,4,4,4,0,'Enviado correctamente',379.00,1,1),(2,320.00,3,3,3,0,'Enviado correctamente',640.00,2,2),(3,450.00,5,5,4,1,'Defectuoso un producto',900.00,3,3),(4,145.00,1,1,1,0,'Enviado correctamente',290.00,4,4),(6,135.00,9,9,9,0,'Enviado correctamente',270.00,6,6),(7,195.00,12,12,12,0,'Enviado correctamente',390.00,7,7),(8,380.00,2,2,2,0,'Enviado correctamente',760.00,8,8),(9,95.00,6,6,0,6,'Productos defectuosos',190.00,9,9),(10,289.90,8,8,8,0,'Enviado correctamente',579.80,10,10);
/*!40000 ALTER TABLE `detallepedido` ENABLE KEYS */;
UNLOCK TABLES;

DROP TABLE IF EXISTS `pedidos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pedidos` (
  `idPedido` int NOT NULL AUTO_INCREMENT,
  `FechaPedido` date NOT NULL,
  `Monto` decimal(10,2) NOT NULL,
  `Estatus` tinyint NOT NULL,
  `idUsuario` int NOT NULL,
  PRIMARY KEY (`idPedido`),
  KEY `fk_Pedidos_Usuarios1_idx` (`idUsuario`),
  CONSTRAINT `fk_Pedidos_Usuarios1` FOREIGN KEY (`idUsuario`) REFERENCES `usuarios` (`idUsuario`),
  CONSTRAINT `chk_monto_pedido` CHECK ((`Monto` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `pedidos` WRITE;
/*!40000 ALTER TABLE `pedidos` DISABLE KEYS */;
INSERT INTO `pedidos` VALUES (1,'2026-10-01',450.50,1,1),(2,'2026-10-03',1200.00,1,2),(3,'2026-10-05',320.75,1,3),(4,'2026-10-10',2500.00,1,4),(5,'2026-10-12',150.00,1,5),(6,'2026-10-15',890.20,1,6),(7,'2026-10-18',430.40,1,7),(8,'2026-10-20',1650.00,1,8),(9,'2026-10-22',750.00,1,9),(10,'2026-10-25',3100.90,1,10);
/*!40000 ALTER TABLE `pedidos` ENABLE KEYS */;
UNLOCK TABLES;

DROP TABLE IF EXISTS `productos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `productos` (
  `idProducto` int NOT NULL AUTO_INCREMENT,
  `Nombre` varchar(80) NOT NULL,
  `Descripcion` text,
  `PrecioVenta` decimal(10,2) NOT NULL,
  `Stock` int NOT NULL,
  `Especificacion` text,
  `status` varchar(20) DEFAULT 'Activo',
  PRIMARY KEY (`idProducto`),
  CONSTRAINT `chk_precio_venta` CHECK ((`PrecioVenta` > 0)),
  CONSTRAINT `chk_stock_positivo` CHECK ((`Stock` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `productos` WRITE;
/*!40000 ALTER TABLE `productos` DISABLE KEYS */;
INSERT INTO `productos` VALUES (1,'Labial Mate Velvet','Labial de larga duración con acabado terciopelo',1.90,45,'Tono Rojo Pasión, 5ml','Activo'),(2,'Base Líquida Alta Cobertura','Base de maquillaje fluida de cobertura total y larga duración',320.00,30,'Tono Beige Claro, 30ml','Activo'),(3,'Paleta de Sombras Nude','Paleta con 12 tonos en acabados mate y satinado',450.00,15,'Gama de tonos tierra y cálidos','Activo'),(4,'Máscara de Pestañas Volumen Extremo','Rímel a prueba de agua con efecto alargador y volumen',145.00,60,'Color Negro Intenso, 10g','Activo'),(5,'Delineador Líquido Black Pro','Delineador de ojos con punta de fieltro de alta precisión',110.00,50,'Secado rápido, color negro azabache','Activo'),(6,'Rubor en Polvo Compacto','Rubor con textura sedosa de alta pigmentación',135.00,25,'Tono Rosa Durazno, 6g','Activo'),(7,'Iluminador en Polvo Glow','Iluminador facial con efecto destello natural',195.00,35,'Tono Champaña, 8g','Activo'),(8,'Set de Brochas Profesionales','Kit de 10 brochas de cerdas sintéticas ultra suaves',380.00,15,'Incluye estuche organizador','Activo'),(9,'Exfoliante Labial de Fresa','Exfoliante en barra con partículas de azúcar y manteca de karité',95.00,40,'Aroma natural a fresa, 15g','Activo'),(10,'Sérum Facial Hidratante','Sérum con ácido hialurónico y vitamina C',289.90,25,'Frasco con gotero, 30ml','Activo');
/*!40000 ALTER TABLE `productos` ENABLE KEYS */;
UNLOCK TABLES;

DROP TABLE IF EXISTS `tarjetas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tarjetas` (
  `idTarjeta` int NOT NULL AUTO_INCREMENT,
  `Numero` char(16) NOT NULL,
  `Banco` varchar(30) NOT NULL,
  `Estatus` tinyint NOT NULL,
  `Saldo` decimal(10,2) NOT NULL,
  `idUsuario` int NOT NULL,
  PRIMARY KEY (`idTarjeta`),
  UNIQUE KEY `Numero_UNIQUE` (`Numero`),
  KEY `fk_Tarjetas_Usuarios_idx` (`idUsuario`),
  CONSTRAINT `fk_Tarjetas_Usuarios` FOREIGN KEY (`idUsuario`) REFERENCES `usuarios` (`idUsuario`),
  CONSTRAINT `chk_estatus_tarjeta` CHECK ((`Estatus` in (0,1))),
  CONSTRAINT `chk_saldo_no_negativo` CHECK ((`Saldo` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `tarjetas` WRITE;
/*!40000 ALTER TABLE `tarjetas` DISABLE KEYS */;
INSERT INTO `tarjetas` VALUES (1,'4152310029384812','Nu',1,3850544.67,1),(2,'4532189038475623','Nu',1,2200.00,2),(3,'5204193820194857','Citibanamex',1,4500.75,3),(4,'4026381920384756','Santander',1,850.00,4),(5,'5412758930214839','HSBC',1,0.00,5),(6,'4916382019384756','BBVA',1,3100.20,6),(7,'5579382010293847','Banorte',1,950.40,7),(8,'4213381920384756','Nu',1,5400.00,8),(9,'4800381920384756','Santander',1,150.00,9),(10,'5165381920384756','Citibanamex',1,2300.90,10);
/*!40000 ALTER TABLE `tarjetas` ENABLE KEYS */;
UNLOCK TABLES;

DROP TABLE IF EXISTS `usuarios`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuarios` (
  `idUsuario` int NOT NULL AUTO_INCREMENT,
  `NombreCompleto` varchar(60) NOT NULL,
  `Rol` varchar(15) NOT NULL,
  `Direccion` varchar(50) DEFAULT NULL,
  `telefono` varchar(10) DEFAULT NULL,
  `Email` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`idUsuario`),
  CONSTRAINT `chk_rol` CHECK ((`Rol` in (_utf8mb3'Cliente',_utf8mb3'Administrador',_utf8mb3'Vendedor')))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `usuarios` WRITE;
/*!40000 ALTER TABLE `usuarios` DISABLE KEYS */;
INSERT INTO `usuarios` VALUES (1,'Angel Adrian Garcia Martinez','Administrador','Aquiles Serdan #83','3511450609','angelgarcia33@gmail.com'),(2,'Oswaldo Ayala Vazques','Administrador','Altamira Seccion B #64','3512045567','osva67@gmail.com'),(3,'Fatima Carol Alvarez Mendoza','Administrador','Corazon Angel #01','3548056943','colole@gmail.com'),(4,'Ana Paola Camacho Torres','Vendedor','Obsidiana #4','3515982631','PaoPao21@gmail.com'),(5,'Julio Leyva Gonzales','Vendedor','Jotos #44','3511116644','PutoDeGestion@gmail.com'),(6,'Nicolle Cortez Garcia','Vendedor','Ruby #432','3510958821','EsUnaDama@gmail.com'),(7,'Maria Marfil Torres Calderon','Vendedor','Avenida Juarez #53','3515604177','marfilMa2@gmail.com'),(8,'Aaron Temach Gutierrez','Cliente','Mi compa #02N','3522258138','NooMiCompa@gmail.com'),(9,'Antonio zinzin Sanchez','Cliente','Salvador #98','3515065093','zinzin@gmail.com'),(10,'Roberto zunzun Sanchez','Cliente','Marantiales #12','3519674931','zunzun@gmail.com');
/*!40000 ALTER TABLE `usuarios` ENABLE KEYS */;
UNLOCK TABLES;

/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;
/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Crea la tabla categorias para agrupar los productos en el catalogo
CREATE TABLE IF NOT EXISTS categorias (
    idCategoria INT NOT NULL AUTO_INCREMENT,
    nombre VARCHAR(60) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Activo',
    PRIMARY KEY (idCategoria)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Inserta las categorias base de la tienda de cosmeticos
INSERT INTO categorias (nombre, status) VALUES
    ('Labios', 'Activo'),
    ('Rostro', 'Activo'),
    ('Ojos', 'Activo'),
    ('Accesorios y Brochas', 'Activo');

-- Agrega la llave foranea idCategoria en productos para relacionar cada producto con su categoria
ALTER TABLE productos
    ADD COLUMN idCategoria INT NULL AFTER status,
    ADD CONSTRAINT fk_productos_categorias FOREIGN KEY (idCategoria) REFERENCES categorias(idCategoria);

-- Agrega contraseña, foto y estatus a usuarios para que coincida con el modelo de la app
ALTER TABLE usuarios
    ADD COLUMN contraseña VARCHAR(255) NOT NULL DEFAULT '1234' AFTER Email,
    ADD COLUMN foto LONGBLOB NULL AFTER contraseña,
    ADD COLUMN estatus VARCHAR(20) NOT NULL DEFAULT 'Activo' AFTER foto;

-- Asigna categorias iniciales a los productos existentes del catalogo
UPDATE productos SET idCategoria = 1 WHERE idProducto IN (1, 9);
UPDATE productos SET idCategoria = 2 WHERE idProducto IN (2, 6, 7, 10);
UPDATE productos SET idCategoria = 3 WHERE idProducto IN (4, 5);
UPDATE productos SET idCategoria = 4 WHERE idProducto IN (3, 8);

USE charly_cosmetics_db;

ALTER TABLE productos
    ADD COLUMN foto VARCHAR(255) NULL AFTER Especificacion;