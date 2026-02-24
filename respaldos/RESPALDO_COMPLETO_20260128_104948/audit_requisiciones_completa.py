from app import app
from src.models.requisiciones import Requisicion
from datetime import datetime

ctx = app.app_context()
ctx.push()

print("=" * 80)
print("🔍 AUDITORÍA DE REQUISICIONES")
print("=" * 80)

# Obtener TODAS las requisiciones ordenadas por ID DESC
reqs = Requisicion.query.order_by(Requisicion.id.desc()).all()

print(f"\n📊 Total de requisiciones: {len(reqs)}\n")

# Verificar la más reciente
if reqs:
    primera = reqs[0]
    ultima = reqs[-1]
    print(
        f"🔴 Más reciente (ID {primera.id}): {primera.numero} - {primera.fecha_solicitud}"
    )
    print(
        f"🟢 Más antigua (ID {ultima.id}): {ultima.numero} - {ultima.fecha_solicitud}"
    )

# Buscar REQ-210126-023 específicamente
print(f"\n🔎 Buscando REQ-210126-023...")
req_2026 = Requisicion.query.filter_by(numero="REQ-210126-023").first()
if req_2026:
    print(
        f"✅ ENCONTRADA: ID {req_2026.id} | {req_2026.numero} | {req_2026.fecha_solicitud}"
    )
else:
    print(f"❌ NO ENCONTRADA")

# Buscar REQ-121125-052 que el usuario dice que falta
print(f"\n🔎 Buscando REQ-121125-052 (la que supuestamente falta)...")
req_faltante = Requisicion.query.filter_by(numero="REQ-121125-052").first()
if req_faltante:
    print(
        f"✅ ENCONTRADA: ID {req_faltante.id} | {req_faltante.numero} | {req_faltante.fecha_solicitud}"
    )
else:
    print(f"❌ NO ENCONTRADA - REQUISICION FALTANTE")

# Mostrar primeros 20 registros con ID para ver la distribución
print(f"\n📋 PRIMEROS 20 REGISTROS (DESC por ID):")
print(f"{'ID':<5} {'Número':<20} {'Solicitante':<30} {'Fecha':<12} {'Estado':<12}")
print("-" * 80)
for i, req in enumerate(reqs[:20]):
    print(
        f"{req.id:<5} {req.numero:<20} {req.solicitante.nombre if req.solicitante else 'N/A':<30} {str(req.fecha_solicitud):<12} {req.estado:<12}"
    )

# Buscar discontinuidades en los IDs
print(f"\n⚠️ VERIFICANDO CONTINUIDAD DE IDs...")
reqs_sorted = sorted(reqs, key=lambda x: x.id)
gaps = []
for i in range(len(reqs_sorted) - 1):
    if reqs_sorted[i + 1].id - reqs_sorted[i].id != 1:
        gaps.append(f"  Salto entre ID {reqs_sorted[i].id} y {reqs_sorted[i+1].id}")

if gaps:
    print(f"❌ Se encontraron SALTOS en IDs:")
    for gap in gaps[:10]:  # Mostrar primeros 10
        print(gap)
else:
    print(f"✅ IDs son consecutivos (sin saltos)")

# Detectar números de requisición duplicados
print(f"\n🔍 VERIFICANDO DUPLICADOS DE NÚMEROS DE REQUISICIÓN...")
numeros = [r.numero for r in reqs]
duplicados = [n for n in set(numeros) if numeros.count(n) > 1]
if duplicados:
    print(f"❌ DUPLICADOS ENCONTRADOS:")
    for dup in duplicados:
        matches = [r for r in reqs if r.numero == dup]
        for m in matches:
            print(f"   ID {m.id}: {dup}")
else:
    print(f"✅ No hay duplicados")

print("\n" + "=" * 80)
