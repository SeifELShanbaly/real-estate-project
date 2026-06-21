from odoo import http, fields
from odoo.http import request
import json
from functools import wraps


class RealEstateAPI(http.Controller):
    @http.route(
        "/api/properties/create",
        type="json",
        auth="public",
        methods=["POST"],
        csrf=False,
    )
    def create_property(self, **kwargs):
        try:
            params = kwargs

            # Validate required fields
            if (
                not params.get("name") or not params.get("price")
                # or not params.get("available")
            ):
                return {
                    "status": "error",
                    "message": "Name, price, and availability are required",
                }

            # Create property
            property_obj = (
                request.env["real_estate.property"]
                .sudo()
                .create(
                    {
                        "name": params.get("name"),
                        "price": params.get("price"),
                        "bedrooms": params.get("bedrooms", 0),
                        "property_type": params.get("property_type", "house"),
                        "deposit_required": params.get("deposit_required"),
                        "created_from_api": True,
                    }
                )
            )

            return {
                "status": "success",
                "message": "Property created successfully",
                "data": {
                    "property_id": property_obj.id,
                    "name": property_obj.name,
                },
            }

        except Exception as e:
            return {"status": "error", "message": str(e)}

    @http.route(
        "/api/tenant/create", type="json", auth="public", methods=["POST"], csrf=False
    )
    def create_tenant(self, **kwargs):
        try:
            params = kwargs

            # Validate required fields
            if not params.get("name") or not params.get("email"):
                return {"status": "error", "message": "Name and email are required"}

            # Create tenant
            tenant_obj = (
                request.env["real_estate.tenant"]
                .sudo()
                .create(
                    {
                        "name": params.get("name"),
                        "email": params.get("email"),
                        "phone": params.get("phone"),
                        "mobile": params.get("mobile"),
                        "created_from_api": True,
                    }
                )
            )

            return {
                "status": "success",
                "message": "Tenant created successfully",
                "data": {
                    "name": tenant_obj.name,
                    "email": tenant_obj.email,
                    "phone": tenant_obj.phone,
                    "mobile": tenant_obj.mobile,
                },
            }

        except Exception as e:
            return {"status": "error", "message": str(e)}
