from odoo import http, fields
from odoo.http import request
import json
from functools import wraps


class RealEstateAPI(http.Controller):
    @http.route(
        "/api/crm_lead/create",
        type="json",
        auth="public",
        methods=["POST"],
        csrf=False,
    )
    def create_crm(self, **kwargs):
        try:
            params = kwargs

            # Validate required fields
            if (
                not params.get("phone")
                or not params.get("name")
                or not params.get("property_type")
             
            ):
                return {
                    "status": "error",
                    "message": "Phone, name, and property type are required",
                }

            # Create property
            crm_obj = (
                request.env["crm.lead"]
                .sudo()
                .create(
                    {
                        
                        "phone": params.get("phone"),
                        "name": params.get("name"),
                        "property_type": params.get("property_type"),
                        "created_from_api": True
                    }
                )
            )

            return {
                "status": "success",
                "message": "CRM lead created successfully",
                "data": {
                    "crm_id": crm_obj.id,
                    "phone": crm_obj.phone,
                    "property_type": crm_obj.property_type,
                    "name": crm_obj.name,
                },
            }

        except Exception as e:
            return {"status": "error", "message": str(e)}