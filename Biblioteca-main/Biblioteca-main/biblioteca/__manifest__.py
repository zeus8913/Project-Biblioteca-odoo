# -*- coding: utf-8 -*-
{
    # -------------------------------------------------------------------------
    # MÓDULO: Biblioteca Municipal
    # SECCIÓN: Configuración del Sistema (Manifest)
    #
    # DESCRIPCIÓN:
    # Archivo de metadatos que define la identidad, dependencias y el orden 
    # de carga de recursos. Controla la instalación y la visibilidad del 
    # módulo en el ecosistema de Odoo.
    # -------------------------------------------------------------------------

    'name': 'Biblioteca Municipal',
    'version': '1.0',
    'author': 'Tu Nombre/Empresa',
    'category': 'Services/Library',
    'summary': 'Gestión integral de libros, socios, préstamos y penalizaciones.',
    
    # DEPENDENCIAS: Requisitos funcionales base.
    # 'mail' es indispensable para el sistema de Chatter y mensajería.
    'depends': ['base', 'mail'],
    
    'license': 'LGPL-3',

    # CARGA DE DATOS: El orden es crítico para la integridad referencial.
    'data': [
        # 1. Seguridad: Definición de grupos y reglas de acceso (RBAC).
        'security/biblioteca_security.xml',
        'security/ir.model.access.csv',
        
        # 2. Datos Técnicos: Secuencias y procesos automáticos (Crons).
        'data/secuencia.xml',
        'data/cron_data.xml',
        
        # 3. Datos Maestros: Catálogo inicial de autores y libros.
        'data/biblioteca_demo.xml',
        
        # 4. Interfaces de Usuario (UI): Wizards y vistas principales.
        'views/wizard_views.xml',
        'views/libro_views.xml',
        'views/autor_views.xml',
        'views/prestamo_views.xml',
        'views/res_partner_views.xml',
        
        # 5. Salidas: Reportes PDF y menús de navegación.
        'reports/prestamo_report.xml',
        'views/menu.xml',  
    ],

    # CONFIGURACIÓN DE INSTALACIÓN
    'installable': True,   # Permite que el módulo sea instalado.
    'application': True,   # Lo marca como una aplicación principal en el dashboard.
    'auto_install': False, # Evita la instalación automática como dependencia.
}
