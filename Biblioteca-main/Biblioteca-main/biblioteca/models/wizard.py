# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError

class BibliotecaPrestamoWizard(models.TransientModel):
    """
    Modelo: biblioteca.prestamo.wizard (TransientModel)
    Descripción: Motor de procesamiento masivo para la gestión de préstamos. 
    Optimiza el flujo de trabajo en mostrador permitiendo la asignación de múltiples 
    activos literarios a un socio en una única transacción atómica.
    """
    _name = 'biblioteca.prestamo.wizard'
    _description = 'Asistente de Préstamo Masivo'

    # --- ATRIBUTOS TRANSITORIOS ---

    socio_id = fields.Many2one(
        'res.partner', 
        string='Socio', 
        required=True, 
        domain=[('es_socio_biblioteca', '=', True)],
        help="Socio receptor del lote de activos literarios."
    )

    libro_ids = fields.Many2many(
        'biblioteca.libro', 
        string='Libros a Prestar', 
        required=True, 
        domain=[('disponible', '=', True)],
        help="Filtrado dinámico: Solo se presentan activos con estado 'Disponible'."
    )

    fecha_devolucion_esperada = fields.Date(
        string='Fecha Prevista de Devolución', 
        required=True,
        default=lambda self: fields.Date.add(fields.Date.today(), days=7),
        help="Cronograma de entrega estandarizado para el lote actual."
    )

    # --- LÓGICA DE PROCESAMIENTO MASIVO ---

    def action_crear_prestamos(self):
        """
        Ejecuta la transaccionalidad del asistente.
        Realiza la creación de registros en 'biblioteca.prestamo', actualiza 
        la disponibilidad en el catálogo y proporciona feedback visual al usuario.
        
        Raises:
            UserError: Si la colección de libros seleccionados es nula.
            
        Returns:
            dict: Acción de ventana con efecto 'rainbow_man' y redirección a registros creados.
        """
        self.ensure_one()
        
        if not self.libro_ids:
            raise UserError(_("Debe seleccionar al menos un libro para procesar el préstamo."))

        prestamos_creados = self.env['biblioteca.prestamo']
        
        for libro in self.libro_ids:
            # Generación del registro operativo; dispara automáticamente la secuencia 'name'.
            nuevo_prestamo = self.env['biblioteca.prestamo'].create({
                'socio_id': self.socio_id.id,
                'libro_id': libro.id,
                'fecha_devolucion_esperada': self.fecha_devolucion_esperada,
                'state': 'prestado',
            })
            
            # Sincronización de inventario: Transición de estado del activo.
            libro.write({'disponible': False})
            prestamos_creados |= nuevo_prestamo

        # RETORNO DINÁMICO: Implementa experiencia de usuario (UX) avanzada mediante Rainbow Man.
        return {
            'name': _('Préstamos Generados'),
            'type': 'ir.actions.act_window',
            'res_model': 'biblioteca.prestamo',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', prestamos_creados.ids)],
            'target': 'current',
            'effect': {
                'fadeout': 'slow',
                'message': _("¡Operación Exitosa! Se han procesado %s libros para %s.") % (
                    len(prestamos_creados), self.socio_id.name
                ),
                'type': 'rainbow_man',
            }
        }
