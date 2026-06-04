# -*- coding: utf-8 -*-
{
    # -------------------------------------------------------------------------
    # MÓDULO: Biblioteca Municipal - Extensión de Multas
    # SECCIÓN: Configuración del Sistema (Manifest)
    # 
    # DESCRIPCIÓN:
    # Este manifiesto define un módulo de extensión diseñado bajo el principio de 
    # modularidad. Su objetivo es integrar el sistema de penalizaciones económicas
    # por retraso en las devoluciones, heredando la lógica del módulo base.
    # -------------------------------------------------------------------------
    
    'name': 'Biblioteca: Gestión de Multas',
    'version': '1.0',
    'author': 'Tu Nombre/Empresa',
    'license': 'LGPL-3',
    'category': 'Services/Library',
    
    # ARQUITECTURA DE DEPENDENCIAS:
    # 'biblioteca': Indica que este módulo requiere y extiende el módulo principal.
    # 'web': Necesario para componentes avanzados de la interfaz de usuario.
    'depends': ['base', 'web', 'biblioteca'],  

    # CARGA DE RECURSOS DE EXTENSIÓN:
    'data': [
        # 1. Seguridad: Permisos específicos para el nuevo modelo de pagos.
        'security/ir.model.access.csv',
        
        # 2. Configuración: Secuencia numérica para folios de multas (MULTA-00001).
        'data/secuencia_multas.xml',
        
        # 3. Vistas Propias: Interfaz para el registro de pagos de multas.
        'views/pago_multa_views.xml',
        
        # 4. Herencia de Vistas (UI Inheritance): Inyección de campos y botones 
        # en las vistas existentes del módulo 'biblioteca'.
        'views/prestamo_inherit_views.xml',
        
        # 5. Reportes: Generación de documentos PDF para cobranza y resumen de deuda.
        'reports/multas_report.xml',
    ],

    # CONFIGURACIÓN DE DESPLIEGUE
    'installable': True,    # Módulo disponible para instalación.
    'application': False,   # Se considera un complemento (add-on), no una app independiente.
}
