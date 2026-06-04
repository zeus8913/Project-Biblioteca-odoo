# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class BibliotecaAutor(models.Model):
    """
    Modelo: biblioteca.autor
    Descripción: Administra la entidad de autores literarios con soporte para 
    auditoría (Chatter), métricas de producción y validaciones biográficas.
    """
    _name = 'biblioteca.autor'
    _description = 'Autor de Libros'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name asc'

    # --- ATRIBUTOS DE IDENTIDAD ---
    
    name = fields.Char(
        string='Nombre', 
        required=True,
        tracking=True,
        help="Nombre completo del autor."
    )

    codigo_autor = fields.Char(
        string='Código de Autor',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nuevo'),
        help="Identificador único generado por secuencia."
    )

    image_1920 = fields.Image(
        string="Foto", 
        max_width=1920, 
        max_height=1920
    )

    # --- ATRIBUTOS BIOGRÁFICOS ---

    fecha_nacimiento = fields.Date(
        string='Fecha de Nacimiento',
        tracking=True
    )

    nacionalidad = fields.Char(
        string='Nacionalidad'
    )

    biografia = fields.Html(
        string='Biografía'
    )

    # --- RELACIONES Y MÉTRICAS ---

    libro_ids = fields.One2many(
        'biblioteca.libro',
        'autor_id',
        string='Libros'
    )

    cantidad_libros = fields.Integer(
        string='Cantidad de Libros',
        compute='_compute_cantidad_libros',
        store=True,
        help="Total de libros vinculados a este autor."
    )

    @api.depends('libro_ids')
    def _compute_cantidad_libros(self):
        """ Calcula el número total de registros en la relación One2many. """
        for record in self:
            record.cantidad_libros = len(record.libro_ids)

    # --- VALIDACIONES ---

    @api.constrains('name')
    def _check_name(self):
        """ Evita nombres vacíos o demasiado cortos. """
        for record in self:
            if not record.name or len(record.name.strip()) < 3:
                raise ValidationError(_("El nombre del autor debe tener al menos 3 caracteres."))

    @api.constrains('fecha_nacimiento')
    def _check_fecha_nacimiento(self):
        """ Impide fechas de nacimiento en el futuro. """
        today = fields.Date.today()
        for record in self:
            if record.fecha_nacimiento and record.fecha_nacimiento > today:
                raise ValidationError(_("La fecha de nacimiento no puede ser posterior a hoy."))

    # --- ORQUESTACIÓN (CRUD) ---

    @api.model_create_multi
    def create(self, vals_list):
        """ 
        Asigna el código correlativo al crear el registro. 
        IMPORTANTE: Requiere que la secuencia 'biblioteca.autor.seq' esté definida en XML.
        """
        for vals in vals_list:
            if vals.get('codigo_autor', _('Nuevo')) == _('Nuevo'):
                # Se utiliza el código de secuencia definido para autores
                vals['codigo_autor'] = self.env['ir.sequence'].next_by_code('biblioteca.autor.seq') or _('Nuevo')
        return super(BibliotecaAutor, self).create(vals_list)
