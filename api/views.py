from fastapi.responses import PlainTextResponse
from pytz import timezone
from datetime import datetime
from utils import Utils
import logging
from pydantic import BaseModel, conlist
from typing import Optional

from db.models import get_trx_clientes , TrxClientes

timeZone = timezone("America/Bogota")

class config:
    conf = Utils.load_config("config.json")

def get_time():
    return datetime.now(timeZone).strftime("%Y-%m-%d %H:%M:%S")

def get_empty():
    msg = "PruebaApiProductizar " + get_time()
    logging.info("Endpoint request: " + msg)
    return PlainTextResponse(msg)

def availableMethods(request):
    return PlainTextResponse( "Métodos Disponibles: " + "get_trx_clientes , set_trx_clientes , del_trx_clientes")

def getCrud():
    modificacioncrudint = int(datetime.now(timeZone).strftime("%Y%m%d%H%M%S"))
    return modificacioncrudint

def getTimeStamp():
    return datetime.now(timeZone).isoformat()

def getMeta(request, size):
    meta = {
        "_requestDateTime": getTimeStamp()
        , "_responseSize": size
    }
    return {k: v for k, v in meta.items() if v is not None}

def getError(e , status):
    cod = "SP" if status == 400 else "SA"
    ret = [
        {
            "code" : cod + str(status) + "PruebaApiProductizar",
            "detail": str(e)

        }
    ]
    return ret

def getErrorResponse(status , e , request):
    ret = {
            "meta" : getMeta(request , None) ,
            "status" : status ,
            "title" : "BAD REQUEST" if status == 400 else "INTERNAL SERVER ERROR" ,            
            "errors" : getError(e , status)             
        }

    return ret

def jsonify(pynamObjectList):
    result = []
    for obj in pynamObjectList:
        try:
            current = {}
            for name , attr in obj.attribute_values.items():
                current[name] = attr
                
            result.append(current)
        except Exception as e:
            msg = "Error en la generación del objeto json de respuesta: " + str(e) + ", Objeto: " + str(obj)
            logging.error(msg)
            raise Exception(msg)

    return result

def get_limit_ascendente_lastEvaluatedKey(obj):
    limit = obj.get("limit", None)
    ascendente =  obj.get("ascendente", True)
    last_evaluated_key =  obj.get("last_evaluated_key", None)
    return limit, ascendente, last_evaluated_key


class GetTrxClientes(BaseModel):
    clave: str
    clave_ordenamiento: Optional[str]
    limit: Optional[int]
    ascendente: Optional[bool]
    last_evaluated_key: Optional[str]


class GetTrxClientesData(BaseModel):
    data: conlist(GetTrxClientes, min_items=1)


def rest_get_trx_clientes(request: GetTrxClientesData):
    try:

        payload = request.dict(exclude_none=True)
        data = payload.get("data" , [])
        res = []
        ret = {}
        for obj in data:
            clave , clave_ordenamiento = get_keys_trx_clientes(obj)
            limit, ascendente, last_evaluated_key = get_limit_ascendente_lastEvaluatedKey( obj )
            result = get_trx_clientes( clave , clave_ordenamiento, limit, ascendente, last_evaluated_key)
            res = res + jsonify(result)

        ret["meta"] = getMeta(request, len(res))
        ret["data"] = res
        logging.info("Response Size: {0}".format(ret["meta"].get("_responseSize", 0)))
        return ret

    except Exception as e:
        status = 400
        ret = getErrorResponse(status, e, request)
        return ret



def rest_del_trx_clientes(request: GetTrxClientesData):
    try:

        payload = request.dict(exclude_none=True)
        data = payload.get("data" , [])
        res = []
        ret = {}
        modcrud = getCrud()
        for obj in data:

            clave , clave_ordenamiento = get_keys_trx_clientes(obj)
            limit, ascendente, last_evaluated_key = get_limit_ascendente_lastEvaluatedKey( obj )
            result = get_trx_clientes( clave , clave_ordenamiento , limit, ascendente, last_evaluated_key )

            for item in result:
                item.activo = 0
                item.modificacion_crud = modcrud
                item.save()
                res.append("{}".format( (item.clave , item.clave_ordenamiento) ))

        ret["meta"] = getMeta(request, len(res))
        ret["data"] = res
        logging.info("Response: {0}".format(ret))
        return ret

    except Exception as e:
        status = 400
        ret = getErrorResponse(status, e, request)
        return ret


class SetTrxClientes(BaseModel):
    clave: str
    clave_ordenamiento: str
    documento: Optional[int]
    tipo_doc: Optional[int]
    categoria: Optional[str]
    mnt_trx_mm: Optional[float]
    num_trx: Optional[int]
    pct_mnt_tot: Optional[float]
    pct_num_trx_tot: Optional[float]
    activo: Optional[int]


class SetTrxClientesData(BaseModel):
    data: conlist(SetTrxClientes, min_items=1)


def rest_set_trx_clientes(request: SetTrxClientesData):
    try:

        payload = request.dict(exclude_none=True)
        lista = payload.get("data",[])
        ret = {}
        reslist = []
        modcrud = getCrud()
        for body in lista:
            try:
                newSet = TrxClientes()
        
                newSet.clave = body['clave']
                newSet.clave_ordenamiento = body['clave_ordenamiento']
                newSet.documento = body.get('documento',None)
                newSet.tipo_doc = body.get('tipo_doc',None)
                newSet.categoria = body.get('categoria',None)
                newSet.mnt_trx_mm = body.get('mnt_trx_mm',None)
                newSet.num_trx = body.get('num_trx',None)
                newSet.pct_mnt_tot = body.get('pct_mnt_tot',None)
                newSet.pct_num_trx_tot = body.get('pct_num_trx_tot',None)
                newSet.activo = body.get('activo',1)
                newSet.modificacion_crud = modcrud
        
                newSet.save()
                reslist.append("OK")
            except Exception as e:
                reslist.append("Error: " + str(e))

        ret["meta"] = getMeta(request , len(reslist))
        ret["data"] = reslist
        logging.info("Response: {0}".format(ret))

        return ret

    except Exception as e:
        status = 400
        ret = getErrorResponse(status , e , request)
        return ret




def get_keys_trx_clientes( obj ):
    try:
        return obj['clave'] , obj.get('clave_ordenamiento', None)
    except Exception as e:
        msg = "Error en el envío de las llaves (HashKey Faltante): " + str(e) + ", Enviado:" + str(obj)
        logging.error(msg)
        raise Exception(msg)
    


