from odoo import http, fields
from odoo.http import request
import json
from functools import wraps


class RealEstateAPI(http.Controller):

    @http.route(
        "/api/properties/create",
        type="json",
        auth="user",
        methods=["POST"],
        csrf=False,
    )
    def create_property(self, **kwargs):

        try:
            params = kwargs

            # Validate required fields
            required_fields = ["name", "phone", "property_type", "price"]

            for field in required_fields:
                if not params.get(field):
                    return {
                        "status": "error",
                        "message": f"{field} is required",
                    }

            # Create CRM Lead
            lead = (
                request.env["crm.lead"]
                .sudo()
                .create(
                    {
                        "name": params.get("name"),
                        "phone": params.get("phone"),
                        "property_type": params.get("property_type"),
                        
                    }
                )
            )

            # Create Property
            property_obj = (
                request.env["real_estate.property"]
                .sudo()
                .create(
                    {
                        "name": params.get("name"),
                        "price": params.get("price"),
                        "bedrooms": params.get("bedrooms", 0),
                        "property_type": params.get("property_type"),
                        "deposit_required": params.get("deposit_required"),
                        "created_from_api": True,
                        "crm_lead_id": lead.id,
                    }
                )
            )  

            return {
                "status": "success",
                "message": "CRM Lead and Property created successfully",
                "data": {
                    "crm_lead_id": lead.id,
                    "crm_lead_name": lead.name,
                    "property_id": property_obj.id,
                    "property_name": property_obj.name,
                },
            }

        except Exception as e:
            return {
                "status": "error",
                "message": str(e),
            }

    @http.route(
        "/api/properties/update",
        type="json",
        auth="user",
        methods=["POST"],
        csrf=False,
    )
    def update_property(self, **kwargs):
        try:
            params = kwargs

            if not params.get("property_id"):
                return {
                    "status": "error",
                    "message": "Property ID is required",
                }

            property_obj = (
                request.env["real_estate.property"]
                .sudo()
                .browse(params.get("property_id"))
            )

            if not property_obj.exists():
                return {
                    "status": "error",
                    "message": "Property not found",
                }

            vals = {}

            if "price" in params:
                vals["price"] = params.get("price")

            property_obj.write(vals)

            return {
                "status": "success",
                "message": "Property updated successfully",
                "data": {
                    "property_id": property_obj.id,
                    "name": property_obj.name,
                },
            }

        except Exception as e:
            return {"status": "error", "message": str(e)}

    @http.route(
        "/api/properties/list", type="json", auth="user", methods=["POST"], csrf=False
    )
    # @validate_token
    def list_properties(self, **kwargs):
        """
        POST http://localhost:8017/api/properties/list
        Body: {
            "params": {
                "property_type": "house",
                "min_price": 2500,
                "max_price": 5000,
                "limit": 10
            }
        }
        """
        try:
            params = kwargs

            # Build domain
            domain = []
            if params.get("min_price"):
                domain.append(("price", ">=", params["min_price"]))
            if params.get("max_price"):
                domain.append(("price", "<=", params["max_price"]))
            if params.get("property_type"):
                domain.append(("property_type", "=", params["property_type"]))

            # Search properties
            properties = (
                request.env["real_estate.property"]
                .sudo()
                .search(domain, limit=params.get("limit", 50))
            )

            # Format response
            data = []
            for prop in properties:
                data.append(
                    {
                        "id": prop.id,
                        "name": prop.name,
                        "price": prop.price,
                        "bedrooms": prop.bedrooms,
                        "property_type": prop.property_type,
                        "available": prop.available,
                    }
                )

            return {"status": "success", "count": len(data), "data": data}

        except Exception as e:
            return {"status": "error", "message": str(e)}

    @http.route(
        "/api/properties/<int:property_id>",
        type="http",
        auth="user",
        methods=["GET"],
        csrf=False,
    )
    # @validate_token
    def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/23
        """
        try:
            prop = request.env["real_estate.property"].sudo().browse(property_id)

            if not prop.exists():
                return request.make_response(
                    json.dumps({"status": "error", "message": "Property not found"}),
                    headers={"Content-Type": "application/json"},
                )
            data = {
                "status": "success",
                "data": {
                    "id": prop.id,
                    "name": prop.name,
                    "description": prop.description,
                    "price": prop.price,
                    "state": prop.state
                    if hasattr(prop, "state")
                    else ("available" if prop.available else "rented"),
                },
            }
            return request.make_response(
                json.dumps(data), headers={"Content-Type": "application/json"}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({"status": "error", "message": str(e)}),
                headers={"Content-Type": "application/json"},
            )

    @http.route(
        "/api/tenant/create", type="json", auth="user", methods=["POST"], csrf=False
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

    @http.route(
        "/api/tenant/update",
        type="json",
        auth="user",
        methods=["POST"],
        csrf=False,
    )
    def update_tenant(self, **kwargs):
        try:
            params = kwargs

            if not params.get("tenant_id"):
                return {
                    "status": "error",
                    "message": "Tenant ID is required",
                }

            tenant_obj = (
                request.env["real_estate.tenant"].sudo().browse(params.get("tenant_id"))
            )

            if not tenant_obj.exists():
                return {
                    "status": "error",
                    "message": "Tenant not found",
                }

            old_email = tenant_obj.email

            vals = {}

            if "email" in params:
                vals["email"] = params.get("email")

            tenant_obj.write(vals)

            new_email = tenant_obj.email

            return {
                "status": "success",
                "message": "Tenant updated successfully",
                "data": {
                    "tenant_id": tenant_obj.id,
                    "name": tenant_obj.name,
                    "old_email": old_email,
                    "new_email": new_email,
                },
            }

        except Exception as e:
            return {"status": "error", "message": str(e)}

    @http.route(
        "/api/tenant/<int:tenant_id>",
        type="http",
        auth="user",
        methods=["GET"],
        csrf=False,
    )
    def get_tenant(self, tenant_id):

        try:
            tenant = request.env["real_estate.tenant"].sudo().browse(tenant_id)

            if not tenant.exists():
                return request.make_response(
                    json.dumps({"status": "error", "message": "Tenant not found"}),
                    headers={"Content-Type": "application/json"},
                )

            data = {
                "status": "success",
                "data": {
                    "id": tenant.id,
                    "name": tenant.name,
                    "email": tenant.email,
                    "phone": tenant.phone,
                    "mobile": tenant.mobile,
                },
            }

            return request.make_response(
                json.dumps(data), headers={"Content-Type": "application/json"}
            )

        except Exception as e:
            return request.make_response(
                json.dumps({"status": "error", "message": str(e)}),
                headers={"Content-Type": "application/json"},
            )
            
            
    @http.route(
    "/api/tenant/list", type="json", auth="user", methods=["POST"], csrf=False
)
    def list_tenants(self, **kwargs):
        try:
            params = kwargs

            # Build domain
            domain = []
            if params.get("name"):
                domain.append(("name", "ilike", params["name"]))


            # Search tenants
            tenants = (
                request.env["real_estate.tenant"]
                .sudo()
                .search(domain, limit=params.get("limit", 50))
            )

            # Format response
            data = []
            for tenant in tenants:
                data.append(
                    {
                        "id": tenant.id,
                        "name": tenant.name,
                        "email": tenant.email,
                        "phone": tenant.phone,
                        "mobile": tenant.mobile,
                        "property_type": tenant.property_type,
                    }
                )

            return {"status": "success", "count": len(data), "data": data}

        except Exception as e:
            return {"status": "error", "message": str(e)}



    @http.route('/api/login', type='json', auth='user', methods=['POST'], csrf=False)
    def login(self, **kwargs):
        """
        POST http://localhost:8017/api/login
        Body: {
            "db": "your_db",
            "login": "admin",
            "password": "admin"
        }
        """
        try:
            params = kwargs.get('params', kwargs) if kwargs else {}
            db = params.get('db') or request.db
            login = params.get('login')
            password = params.get('password')

            if not db or not login or password is None:
                return {
                    'status': 'error',
                    'message': 'db, login and password are required'
                }

            request.session.authenticate(db, login, password)
            if request.session.uid is None:
                return {
                    'status': 'error',
                    'message': 'Authentication failed'
                }
            print("request.session.uid:", request.session.uid)
            request.session.db = db
            # registry = odoo.modules.registry.Registry(db)
            # with registry.cursor() as cr:
                # env = odoo.api.Environment(cr, request.session.uid, request.session.context)
                # if not request.db:
                #     http.root.session_store.rotate(request.session, env)
                #     request.future_response.set_cookie(
                #         'session_id', request.session.sid,
                #         max_age=http.get_session_max_inactivity(env), httponly=True
                #     )
                # print("session_id:", request.session.sid)
            return {
                    'status': 'success',
                    'session_id': request.session.sid
                    # 'data': env['ir.http'].session_info()
                }
                
        except Exception as e:
            return {"status": "error", "message": str(e)}