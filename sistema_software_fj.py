"""
Sistema Integral de Gestión de Clientes, Servicios y Reservas
Empresa: Software FJ
Desarrollado para: Fase 4 - Componente Práctico (Prácticas simuladas)
Autor: Mario Nicolás Gómez Duarte
Fecha: 2026-05-27
"""

import logging
import sys
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

# ======================== CONFIGURACIÓN DE LOGS ========================
# Configurar el sistema de logging para registrar eventos y errores
logging.basicConfig(
    filename='sistema_software_fj.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# ======================== EXCEPCIONES PERSONALIZADAS ========================
class SistemaFJError(Exception):
    """Excepción base para el sistema Software FJ."""
    pass

class ClienteInvalidoError(SistemaFJError):
    """Error cuando los datos del cliente no son válidos."""
    pass

class ServicioNoDisponibleError(SistemaFJError):
    """Error cuando el servicio solicitado no está disponible."""
    pass

class ReservaInvalidaError(SistemaFJError):
    """Error cuando la reserva no cumple las condiciones."""
    pass

class DuracionInvalidaError(SistemaFJError):
    """Error cuando la duración es negativa o cero."""
    pass

# ======================== CLASE ABSTRACTA ENTIDAD ========================
class Entidad(ABC):
    """Clase abstracta que representa una entidad general del sistema."""
    
    def __init__(self, id_entidad: str):
        self._id_entidad = id_entidad  # encapsulación
    
    @abstractmethod
    def obtener_descripcion(self) -> str:
        """Método abstracto que debe ser implementado por las subclases."""
        pass
    
    def obtener_id(self) -> str:
        return self._id_entidad

# ======================== CLASE CLIENTE ========================
class Cliente(Entidad):
    """Clase que representa un cliente con validaciones robustas."""
    
    def __init__(self, id_cliente: str, nombre: str, email: str, telefono: str):
        super().__init__(id_cliente)
        self._nombre = self._validar_nombre(nombre)
        self._email = self._validar_email(email)
        self._telefono = self._validar_telefono(telefono)
        logging.info(f"Cliente creado exitosamente: {self._nombre} ({self._id_entidad})")
    
    def _validar_nombre(self, nombre: str) -> str:
        if not nombre or len(nombre.strip()) < 3:
            raise ClienteInvalidoError(f"El nombre debe tener al menos 3 caracteres: '{nombre}'")
        return nombre.strip()
    
    def _validar_email(self, email: str) -> str:
        if not email or '@' not in email or '.' not in email:
            raise ClienteInvalidoError(f"Email inválido: '{email}'")
        return email.strip()
    
    def _validar_telefono(self, telefono: str) -> str:
        if not telefono or len(telefono.strip()) < 7:
            raise ClienteInvalidoError(f"Teléfono inválido: debe tener al menos 7 dígitos: '{telefono}'")
        return telefono.strip()
    
    def obtener_descripcion(self) -> str:
        return f"Cliente: {self._nombre}, Email: {self._email}, Tel: {self._telefono}"
    
    # Getters para encapsulación
    def obtener_nombre(self) -> str:
        return self._nombre
    
    def obtener_email(self) -> str:
        return self._email

# ======================== CLASE ABSTRACTA SERVICIO ========================
class Servicio(Entidad, ABC):
    """Clase abstracta para servicios."""
    
    def __init__(self, id_servicio: str, nombre: str, precio_base: float):
        super().__init__(id_servicio)
        self._nombre = nombre
        self._precio_base = self._validar_precio(precio_base)
    
    def _validar_precio(self, precio: float) -> float:
        if precio < 0:
            raise ValueError(f"El precio no puede ser negativo: {precio}")
        return precio
    
    @abstractmethod
    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        """Calcula el costo del servicio según la duración y parámetros adicionales."""
        pass
    
    @abstractmethod
    def validar_parametros(self, **kwargs) -> bool:
        """Valida los parámetros específicos del servicio."""
        pass
    
    def obtener_descripcion(self) -> str:
        return f"Servicio: {self._nombre} (ID: {self._id_entidad}) - Precio base: ${self._precio_base:.2f}/hora"

# ======================== SERVICIOS CONCRETOS ========================
class ReservaSala(Servicio):
    """Servicio de reserva de salas."""
    
    def __init__(self, id_servicio: str, nombre: str, precio_base: float, capacidad_max: int):
        super().__init__(id_servicio, nombre, precio_base)
        self._capacidad_max = capacidad_max
    
    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        # Sobrecarga: con impuesto o descuento
        impuesto = kwargs.get('impuesto', 0.19)  # 19% por defecto
        descuento = kwargs.get('descuento', 0.0)
        costo = duracion_horas * self._precio_base
        costo_con_impuesto = costo * (1 + impuesto)
        costo_final = costo_con_impuesto * (1 - descuento)
        return round(costo_final, 2)
    
    def validar_parametros(self, **kwargs) -> bool:
        personas = kwargs.get('personas', 0)
        if personas <= 0:
            raise ServicioNoDisponibleError(f"Número de personas inválido: {personas}")
        if personas > self._capacidad_max:
            raise ServicioNoDisponibleError(f"La sala solo tiene capacidad para {self._capacidad_max} personas")
        return True
    
    def obtener_descripcion(self) -> str:
        return f"{super().obtener_descripcion()} - Capacidad: {self._capacidad_max} personas"

class AlquilerEquipo(Servicio):
    """Servicio de alquiler de equipos."""
    
    def __init__(self, id_servicio: str, nombre: str, precio_base: float, requiere_seguro: bool = False):
        super().__init__(id_servicio, nombre, precio_base)
        self._requiere_seguro = requiere_seguro
    
    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        seguro = kwargs.get('seguro', 5000 if self._requiere_seguro else 0)
        costo = duracion_horas * self._precio_base + seguro
        return round(costo, 2)
    
    def validar_parametros(self, **kwargs) -> bool:
        cantidad = kwargs.get('cantidad', 0)
        if cantidad <= 0:
            raise ServicioNoDisponibleError(f"Cantidad de equipos inválida: {cantidad}")
        return True
    
    def obtener_descripcion(self) -> str:
        texto = super().obtener_descripcion()
        if self._requiere_seguro:
            texto += " - Requiere seguro obligatorio"
        return texto

class Asesoria(Servicio):
    """Servicio de asesoría especializada."""
    
    def __init__(self, id_servicio: str, nombre: str, precio_base: float, nivel_experto: str):
        super().__init__(id_servicio, nombre, precio_base)
        self._nivel_experto = nivel_experto
    
    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        # Sobrecarga: con tarifa adicional por nivel
        tarifa_extra = {'junior': 0, 'senior': 0.5, 'experto': 1.0}.get(self._nivel_experto, 0)
        costo = duracion_horas * self._precio_base * (1 + tarifa_extra)
        return round(costo, 2)
    
    def validar_parametros(self, **kwargs) -> bool:
        tema = kwargs.get('tema', '')
        if not tema or len(tema) < 5:
            raise ServicioNoDisponibleError(f"El tema de asesoría es muy corto o vacío: '{tema}'")
        return True
    
    def obtener_descripcion(self) -> str:
        return f"{super().obtener_descripcion()} - Nivel del experto: {self._nivel_experto}"

# ======================== CLASE RESERVA ========================
class Reserva(Entidad):
    """Clase que integra cliente, servicio, duración y estado."""
    
    def __init__(self, id_reserva: str, cliente: Cliente, servicio: Servicio, duracion_horas: float):
        super().__init__(id_reserva)
        self._cliente = cliente
        self._servicio = servicio
        self._duracion = self._validar_duracion(duracion_horas)
        self._estado = "PENDIENTE"
        self._fecha_creacion = datetime.now()
        logging.info(f"Reserva creada: {self._id_entidad} - Cliente: {cliente.obtener_nombre()} - Servicio: {servicio.obtener_descripcion()}")
    
    def _validar_duracion(self, horas: float) -> float:
        if horas <= 0:
            raise DuracionInvalidaError(f"La duración debe ser positiva: {horas} horas")
        if horas > 24:
            raise DuracionInvalidaError(f"La duración máxima es 24 horas: {horas}")
        return horas
    
    def confirmar(self) -> None:
        """Confirma la reserva."""
        if self._estado != "PENDIENTE":
            raise ReservaInvalidaError(f"No se puede confirmar una reserva en estado {self._estado}")
        self._estado = "CONFIRMADA"
        logging.info(f"Reserva {self._id_entidad} confirmada")
    
    def cancelar(self) -> None:
        """Cancela la reserva."""
        if self._estado == "CANCELADA":
            raise ReservaInvalidaError("La reserva ya está cancelada")
        self._estado = "CANCELADA"
        logging.info(f"Reserva {self._id_entidad} cancelada")
    
    def procesar(self, **kwargs) -> dict:
        """Procesa la reserva y calcula costo con manejo de excepciones."""
        try:
            # Validar parámetros del servicio
            self._servicio.validar_parametros(**kwargs)
            
            # Calcular costo (polimorfismo)
            costo = self._servicio.calcular_costo(self._duracion, **kwargs)
            
            self._estado = "PROCESADA"
            resultado = {
                'id_reserva': self._id_entidad,
                'cliente': self._cliente.obtener_nombre(),
                'servicio': self._servicio.obtener_descripcion(),
                'duracion': self._duracion,
                'costo_total': costo,
                'estado': self._estado
            }
            logging.info(f"Reserva {self._id_entidad} procesada exitosamente. Costo: ${costo}")
            return resultado
        except (ServicioNoDisponibleError, DuracionInvalidaError, ValueError) as e:
            # Encadenamiento de excepciones
            error_msg = f"Error al procesar reserva {self._id_entidad}: {str(e)}"
            logging.error(error_msg)
            raise ReservaInvalidaError(error_msg) from e
    
    def obtener_descripcion(self) -> str:
        return f"Reserva {self._id_entidad}: Cliente {self._cliente.obtener_nombre()} - {self._servicio.obtener_descripcion()} - Estado: {self._estado}"

# ======================== FUNCIÓN DE SIMULACIÓN ========================
def simular_operaciones():
    """Simula 10 operaciones (válidas e inválidas) demostrando robustez."""
    
    print("\n" + "="*80)
    print("SISTEMA SOFTWARE FJ - INICIANDO SIMULACIÓN DE 10 OPERACIONES")
    print("="*80 + "\n")
    
    # Lista para almacenar reservas creadas
    reservas = []
    
    # ========== OPERACIÓN 1: CREACIÓN VÁLIDA DE CLIENTE ==========
    print("1. Creando cliente válido...")
    try:
        cliente1 = Cliente("C001", "María Gómez", "maria@email.com", "3001234567")
        print(f"   ✅ {cliente1.obtener_descripcion()}")
    except ClienteInvalidoError as e:
        print(f"   ❌ Error: {e}")
    
    # ========== OPERACIÓN 2: CREACIÓN INVÁLIDA DE CLIENTE (email incorrecto) ==========
    print("\n2. Creando cliente con email inválido...")
    try:
        cliente_invalido = Cliente("C002", "Juan", "correo_sin_arroba", "3109876543")
        print(f"   ✅ {cliente_invalido.obtener_descripcion()}")
    except ClienteInvalidoError as e:
        print(f"   ❌ Error capturado: {e}")
        logging.error(f"Intento fallido de creación de cliente: {e}")
    
    # ========== OPERACIÓN 3: CREACIÓN VÁLIDA DE SERVICIO ==========
    print("\n3. Creando servicio válido (Reserva de Sala)...")
    try:
        sala = ReservaSala("S001", "Sala de Conferencias", 50000, 20)
        print(f"   ✅ {sala.obtener_descripcion()}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # ========== OPERACIÓN 4: CREACIÓN INVÁLIDA DE SERVICIO (precio negativo) ==========
    print("\n4. Creando servicio con precio negativo...")
    try:
        servicio_invalido = ReservaSala("S002", "Sala VIP", -10000, 10)
        print(f"   ✅ {servicio_invalido.obtener_descripcion()}")
    except ValueError as e:
        print(f"   ❌ Error capturado: {e}")
        logging.error(f"Intento fallido de creación de servicio: {e}")
    
    # ========== OPERACIÓN 5: RESERVA VÁLIDA CON CÁLCULO DE COSTO ==========
    print("\n5. Creando reserva válida y procesando...")
    try:
        cliente_valido = Cliente("C003", "Carlos Ruiz", "carlos@email.com", "3205551234")
        servicio_sala = ReservaSala("S003", "Sala Ejecutiva", 75000, 8)
        reserva1 = Reserva("R001", cliente_valido, servicio_sala, 3)
        
        # Procesar con parámetros adicionales
        resultado = reserva1.procesar(personas=5, impuesto=0.19, descuento=0.1)
        print(f"   ✅ Reserva procesada: {resultado}")
        reservas.append(reserva1)
    except ReservaInvalidaError as e:
        print(f"   ❌ Error: {e}")
    
    # ========== OPERACIÓN 6: RESERVA INVÁLIDA (duración negativa) ==========
    print("\n6. Creando reserva con duración negativa...")
    try:
        cliente2 = Cliente("C004", "Ana Martínez", "ana@email.com", "3112223344")
        servicio_alquiler = AlquilerEquipo("S004", "Laptop Gamer", 20000, True)
        reserva_invalida = Reserva("R002", cliente2, servicio_alquiler, -2)
        resultado = reserva_invalida.procesar(cantidad=2, seguro=10000)
        print(f"   ✅ {resultado}")
    except DuracionInvalidaError as e:
        print(f"   ❌ Error capturado (duración inválida): {e}")
        logging.error(f"Intento de reserva con duración negativa: {e}")
    except ReservaInvalidaError as e:
        print(f"   ❌ Error: {e}")
    
    # ========== OPERACIÓN 7: RESERVA INVÁLIDA (parámetros incorrectos) ==========
    print("\n7. Creando reserva con parámetros inválidos (capacidad excedida)...")
    try:
        cliente3 = Cliente("C005", "Luis Fernández", "luis@email.com", "3057778888")
        servicio_sala2 = ReservaSala("S005", "Sala Pequeña", 30000, 5)
        reserva2 = Reserva("R003", cliente3, servicio_sala2, 2)
        # Intentar reservar para 10 personas (capacidad máxima es 5)
        resultado = reserva2.procesar(personas=10)
        print(f"   ✅ {resultado}")
    except ServicioNoDisponibleError as e:
        print(f"   ❌ Error capturado (servicio no disponible): {e}")
        logging.error(f"Reserva fallida por capacidad: {e}")
    except ReservaInvalidaError as e:
        print(f"   ❌ Error: {e}")
    
    # ========== OPERACIÓN 8: RESERVA VÁLIDA (Alquiler de equipo) con finally ==========
    print("\n8. Procesando reserva de alquiler con finally (mostrando limpieza)...")
    try:
        cliente4 = Cliente("C006", "Sofía Reyes", "sofia@email.com", "3179990000")
        servicio_equipo = AlquilerEquipo("S006", "Proyector 4K", 15000, False)
        reserva3 = Reserva("R004", cliente4, servicio_equipo, 5)
        resultado = reserva3.procesar(cantidad=2, seguro=0)
        print(f"   ✅ Reserva procesada: {resultado}")
        reservas.append(reserva3)
    except Exception as e:
        print(f"   ❌ Error: {e}")
    finally:
        print("   🧹 Bloque finally: Limpieza simulada de recursos (ej: cerrar conexiones)")
    
    # ========== OPERACIÓN 9: RESERVA VÁLIDA (Asesoría) con try/except/else ==========
    print("\n9. Procesando reserva de asesoría (con else)...")
    try:
        cliente5 = Cliente("C007", "Jorge Herrera", "jorge@email.com", "3124445566")
        servicio_asesoria = Asesoria("S007", "Asesoría en Python Avanzado", 120000, "senior")
        reserva4 = Reserva("R005", cliente5, servicio_asesoria, 2)
        resultado = reserva4.procesar(tema="Programación orientada a objetos avanzada")
        print(f"   ✅ Reserva procesada: {resultado}")
        reservas.append(reserva4)
    except ServicioNoDisponibleError as e:
        print(f"   ❌ Error en servicio: {e}")
    except ReservaInvalidaError as e:
        print(f"   ❌ Error en reserva: {e}")
    else:
        print("   ➕ Bloque else: No ocurrieron excepciones en el procesamiento de la asesoría")
    
    # ========== OPERACIÓN 10: DEMOSTRACIÓN DE ENCADENAMIENTO DE EXCEPCIONES ==========
    print("\n10. Demostrando encadenamiento de excepciones (error original + contexto)...")
    try:
        cliente6 = Cliente("C008", "Elena Vargas", "elena@email.com", "3187778899")
        servicio_invalido = Asesoria("S008", "Asesoría Básica", 80000, "junior")
        reserva5 = Reserva("R006", cliente6, servicio_invalido, 1)
        # Parámetro 'tema' vacío causará excepción
        resultado = reserva5.procesar(tema="")
        print(f"   ✅ {resultado}")
    except ReservaInvalidaError as e:
        print(f"   ❌ Error final capturado: {e}")
        # Mostrar la causa original (encadenamiento)
        if e.__cause__:
            print(f"      ↳ Causa original: {type(e.__cause__).__name__}: {e.__cause__}")
        logging.error(f"Encadenamiento de excepciones demostrado: {e}")
    
    # ========== RESUMEN FINAL ==========
    print("\n" + "="*80)
    print("RESUMEN DE LA SIMULACIÓN")
    print("="*80)
    print(f"✅ Reservas procesadas exitosamente: {len(reservas)}")
    print("📋 Detalle de reservas exitosas:")
    for res in reservas:
        print(f"   - {res.obtener_descripcion()}")
    print("\n📄 El archivo de logs 'sistema_software_fj.log' contiene el registro detallado")
    print("   de todos los eventos, errores y excepciones ocurridos.\n")

# ======================== PUNTO DE ENTRADA PRINCIPAL ========================
if __name__ == "__main__":
    try:
        simular_operaciones()
    except Exception as e:
        print(f"Error crítico no manejado: {e}")
        logging.critical(f"Error crítico no manejado: {e}", exc_info=True)
    finally:
        print("Sistema Software FJ - Simulación finalizada. Revisar logs para más detalles.")