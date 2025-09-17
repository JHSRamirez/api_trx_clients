import graphene
from pynamodb.models import Model
from pynamodb.attributes import UnicodeAttribute, NumberAttribute
from utils import Utils
import logging


class config:
    conf = Utils.load_config("config.json")


class claveS(graphene.InputObjectType):
    S = graphene.String()


class claveoS(graphene.InputObjectType):
    S = graphene.String()


class claveN(graphene.InputObjectType):
    S = graphene.Int()


class claveoN(graphene.InputObjectType):
    S = graphene.Int()


class LastEvaluatedKeyTrxClientes(graphene.InputObjectType):
    clave = claveS()
    clave_ordenamiento = claveoS()

class TrxClientes(Model):
    class Meta:
        table_name = config.conf['trx_clientes_table']
        # Specifies the region
        region = config.conf['region']
        # Specifies the write capacity
        write_capacity_units = config.conf['write_capacity_units']
        # Specifies the read capacity
        read_capacity_units = config.conf['read_capacity_units']

    clave = UnicodeAttribute(hash_key=True)
    clave_ordenamiento = UnicodeAttribute(range_key=True)
    documento = NumberAttribute(null=True, attr_name="documento")
    tipo_doc = NumberAttribute(null=True, attr_name="tipo_doc")
    categoria = UnicodeAttribute(null=True, attr_name="categoria")
    mnt_trx_mm = NumberAttribute(null=True, attr_name="mnt_trx_mm")
    num_trx = NumberAttribute(null=True, attr_name="num_trx")
    pct_mnt_tot = NumberAttribute(null=True, attr_name="pct_mnt_tot")
    pct_num_trx_tot = NumberAttribute(null=True, attr_name="pct_num_trx_tot")
    activo = NumberAttribute(null=True, attr_name="activo")
    updated = NumberAttribute(null=True, attr_name="updated")
    modificacion_crud = NumberAttribute(null=True, attr_name="modificacion_crud")


def get_trx_clientes( clave , clave_ordenamiento , limit = None, ascendente = True, last_evaluated_key = None):

    if config.conf["tracklogs"]:
        logging.info("Consulta get_trx_clientes con parametros: clave={}".format(clave))

    if clave_ordenamiento is not None:
        result = TrxClientes.query(hash_key = clave , range_key_condition = TrxClientes.clave_ordenamiento.startswith(clave_ordenamiento), filter_condition=TrxClientes.activo==1, limit=limit, scan_index_forward=ascendente,  last_evaluated_key=last_evaluated_key)
    else:
        result = TrxClientes.query( hash_key = clave , filter_condition=TrxClientes.activo==1, limit=limit, scan_index_forward=ascendente,  last_evaluated_key=last_evaluated_key)
    
    return list(result)


class TrxClientesDataInput(graphene.InputObjectType):
    clave = graphene.String()
    clave_ordenamiento = graphene.String()
    documento = graphene.BigInt()
    tipo_doc = graphene.Int()
    categoria = graphene.String()
    mnt_trx_mm = graphene.Float()
    num_trx = graphene.Int()
    pct_mnt_tot = graphene.Float()
    pct_num_trx_tot = graphene.Float()
    activo = graphene.Int()
    updated = graphene.Int()
    modificacion_crud = graphene.Int()


