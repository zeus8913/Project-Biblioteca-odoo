# -*- coding: utf-8 -*-

"""
Módulo: Biblioteca Municipal
Sección: Inicialización de Modelos

Descripción:
Archivo de orquestación encargado de cargar las definiciones de datos 
en el ORM de Odoo. Importa los modelos base, las extensiones de socios 
y los asistentes (wizards) necesarios para la operación del sistema.
"""

# Gestión de entidades principales
from . import autor
from . import libro
from . import prestamo

# Gestión de procesos auxiliares y asistentes
from . import wizard 

# Extensiones de modelos base de Odoo
from . import res_partner
