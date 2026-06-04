# -*- coding: utf-8 -*-
from odoo import models, fields, api, _

class BibliotecaLibro(models.Model):
    """
    Modelo: biblioteca.libro
    Descripción: Representa los activos literarios del catálogo. 
    Gestiona metadatos técnicos, disponibilidad de inventario y 
    valoración económica del activo.
    """
    _name = 'biblioteca.libro'
    _description = 'Activo Literario'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name asc'

    # --- ATRIBUTOS DE IDENTIDAD ---

    name = fields.Char(
        string='Título', 
        required=True, 
        tracking=True,
        help="Título oficial de la obra literaria."
    )

    isbn = fields.Char(
        string='ISBN', 
        copy=False,
        help="International Standard Book Number (Identificador único internacional)."
    )

    image_1920 = fields.Image(
        string="Portada", 
        max_width=1920, 
        max_height=1920
    )

    # --- RELACIONES ---

    # Relación Many2one: Vincula el libro con su creador (biblioteca.autor).
    # Este campo es el 'inverse_name' que Odoo busca para la relación One2many en autores.
    autor_id = fields.Many2one(
        'biblioteca.autor', 
        string='Autor', 
        required=True, 
        ondelete='restrict',
        tracking=True
    )

    # --- CLASIFICACIÓN Y ESTADO ---

    categoria = fields.Selection([
        ('novela', 'Novela'),
        ('fantasia', 'Fantasía'),
        ('ciencia_ficcion', 'Ciencia Ficción'),
        ('ensayo', 'Ensayo'),
        ('terror', 'Terror'),
        ('otros', 'Otros'),
    ], string='Categoría', default='otros', tracking=True)

    disponible = fields.Boolean(
        string='Disponible para Préstamo', 
        default=True, 
        tracking=True,
        help="Indicador de inventario: determina si el libro puede ser objeto de un nuevo préstamo."
    )

    state = fields.Selection([
        ('disponible', 'Disponible'),
        ('prestado', 'En Préstamo'),
    ], string='Estado de Inventario', compute='_compute_state', store=True)

    # --- VALORACIÓN ECONÓMICA ---

    currency_id = fields.Many2one(
        'res.currency', 
        string='Moneda', 
        default=lambda self: self.env.company.currency_id
    )

    precio = fields.Monetary(
        string='Precio de Reposición', 
        currency_field='currency_id',
        help="Valor comercial del libro en caso de pérdida o daño."
    )

    descripcion = fields.Html(
        string='Sinopsis', 
        help="Resumen o descripción breve del contenido de la obra."
    )

    # --- LÓGICA DE NEGOCIO ---

    @api.depends('disponible')
    def _compute_state(self):
        """ Sincroniza el estado visual del libro con el booleano operativo de disponibilidad. """
        for record in self:
            record.state = 'disponible' if record.disponible else 'prestado'

    @api.constrains('isbn')
    def _check_isbn_format(self):
        """ 
        Validación técnica: Asegura que el ISBN tenga una estructura mínima. 
        (En proyectos reales aquí se aplicaría validación por algoritmo de control).
        """
        for record in self:
            if record.isbn and len(record.isbn) < 10:
                raise models.ValidationError(_("El ISBN proporcionado no cumple con la longitud mínima requerida."))
