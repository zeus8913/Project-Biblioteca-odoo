# -*- coding: utf-8 -*-
from odoo import models, fields, api

class PagoMulta(models.Model):
    """
    Modelo diseñado para la gestión y trazabilidad de los ingresos por multas.
    Implementa un ciclo de vida de pago y numeración automatizada por folios.
    """
    _name = 'biblioteca.pago.multa'
    _description = 'Registro de Pagos de Multas'
    _order = 'fecha desc, id desc'

    # IDENTIFICACIÓN: Folio único generado mediante secuencia técnica.
    name = fields.Char(
        string="Folio", 
        readonly=True, 
        copy=False, 
        default='Nuevo',
        help="Identificador correlativo automático del pago."
    )

    # RELACIONES Y MONTOS
    socio_id = fields.Many2one(
        'res.partner', 
        string="Socio", 
        required=True,
        help="Socio que efectúa el desembolso de la penalización."
    )
    monto = fields.Float(
        string="Monto Pagado", 
        required=True,
        help="Cantidad económica recaudada."
    )
    fecha = fields.Date(
        string="Fecha de Pago", 
        default=fields.Date.today,
        help="Fecha efectiva en la que se registra el ingreso."
    )
    prestamo_id = fields.Many2one(
        'biblioteca.prestamo', 
        string="Préstamo",
        help="Referencia técnica al préstamo que originó la sanción."
    )

    # ESTADOS DEL FLUJO
    state = fields.Selection([
        ('borrador', 'Borrador'),
        ('pagado', 'Pagado')
    ], default='borrador', string="Estado", help="Ciclo de vida del registro de cobro.")

    @api.model_create_multi
    def create(self, vals_list):
        """
        Extensión del método de creación para la asignación de secuencias.
        
        Args:
            vals_list (list): Diccionarios con los valores de los nuevos registros.
            
        Returns:
            recordset: Los nuevos registros creados con su folio asignado.
        """
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                # Consumo de la secuencia configurada en el XML de datos.
                vals['name'] = self.env['ir.sequence'].next_by_code('biblioteca.pago.multa') or 'Nuevo'
        
        return super(PagoMulta, self).create(vals_list)

    def action_confirmar_pago(self):
        """
        Transiciona el registro al estado 'pagado'.
        Garantiza la formalización del ingreso en el sistema.
        """
        self.ensure_one()
        self.write({'state': 'pagado'})
