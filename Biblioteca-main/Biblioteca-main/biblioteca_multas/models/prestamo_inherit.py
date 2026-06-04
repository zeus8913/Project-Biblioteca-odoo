# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class BibliotecaPrestamo(models.Model):
    """
    Extensión del modelo biblioteca.prestamo para integrar la lógica de multas.
    Añade capacidades de cálculo financiero y vinculación con registros de pago.
    """
    _inherit = 'biblioteca.prestamo'

    # Campo computado para el cálculo de la sanción económica.
    # Se almacena (store=True) para permitir búsquedas y reportes eficientes.
    multa = fields.Float(
        string="Multa ($)", 
        compute="_compute_multa", 
        store=True,
        help="Monto total acumulado por días de retraso en la devolución."
    )

    @api.depends('dias_retraso')
    def _compute_multa(self):
        """
        Calcula el monto de la multa basándose en los días de retraso.
        Lógica: 1.0 unidad monetaria por cada día transcurrido después de la fecha esperada.
        """
        for rec in self:
            # Se utiliza max(0, ...) para garantizar la integridad financiera 
            # ante posibles errores en la manipulación de fechas.
            rec.multa = max(0, rec.dias_retraso * 1.0)

    def action_cobrar_multa(self):
        """
        Orquesta la transición hacia el modelo de pagos.
        
        Raises:
            ValidationError: Si se intenta cobrar una multa inexistente (monto <= 0).
            
        Returns:
            dict: Acción de ventana para abrir el formulario de pago con datos pre-cargados.
        """
        self.ensure_one()
       
        if self.multa <= 0:
            raise ValidationError(_("No hay multas pendientes por cobrar en este préstamo."))
        
        # Generación de acción contextual pasando valores por defecto (context)
        return {
            'name': _('Registrar Pago'),
            'type': 'ir.actions.act_window',
            'res_model': 'biblioteca.pago.multa',
            'view_mode': 'form',
            'target': 'new', # Apertura en ventana modal (Pop-up)
            'context': {
                'default_socio_id': self.socio_id.id,
                'default_prestamo_id': self.id,
                'default_monto': self.multa,
            }
        }

    def action_devolver(self):
        """
        Extensión (Override) del método original de devolución.
        Registra una traza en el Chatter si el activo es retornado con deuda pendiente.
        """
        if self.multa > 0:
            # Registro de auditoría mediante el sistema de mensajería interna.
            self.message_post(body=_("⚠️ Libro devuelto con multa pendiente de $%s") % self.multa)
            
        # Ejecución de la lógica base del módulo principal.
        return super(BibliotecaPrestamo, self).action_devolver()
