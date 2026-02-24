from app import app, db
from src.models.usuarios import Usuario
from src.models.inventario import Producto, Categoria, Marca
from src.models.requisiciones import Requisicion
from src.models.compras import OrdenCompra, Proveedor

app.app_context().push()

print(" ESTADÍSTICAS DEL SISTEMA")
print("=" * 60)
print(f" Usuarios: {Usuario.query.count()}")
print(f" Productos: {Producto.query.count()}")
print(f" Requisiciones: {Requisicion.query.count()}")
print(f" Órdenes de Compra: {OrdenCompra.query.count()}")
print(f" Proveedores: {Proveedor.query.count()}")
print(f" Categorías: {Categoria.query.count()}")
print(f" Marcas: {Marca.query.count()}")
