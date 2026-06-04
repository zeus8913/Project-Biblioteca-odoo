# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import date, timedelta

class BibliotecaPrestamo(models.Model):
    """
    Modelo: biblioteca.prestamo
    Descripción: Gestiona el ciclo de vida de los préstamos de libros.
    """
    _name = 'biblioteca.prestamo'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Registro de Préstamos'
    _order = 'id desc'

    # --- DEFINICIÓN DE CAMPOS ---

    name = fields.Char(
        string="Folio", 
        readonly=True, 
        copy=False, 
        default=lambda self: _('Nuevo')
    )
    
    socio_id = fields.Many2one(
        'res.partner', 
        string="Socio", 
        required=True, 
        domain=[('es_socio_biblioteca', '=', True)],
        tracking=True
    )
    
    libro_id = fields.Many2one(
        'biblioteca.libro', 
        string="Libro", 
        required=True, 
        domain=[('disponible', '=', True)],
        tracking=True
    )

    fecha_prestamo = fields.Date(
        string="Fecha de Préstamo", 
        default=fields.Date.today, 
        readonly=True, 
        states={'borrador': [('readonly', False)]}
    )

    fecha_devolucion_esperada = fields.Date(
        string="Fecha Prevista de Devolución", 
        required=True, 
        tracking=True
    )

    fecha_devolucion_real = fields.Date(
        string="Fecha de Retorno Efectiva", 
        readonly=True
    )

    dias_retraso = fields.Integer(
        string="Días de Mora", 
        compute="_compute_dias_retraso", 
        store=True
    )

    state = fields.Selection([
        ('borrador', 'Borrador'),
        ('prestado', 'En Préstamo'),
        ('devuelto', 'Devuelto'),
        ('vencido', 'Vencido')
    ], string="Estado", default='borrador', tracking=True)

    # --- LÓGICA COMPUTADA Y VALIDACIONES ---

    @api.depends('fecha_devolucion_esperada', 'state', 'fecha_devolucion_real')
    def _compute_dias_retraso(self):
        hoy = date.today()
        for rec in self:
            if rec.state == 'prestado' and rec.fecha_devolucion_esperada < hoy:
                rec.dias_retraso = (hoy - rec.fecha_devolucion_esperada).days
            elif rec.state == 'devuelto' and rec.fecha_devolucion_real and rec.fecha_devolucion_esperada:
                if rec.fecha_devolucion_real > rec.fecha_devolucion_esperada:
                    rec.dias_retraso = (rec.fecha_devolucion_real - rec.fecha_devolucion_esperada).days
                else:
                    rec.dias_retraso = 0
            else:
                rec.dias_retraso = 0

    @api.constrains('fecha_devolucion_esperada', 'fecha_prestamo')
    def _check_fechas(self):
        for rec in self:
            if rec.fecha_devolucion_esperada and rec.fecha_prestamo:
                if rec.fecha_devolucion_esperada < rec.fecha_prestamo:
                    raise ValidationError(_("La fecha prevista no puede ser anterior a la fecha de préstamo."))

    # --- MÉTODOS DE AUTOMATIZACIÓN (CRONS) ---

    @api.model
    def _cron_verificar_vencidos(self):
        hoy = date.today()
        prestamos_a_vencer = self.search([
            ('state', '=', 'prestado'),
            ('fecha_devolucion_esperada', '<', hoy)
        ])
        if prestamos_a_vencer:
            prestamos_a_vencer.write({'state': 'vencido'})
            for rec in prestamos_a_vencer:
                rec.message_post(body=_("Auditoría: El préstamo ha excedido su fecha límite."))

    @api.model
    def _cron_recordatorio_devolucion(self):
        limite = date.today() + timedelta(days=2)
        proximos = self.search([('state', '=', 'prestado'), ('fecha_devolucion_esperada', '=', limite)])
        for rec in proximos:
            rec.message_post(body=_("Notificación Automática: Faltan 48h para la devolución."), subtype_xmlid="mail.mt_note")

    # --- ACCIONES DE FLUJO DE TRABAJO ---

    def action_borrador(self):
        """ Regresa el registro a borrador y libera el libro """
        for rec in self:
            rec.state = 'borrador'
            if rec.libro_id:
                rec.libro_id.disponible = True

    def action_confirmar(self):
        """ Pasa a 'prestado', genera folio y reserva el libro """
        for rec in self:
            if rec.name == _('Nuevo'):
                rec.name = self.env['ir.sequence'].next_by_code('biblioteca.prestamo')
            rec.state = 'prestado'
            if rec.libro_id:
                rec.libro_id.disponible = False

    def action_devolver(self):
        """ Finaliza el préstamo y libera el libro """
        for rec in self:
            rec.write({
                'state': 'devuelto',
                'fecha_devolucion_real': fields.Date.today()
            })
            if rec.libro_id:
                rec.libro_id.disponible = True
