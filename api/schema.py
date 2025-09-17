import graphene
from datetime import datetime
from pytz import timezone
from pygraphene.types import PynamoObjectType

from db.models import TrxClientes , get_trx_clientes , TrxClientesDataInput, LastEvaluatedKeyTrxClientes



def getCrud():
    tzx = timezone("America/Bogota")
    modificacioncrudint = int(datetime.now(tzx).strftime("%Y%m%d%H%M%S"))
    return modificacioncrudint


class TrxClientesType(PynamoObjectType):
    class Meta:
        model = TrxClientes
     
class TrxClientesType_all(graphene.ObjectType):
    total_count = graphene.Int(required=True)
    trxclientes = graphene.List(TrxClientesType)




class Query(graphene.ObjectType):
    trx_clientes_all = graphene.Field(TrxClientesType_all, clave=graphene.String() , clave_ordenamiento=graphene.String(), limit=graphene.Int(), ascendente=graphene.Boolean(), last_evaluated_key= LastEvaluatedKeyTrxClientes())
    trx_clientes = graphene.List(TrxClientesType, clave=graphene.String() , clave_ordenamiento=graphene.String(), limit=graphene.Int(), ascendente=graphene.Boolean(), last_evaluated_key= LastEvaluatedKeyTrxClientes())


    status = graphene.String()
   
    def resolve_status(self, info, **kwargs):
       return "Ok"

    def resolve_trx_clientes_all(self, info , clave , clave_ordenamiento = None ,limit = None, ascendente = True, last_evaluated_key = None, **kwargs):
        
        complete = TrxClientesType_all()

        if clave is not None:
            result = get_trx_clientes( clave , clave_ordenamiento, limit, ascendente, last_evaluated_key )
        else:
            result = None

        complete.total_count = len(result)
        complete.trxclientes = result

        return complete

    def resolve_trx_clientes(self, info, clave , clave_ordenamiento = None , limit = None, ascendente = True, last_evaluated_key = None, **kwargs):
        
        if clave is not None:
            result = get_trx_clientes( clave , clave_ordenamiento , limit, ascendente, last_evaluated_key )
        else:
            result= None

        return result



class create_TrxClientes(graphene.Mutation):
    class Arguments:
        trx_clientes_data = TrxClientesDataInput()

    trx_clientes = graphene.Field(TrxClientesType)

    def mutate(self, info, trx_clientes_data=None):
        trx_clientes = TrxClientes(

			clave=trx_clientes_data.clave,
			clave_ordenamiento=trx_clientes_data.clave_ordenamiento,
			documento=trx_clientes_data.documento,
			tipo_doc=trx_clientes_data.tipo_doc,
			categoria=trx_clientes_data.categoria,
			mnt_trx_mm=trx_clientes_data.mnt_trx_mm,
			num_trx=trx_clientes_data.num_trx,
			pct_mnt_tot=trx_clientes_data.pct_mnt_tot,
			pct_num_trx_tot=trx_clientes_data.pct_num_trx_tot,
			activo=trx_clientes_data.activo,
			updated=trx_clientes_data.updated,
			modificacion_crud=getCrud()
            
        )
        trx_clientes.save()
        return create_TrxClientes(trx_clientes=trx_clientes)

class delete_TrxClientes(graphene.Mutation):
    class Arguments:
        trx_clientes_data = TrxClientesDataInput()

    status = graphene.Boolean()

    def mutate(self, info, trx_clientes_data=None):
        result = get_trx_clientes( clave = trx_clientes_data.clave , clave_ordenamiento = trx_clientes_data.clave_ordenamiento)
        status = False
        for r in result:
            r.activo = 0
            r.modificacion_crud = getCrud()
            r.save()
            status = True

        return delete_TrxClientes(status=status)




class Mutation(graphene.ObjectType):
	createTrxClientes = create_TrxClientes.Field()
	deleteTrxClientes = delete_TrxClientes.Field()


schema = graphene.Schema(query=Query, mutation=Mutation, types=[ TrxClientesType , TrxClientesType_all ])
