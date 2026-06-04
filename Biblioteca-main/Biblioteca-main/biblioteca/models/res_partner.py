# -*- coding: utf-8 -*-
from odoo import models, fields, api, _

class ResPartner(models.Model):
    """
    Modelo: res.partner (Heredado)
    Descripción: Extensión del modelo nativo de contactos para la gestión de socios 
    de la biblioteca municipal. Implementa numeración automática y métricas de actividad.
    """
    _inherit = 'res.partner'

    # --- DEFINICIÓN DE CAMPOS ---

    es_socio_biblioteca = fields.Boolean(
        string="¿Es Socio de Biblioteca?", 
        default=False, 
        help="Determina si el contacto está habilitado para realizar préstamos."
    )
    
    numero_socio = fields.Char(
        string="Número de Socio", 
        copy=False, 
        readonly=True, 
        help="Código único de membresía generado automáticamente."
    )
    
    # Relación inversa (One2many): Permite rastrear todos los préstamos asociados al socio.
    # IMPORTANTE: Requiere un campo Many2one llamado 'socio_id' en el modelo 'biblioteca.prestamo'.
    prestamo_ids = fields.One2many(
        'biblioteca.prestamo', 
        'socio_id', 
        string="Historial de Préstamos"
    )
    
    # Campo computado para indicadores de gestión (Dashboard/Smart Button).
    prestamos_activos_count = fields.Integer(
        string="Préstamos Activos", 
        compute="_compute_prestamos_count",
        help="Número total de préstamos en posesión del socio (estado prestado o vencido)."
    )

    # --- LÓGICA DE NEGOCIO ---

    @api.depends('prestamo_ids.state')
    def _compute_prestamos_count(self):
        """
        Calcula dinámicamente la cantidad de préstamos activos.
        Se dispara automáticamente ante cambios en el estado de los registros vinculados.
        """
        for rec in self:
            rec.prestamos_activos_count = len(rec.prestamo_ids.filtered(
                lambda p: p.state in ['prestado', 'vencido']
            ))

    @api.model_create_multi
    def create(self, vals_list):
        """
        Override del método de creación masiva.
        Consume la secuencia 'res.partner.socio' para asignar el folio único.
        """
        for vals in vals_list:
            if vals.get('es_socio_biblioteca') and not vals.get('numero_socio'):
                vals['numero_socio'] = self.env['ir.sequence'].next_by_code('res.partner.socio') or _('Nuevo')
        return super(ResPartner, self).create(vals_list)

    def write(self, vals):
        """
        Control de membresía persistente.
        Asigna un número de socio si el registro es actualizado con el flag habilitado.
        """
        if vals.get('es_socio_biblioteca'):
            for rec in self:
                if not rec.numero_socio:
                    # Se asigna directamente al registro para asegurar unicidad por ID.
                    rec.numero_socio = self.env['ir.sequence'].next_by_code('res.partner.socio') or _('Nuevo')
        return super(ResPartner, self).write(vals)

    # --- ACCIONES DE INTERFAZ ---

    def action_ver_prestamos(self):
        """
        Acción de Smart Button.
        Redirige a la vista filtrada de préstamos del socio actual pasándolo por contexto.
        """
        self.ensure_one()
        return {
            'name': _('Préstamos de %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'biblioteca.prestamo',
            'view_mode': 'tree,form',
            'domain': [('socio_id', '=', self.id)],
            'context': {'default_socio_id': self.id},
        }
    