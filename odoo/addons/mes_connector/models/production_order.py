from odoo import models, fields, api
import requests


class ProductionOrder(models.Model):
    _name = "production.order"
    _description = "Ordre de Fabrication (ERP → MES)"

    name = fields.Char(string="Numéro OF", required=True)
    product = fields.Char(string="Produit", required=True)
    quantity = fields.Integer(string="Quantité", required=True)
    machine = fields.Char(string="Machine")
    date_start = fields.Date(string="Date début")
    date_end = fields.Date(string="Date fin")

    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('sent', 'Envoyé MES'),
    ], default='draft')

    # 🔥 BOUTON : ENVOYER VERS MES
    def action_send_to_mes(self):
        url = "http://127.0.0.1:8000/ordres-fabrication/"

        for record in self:
            payload = {
                "numero": record.name,
                "machine": record.machine or "",
                "produit": record.product,
                "quantite": record.quantity,
                "date_debut": str(record.date_start) if record.date_start else None,
                "date_fin": str(record.date_end) if record.date_end else None,
            }

            try:
                response = requests.post(url, json=payload)

                if response.status_code == 200:
                    record.state = 'sent'

                    return {
                        "type": "ir.actions.client",
                        "tag": "display_notification",
                        "params": {
                            "title": "Succès",
                            "message": "OF envoyé vers MES avec succès 🚀",
                            "type": "success",
                            "sticky": False,
                        }
                    }

                else:
                    return {
                        "type": "ir.actions.client",
                        "tag": "display_notification",
                        "params": {
                            "title": "Erreur MES",
                            "message": response.text,
                            "type": "danger",
                        }
                    }

            except Exception as e:
                return {
                    "type": "ir.actions.client",
                    "tag": "display_notification",
                    "params": {
                        "title": "Erreur connexion",
                        "message": str(e),
                        "type": "danger",
                    }
                }