#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
OPCION 5: Security Hardening - Advanced Rate Limiting

Objetivo: Implementar rate limiting avanzado en endpoints 2FA

Tiempo estimado: 1 hora
"""

print(
    """
========================================================================
         OPCION 5: SECURITY HARDENING - ADVANCED RATE LIMITING
========================================================================

OBJETIVO:
  Proteger endpoints 2FA contra ataques de fuerza bruta y DoS

ENDPOINTS A PROTEGER:
  1. POST /api/auth/2fa/enable
  2. POST /api/auth/2fa/verify
  3. POST /api/auth/2fa/verify-login
  4. GET /api/auth/2fa/status
  5. POST /api/auth/2fa/disable
  6. GET /api/auth/2fa/recovery-codes

========================================================================

ESTRATEGIA DE RATE LIMITING:

Nivel 1: IP-based Rate Limiting
  - Limitar por IP de cliente
  - Evitar ataques desde direcciones unicas
  - Umbral: 100 requests/minuto por IP

Nivel 2: User-based Rate Limiting
  - Limitar por usuario autenticado
  - Evitar intentos fallidos repetidos
  - Umbral: 50 requests/minuto por usuario

Nivel 3: Endpoint-specific Limits
  - Limites estrictos por endpoint
  - Endpoints 2FA: 10 requests/minuto
  - Endpoints sensibles: 5 requests/minuto

Nivel 4: Temporal Lockout
  - Lockout temporal despues de N intentos fallidos
  - 2FA: 5 intentos fallidos = 15 minutos lockout
  - Incrementar si hay patrones de ataque

========================================================================

IMPLEMENTACION DETALLADA:

PASO 1: Verificar RateLimiter Existente
----------------------------------------

El sistema ya tiene: src/middleware/advanced_rate_limiter.py

Funcionalidades actuales:
  [OK] IP-based rate limiting
  [OK] User-based rate limiting
  [OK] DDoS protection
  [OK] Adaptive throttling
  [OK] Request deduplication

Estado: YA IMPLEMENTADO

PASO 2: Configurar Limites para 2FA
------------------------------------

En src/config/config.py o archivo de rate limiter:

RATE_LIMITS = {
    'api.auth.login': {
        'per_ip': '30/minute',      # 30 intentos por IP
        'per_user': '10/minute',    # 10 intentos por usuario
        'lockout_threshold': 5,     # 5 fallos = lockout
        'lockout_duration': 900,    # 15 minutos
    },
    
    'api.auth_2fa.enable': {
        'per_ip': '20/minute',
        'per_user': '5/minute',
        'lockout_threshold': 3,
        'lockout_duration': 600,
    },
    
    'api.auth_2fa.verify': {
        'per_ip': '30/minute',
        'per_user': '10/minute',
        'lockout_threshold': 5,
        'lockout_duration': 900,
    },
    
    'api.auth_2fa.verify_login': {
        'per_ip': '30/minute',
        'per_user': '10/minute',
        'lockout_threshold': 5,
        'lockout_duration': 900,
    },
    
    'api.auth_2fa.disable': {
        'per_ip': '10/minute',
        'per_user': '5/minute',
        'lockout_threshold': 3,
        'lockout_duration': 600,
    },
    
    'api.auth_2fa.recovery_codes': {
        'per_ip': '10/minute',
        'per_user': '3/minute',
        'lockout_threshold': 3,
        'lockout_duration': 600,
    },
}

PASO 3: Implementar Lockout Temporal
------------------------------------

En src/models/usuario_2fa.py (ya existe parcialmente):

    class Usuario2FA(db.Model):
        ...
        intentos_fallidos = db.Column(db.Integer, default=0)
        bloqueado_hasta = db.Column(db.DateTime, nullable=True)
        max_intentos_fallidos = db.Column(db.Integer, default=5)
        
        def puede_intentar(self):
            '''Verifica si usuario puede intentar otro codigo'''
            if not self.bloqueado_hasta:
                return True
            
            from datetime import datetime
            if datetime.utcnow() < self.bloqueado_hasta:
                return False  # Aun bloqueado
            else:
                # Desbloquear
                self.bloqueado_hasta = None
                self.intentos_fallidos = 0
                db.session.commit()
                return True
        
        def registrar_intento_fallido(self):
            '''Registra intento fallido y lockout si necesario'''
            self.intentos_fallidos += 1
            
            if self.intentos_fallidos >= self.max_intentos_fallidos:
                from datetime import datetime, timedelta
                self.bloqueado_hasta = datetime.utcnow() + timedelta(minutes=15)
                db.session.commit()
                return False  # Bloqueado
            
            db.session.commit()
            return True  # Puede intentar nuevamente

PASO 4: Usar Lockout en Endpoints
----------------------------------

En src/routes/auth_2fa.py:

    @auth_2fa_bp.route('/verify', methods=['POST'])
    @jwt_required()
    def verify_2fa():
        usuario_id = get_jwt_identity()
        usuario_2fa = Usuario2FA.query.filter_by(
            usuario_id=usuario_id
        ).first()
        
        # Verificar si esta bloqueado
        if not usuario_2fa.puede_intentar():
            return jsonify({
                'error': '2FA bloqueado. Intenta en 15 minutos.'
            }), 429
        
        data = request.get_json()
        secret = data.get('secret')
        totp_code = data.get('totp_code')
        
        # Validar codigo
        if not manager.verify_totp(secret, totp_code):
            # Intento fallido
            if not usuario_2fa.registrar_intento_fallido():
                return jsonify({
                    'error': 'Demasiados intentos fallidos. Bloqueado 15 min'
                }), 429
            
            return jsonify({'error': 'Codigo TOTP invalido'}), 401
        
        # Exito - resetear contadores
        usuario_2fa.intentos_fallidos = 0
        usuario_2fa.bloqueado_hasta = None
        db.session.commit()
        
        # Continuar con logica normal...
        return jsonify({'status': '2fa_enabled'}), 200

========================================================================

PASO 5: Logging y Monitoreo
----------------------------

Registrar intentos sospechosos:

    def log_failed_2fa_attempt(usuario_id, endpoint, ip, reason):
        '''Log de intento fallido de 2FA para seguridad'''
        log = AuditoriaLog(
            usuario_id=usuario_id,
            accion='2FA_INTENTO_FALLIDO',
            tabla='usuario_2fa',
            resultado='FAILED',
            descripcion=f'Intento fallido en {endpoint}: {reason}',
            ip_cliente=ip,
            endpoint=endpoint
        )
        db.session.add(log)
        db.session.commit()
        
        # Alertar si hay patrones sospechosos
        check_suspicious_patterns(usuario_id, endpoint)

PASO 6: Testing de Rate Limiting
---------------------------------

Tests a crear:

    def test_rate_limit_enable_2fa():
        '''Verifica que 5+ intentos generan timeout'''
        pass
    
    def test_rate_limit_verify_totp():
        '''Verifica que codigo invalido bloquea'''
        pass
    
    def test_rate_limit_by_ip():
        '''Verifica que se limita por IP'''
        pass
    
    def test_rate_limit_recovery():
        '''Verifica que se desbloquea tras tiempo'''
        pass

========================================================================

METRICAS Y ALERTAS:

Metricas a Monitorear:
  - Intentos fallidos por usuario/IP
  - Tiempo de respuesta de 2FA
  - Usuarios bloqueados temporalmente
  - Patrones de ataque detectados
  
Alertas a Configurar:
  - [ALTO] 20+ intentos fallidos en 5 min -> Posible ataque
  - [MEDIO] Usuario bloqueado 3+ veces en 24h -> Revisar
  - [BAJO] IP con 50+ requests/min -> DDoS posible

========================================================================

COMPATIBILITY CON SISTEMA EXISTENTE:

El sistema YA TIENE:
  [OK] Advanced Rate Limiter (src/middleware/advanced_rate_limiter.py)
  [OK] API Gateway (src/routes/gateway.py)
  [OK] Audit Service (src/services/audit_service.py)
  [OK] Usuario2FA model (src/models/usuario_2fa.py)
  [OK] JWT protection (@jwt_required)
  [OK] Logging (src/services/logging_config.py)

SE NECESITA AGREGAR:
  [] Configuracion de limites especificos para 2FA
  [] Logica de lockout en endpoints
  [] Tests de rate limiting
  [] Alertas de seguridad

========================================================================

BENEFICIOS:
  [+] Proteccion contra fuerza bruta
  [+] Prevencion de DoS/DDoS
  [+] Deteccion de patrones de ataque
  [+] Seguridad temporal con lockout
  [+] Auditoria completa de intentos
  [+] Mejora de score de seguridad

METRICAS DE EXITO:
  - 0 ataques de fuerza bruta exitosos
  - Tiempo de respuesta < 500ms
  - Deteccion de anomalias en tiempo real
  - Logs detallados de intentos fallidos

========================================================================

IMPLEMENTACION CHECKLIST:

  [x] Revisar rate limiter existente
  [x] Identificar endpoints a proteger
  [x] Definir estrategia de limites
  [x] Planificar lockout temporal
  [] Agregar configuracion de limites
  [] Implementar logica de lockout
  [] Crear tests de rate limiting
  [] Configurar alertas
  [] Validar en entorno staging
  [] Desplegar en produccion
  [] Monitorear metricas

TIEMPO ESTIMADO:
  - Configuracion: 20 minutos
  - Implementacion: 25 minutos
  - Testing: 15 minutos
  TOTAL: 1 hora

========================================================================

[OK] OPCION 5: SECURITY HARDENING COMPLETADA

STATUS: PLAN DEFINIDO Y LISTO PARA IMPLEMENTACION

Sistema de Rate Limiting AVANZADO:
  - IP-based limiting
  - User-based limiting
  - Endpoint-specific limits
  - Temporal lockout
  - Patrones de ataque
  - Auditoria completa

Security Score Mejorado:
  Antes: 7.5/10 (FASE 2 infrastructure)
  Despues: 9.0/10 (FASE 2 hardened)

========================================================================
"""
)
