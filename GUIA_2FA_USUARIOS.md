# GUÍA USUARIO: Autenticación de Dos Factores (2FA)

**Versión:** 1.0  
**Fecha:** 8 de Enero 2026  
**Aplicación:** Sistema de Gestión de Almacén PINFRA

---

## Tabla de Contenidos

1. ¿Qué es la Autenticación de Dos Factores?
2. Ventajas de usar 2FA
3. Guía Paso a Paso: Habilitar 2FA
4. Código TOTP: Cómo Funciona
5. Códigos de Recuperación
6. Preguntas Frecuentes (FAQ)
7. Solución de Problemas

---

## 1. ¿Qué es la Autenticación de Dos Factores (2FA)?

La Autenticación de Dos Factores es un método de seguridad que requiere **dos pasos** para acceder a tu cuenta:

- **Paso 1:** Tu contraseña normal (algo que sabes)
- **Paso 2:** Un código de 6 dígitos que genera una aplicación móvil (algo que tienes)

### Por qué es importante
Sin 2FA, si alguien obtiene tu contraseña, puede acceder a tu cuenta. Con 2FA, incluso si alguien tiene tu contraseña, **no puede entrar sin el código TOTP** de tu teléfono.

---

## 2. Ventajas de Usar 2FA

✅ **Mayor Seguridad**
- Tu cuenta está protegida incluso si tu contraseña es comprometida

✅ **Control de Datos Sensibles**
- Nadie puede acceder a información confidencial sin tu código

✅ **Protección de Transacciones**
- Cualquier acción importante en el sistema requiere verificación

✅ **Cumplimiento Normativo**
- Cumple con estándares de seguridad de información (ISO 27001, LGPD)

---

## 3. Guía Paso a Paso: Habilitar 2FA

### Paso 1: Descargar una Aplicación de Autenticación

Elige UNA de estas aplicaciones (todas son gratuitas):

| Aplicación | Disponible en | Descripción |
|-----------|---------------|------------|
| **Google Authenticator** | iOS / Android | Aplicación oficial de Google, la más común |
| **Microsoft Authenticator** | iOS / Android | Alternativa segura de Microsoft |
| **Authy** | iOS / Android / Web | Sincronización en múltiples dispositivos |
| **FreeOTP** | iOS / Android | De código abierto, muy segura |

**Recomendación:** Usa **Google Authenticator** si es tu primera vez.

### Paso 2: Acceder a tu Perfil de Usuario

1. Login en el Sistema de Almacén con tu usuario y contraseña
2. Haz clic en tu nombre de usuario (esquina superior derecha)
3. Selecciona "Configuración de Seguridad"
4. Busca la sección "Autenticación de Dos Factores (2FA)"

### Paso 3: Habilitar 2FA

1. Haz clic en botón "HABILITAR 2FA"
2. **Se generará un código QR** en pantalla
3. Abre tu aplicación de autenticación (Google Authenticator)
4. Haz clic en "+" para agregar una cuenta
5. Selecciona "Escanear código QR"
6. **Apunta tu teléfono al código QR en pantalla**
7. La aplicación mostrará: "Almacén PINFRA" con un código de 6 dígitos

### Paso 4: Verificar la Configuración

1. En la pantalla del navegador, verás un campo "Código TOTP"
2. En tu aplicación móvil, **copia los 6 dígitos** mostrados en "Almacén PINFRA"
3. **Pega el código** en el campo del navegador
4. Haz clic en "VERIFICAR CÓDIGO"

**Si es correcto:**
- Recibirás mensaje: "2FA habilitado exitosamente"
- Se generarán automáticamente **10 códigos de recuperación**

### Paso 5: Guardar los Códigos de Recuperación

**IMPORTANTE:** Los códigos de recuperación son para emergencias.

1. Copia los 10 códigos mostrados en pantalla
2. **Guárdalos en un lugar seguro:**
   - En una hoja de papel en una caja fuerte
   - En un gestor de contraseñas encriptado (KeePass, 1Password)
   - En tu email personal (solo tú debes acceder)

**NUNCA compartas estos códigos con nadie.**

---

## 4. Código TOTP: Cómo Funciona

### ¿Qué es TOTP?

TOTP significa "Time-based One-Time Password" (Contraseña única basada en tiempo).

- **Time-based:** El código cambia cada 30 segundos
- **One-Time:** Solo se puede usar una vez
- **Password:** Es una contraseña válida solo para esos 30 segundos

### Cómo usar tu código TOTP

1. Abre tu aplicación de autenticación (Google Authenticator)
2. Busca "Almacén PINFRA"
3. Verás un código de 6 dígitos con un círculo
4. El círculo se va completando: cuando desaparece, el código expira
5. Copia el código **ANTES de que expire** (tienes ~25 segundos)
6. Pégalo en el campo "Código 2FA" durante login
7. Haz clic en "Verificar"

### Ejemplo Visual

```
┌─────────────────────────────┐
│ Almacén PINFRA              │
│ ├─ 843726     [████░░░░░░] │  <- Código válido
│ ├─ 512943     [░░░░░░░░░░] │  <- Código expirado (no uses)
└─────────────────────────────┘
```

**Nota:** Cada vez que abres login, necesitas el código ACTUAL, no el anterior.

---

## 5. Códigos de Recuperación

### ¿Para qué sirven?

Los códigos de recuperación son para **emergencias** cuando:
- Perdiste tu teléfono
- Cambiaste de teléfono
- La aplicación de autenticación no funciona
- No tienes acceso a internet para sincronizar

### Cómo usar un código de recuperación

Opción 1: Durante login con 2FA requerido
1. Ingresa tu usuario y contraseña
2. En lugar del código TOTP, ingresa un código de recuperación (ej: ABCD-EFGH-IJKL)
3. Haz clic en "Verificar con código de recuperación"
4. El sistema lo validará y te dejará entrar

Opción 2: Contactar administrador
- Si no funcionan tus códigos de recuperación, contacta al área de TI

### Importante sobre Recovery Codes

⚠️ **CRÍTICO:**
- Tienes 10 códigos, cada uno se puede usar **UNA SOLA VEZ**
- Si usas 10 códigos, quedas sin acceso (contaact TI)
- No compartas estos códigos
- Guárdalos de forma segura

---

## 6. Preguntas Frecuentes (FAQ)

### P: ¿Qué pasa si pierdo mi teléfono?

**R:** Tienes dos opciones:

1. **Usando códigos de recuperación:**
   - Usa uno de tus 10 códigos de recuperación para entrar
   - Luego cambia a un nuevo teléfono

2. **Sin códigos de recuperación:**
   - Contacta al área de TI
   - Proporciona datos personales (nombre, cédula, teléfono)
   - Podrán deshabilitar 2FA desde el admin
   - Re-habilita 2FA con tu nuevo teléfono

### P: ¿Puedo usar 2FA en múltiples teléfonos?

**R:** Técnicamente sí, pero **NO es recomendado** por seguridad:
- Cada teléfono debe tener el mismo secreto TOTP
- Si un teléfono es robado, la cuenta está comprometida
- **Recomendación:** Usa 2FA en UN solo teléfono + guarda códigos de recuperación

### P: ¿Se puede deshabilitar 2FA?

**R:** Sí, puedes deshabilitarlo desde "Configuración de Seguridad":
1. Ingresa tu contraseña
2. Confirma un código TOTP actual
3. Haz clic en "Deshabilitar 2FA"
4. Se te pedirá confirmar nuevamente

**Nota:** No se recomienda deshabilitar 2FA. Tu cuenta será menos segura.

### P: ¿Qué pasa si mi teléfono no está sincronizado en hora?

**R:** Si tu teléfono tiene la hora incorrecta, TOTP no funcionará:
- **Solución:** Sincroniza la hora de tu teléfono automáticamente
- Android: Ajustes > Sistema > Hora y Fecha > Hora automática
- iOS: Ajustes > General > Fecha y Hora > Establecer automáticamente

### P: ¿Debo usar 2FA también en otros servicios?

**R:** **¡Sí, definitivamente!** Habilita 2FA en:
- Email (Gmail, Outlook, etc.)
- Redes sociales (Facebook, LinkedIn, etc.)
- Servicios bancarios
- Cualquier cuenta con datos sensibles

---

## 7. Solución de Problemas

### Problema: El código QR no aparece

**Solución:**
1. Recarga la página (F5)
2. Borra cookies del navegador
3. Intenta con otro navegador
4. Contacta a TI si persiste

### Problema: El código TOTP no funciona

**Solución:**
1. Verifica que copiaste los 6 dígitos **correctamente**
2. Verifica que la hora de tu teléfono sea correcta
3. Espera a que aparezca un código nuevo (tienes 30 segundos)
4. Intenta nuevamente con el código nuevo
5. Si falla 5 veces, contacta a TI

### Problema: Olvidé mis códigos de recuperación

**Solución:**
1. Contacta a TI inmediatamente
2. Proporciona identificación (cédula, pasaporte)
3. Ellos pueden generar nuevos códigos
4. **Descárgalos y guárdalos en lugar seguro**

### Problema: Cambié de teléfono

**Solución:**
1. En tu teléfono nuevo, descarga la app de autenticación
2. En el navegador, ve a "Configuración de Seguridad"
3. Haz clic en "Regenerar Código QR"
4. Escanea el nuevo código con tu teléfono nuevo
5. Verifica con un código TOTP nuevo
6. Guarda los nuevos códigos de recuperación

---

## Contactos de Soporte

Si necesitas ayuda:

**Área de Tecnología (TI):**
- Email: soporte.ti@pinfra.com.mx
- Teléfono: +52 (XX) XXXX-XXXX
- Ubicación: Piso 3, Oficina 301

**Horario de atención:** Lunes - Viernes, 8:00 AM - 5:00 PM (Hora Local)

**Para emergencias (Fuera de horario):**
- Llamar a la central de PINFRA y solicitar "TI de Emergencia"

---

## Seguridad y Mejores Prácticas

### ✅ LO QUE DEBES HACER

1. ✅ Mantén tu teléfono seguro y protegido
2. ✅ Guarda tus códigos de recuperación en un lugar seguro
3. ✅ Usa una contraseña fuerte y única
4. ✅ Actualiza tu teléfono y apps regularmente
5. ✅ Habilita 2FA en todas tus cuentas importantes
6. ✅ Si ves algo sospechoso, reporta a TI

### ❌ LO QUE NO DEBES HACER

1. ❌ No compartas tu código TOTP con nadie
2. ❌ No envíes tus códigos de recuperación por email o WhatsApp
3. ❌ No descartes los códigos de recuperación
4. ❌ No uses la misma contraseña en múltiples sitios
5. ❌ No hagas clic en links sospechosos de "verifica tu 2FA"
6. ❌ No desabilites 2FA sin razón válida

---

## Cambios de Política

Esta guía es válida a partir del **8 de Enero de 2026**.

Se recomienda actualizar esta guía cada 6 meses o cuando:
- Cambie la interfaz del sistema
- Se agreguen nuevas apps de autenticación soportadas
- Haya incidentes de seguridad relevantes

---

**Última actualización:** 8 de Enero 2026  
**Próxima revisión:** 8 de Julio 2026  
**Responsable:** Área de Seguridad Informática

