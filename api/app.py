from fastapi import FastAPI, status
from starlette_graphene3 import GraphQLApp
import sys

from api.schema import schema
from api.errors import format_located_error, server_error
from api.middleware import DisableIntrospectionMiddleware

from api.views import get_empty
from api.views import rest_get_trx_clientes, rest_del_trx_clientes, rest_set_trx_clientes
from api.views import GetTrxClientesData, SetTrxClientesData
from fastapi.middleware.cors import CORSMiddleware

def create_app():
    exception_handlers = {
        500: server_error
    }

    app = FastAPI(exception_handlers=exception_handlers)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # o especifica: ["https://*.csb.app"] para Sandbox
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


    app.add_route("/trx/graphql", GraphQLApp(schema=schema, error_formatter=format_located_error,
                                         middleware=[DisableIntrospectionMiddleware]))

    # REST
    @app.get("/trx/health")
    async def read_main():
        return status.HTTP_200_OK

    @app.get('/trx')
    async def root():
        return get_empty()

    @app.post('/trx/get_trx_clientes')
    async def get_trx_clientes(request: GetTrxClientesData):
        return rest_get_trx_clientes(request)

    @app.post('/trx/del_trx_clientes')
    async def del_trx_clientes(request: GetTrxClientesData):
        return rest_del_trx_clientes(request)

    @app.post('/trx/set_trx_clientes')
    async def set_trx_clientes(request: SetTrxClientesData):
        return rest_set_trx_clientes(request)


    @app.on_event("startup")
    async def startup_event():
        import signal
        signal.signal(signal.SIGINT, receive_signal)
        # startup tasks

    return app

def receive_signal(signalNumber, frame):
    print('Received:', signalNumber)
    sys.exit()


