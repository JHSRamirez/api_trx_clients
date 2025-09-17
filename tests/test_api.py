import json
from moto import mock_dynamodb
import graphene.test
import os
import sys

sys.path.insert(1, os.getcwd())

from fastapi.testclient import TestClient
from db.models import TrxClientes
from api.schema import schema
from api.errors import CustomFatalError, format_located_error
from utils import Utils
import random as rd
import string
from api.app import create_app

application = create_app()

# Initialize Clients
graphClient = graphene.test.Client(schema)
restClient = TestClient(application)


def test_errors_cfe():
    message = "".join([rd.choice(string.ascii_uppercase) for x in range(10)])
    cause = "".join([rd.choice(string.ascii_uppercase) for x in range(5)])
    cfe = CustomFatalError(message , cause)
    assert cfe.message == message
    assert cfe.cause == cause


def test_utils_error():
    isError1 = False
    isError2 = False
    try:
        Utils.load_config( None )
    except Exception as e:
        isError1 = e

    try:
        Utils.load_config( "" )
    except Exception as e:
        isError2 = e

    assert type(isError1) == Exception
    assert type(isError2) == Exception


# TEST BASICOS
def test_rest_health():
    response = restClient.get("/trx/health")
    assert response.status_code == 200


def test_rest_graphql():
    response = restClient.post('/trx/graphql/', json={"query": "{status}"})
    assert response.status_code == 200
    assert json.loads(response.content) == {
        "data": {
            "status": "Ok"
        }
    }


# TEST CON DATOS DE PRUEBA
# GENERACION DATOS DE PRUEBA
TrxClientes_data = [{
	"clave": "9222147298886477023", 
	"clave_ordenamiento": "9222147298886477023#1COMIDA", 
	"documento": 9222147298886477023, 
	"tipo_doc": 1, 
	"categoria": "COMIDA", 
	"mnt_trx_mm": 0.05, 
	"num_trx": 7, 
	"pct_mnt_tot": 1.0, 
	"pct_num_trx_tot": 1.0, 
	"activo": 1}]


def set_up_TrxClientes():
	TrxClientes.create_table()

	for test in TrxClientes_data:
		TrxClientes(**test).save()

# PRUEBAS CON GRAPHQL
@mock_dynamodb
def test_graphql_get_trxclientes_all():
	set_up_TrxClientes()
	executed = graphClient.execute('''
            query ConsultarTrxClientesAll($clave:String, $claveOrdenamiento:String, $limit:Int , $ascendente:Boolean , $lastEvaluatedKey:LastEvaluatedKeyTrxClientes) {
            trxClientesAll(clave:$clave, claveOrdenamiento:$claveOrdenamiento, limit:$limit , ascendente:$ascendente , lastEvaluatedKey:$lastEvaluatedKey){
            totalCount,
            trxclientes{
                clave , claveOrdenamiento , documento , tipoDoc , categoria , mntTrxMm , numTrx , pctMntTot , pctNumTrxTot , activo
                }
            }
            }''', variables={"clave": "9222147298886477023", "claveOrdenamiento": "9222147298886477023#1COMIDA"})
            
	assert json.loads(json.dumps(executed)) =={
		"data":{
			"trxClientesAll":{
				"totalCount": 1,
				"trxclientes":[{
				"clave": "9222147298886477023", 
				"claveOrdenamiento": "9222147298886477023#1COMIDA", 
				"documento": 9222147298886477023, 
				"tipoDoc": 1, 
				"categoria": "COMIDA", 
				"mntTrxMm": 0.05, 
				"numTrx": 7, 
				"pctMntTot": 1.0, 
				"pctNumTrxTot": 1.0, 
				"activo": 1}]}}}


@mock_dynamodb
def test_graphql_get_trxclientes():
	set_up_TrxClientes()
	executed = graphClient.execute('''
            query ConsultarTrxClientes($clave:String, $claveOrdenamiento:String, $limit:Int , $ascendente:Boolean , $lastEvaluatedKey:LastEvaluatedKeyTrxClientes) {
                trxClientes(clave:$clave, claveOrdenamiento:$claveOrdenamiento, limit:$limit , ascendente:$ascendente , lastEvaluatedKey:$lastEvaluatedKey){clave , claveOrdenamiento , documento , tipoDoc , categoria , mntTrxMm , numTrx , pctMntTot , pctNumTrxTot , activo}
            }''', variables={"clave": "9222147298886477023", "claveOrdenamiento": "9222147298886477023#1COMIDA"})
            
	assert json.loads(json.dumps(executed)) == {
		"data":{
			"trxClientes":[{
			"clave": "9222147298886477023", 
			"claveOrdenamiento": "9222147298886477023#1COMIDA", 
			"documento": 9222147298886477023, 
			"tipoDoc": 1, 
			"categoria": "COMIDA", 
			"mntTrxMm": 0.05, 
			"numTrx": 7, 
			"pctMntTot": 1.0, 
			"pctNumTrxTot": 1.0, 
			"activo": 1}]}}


@mock_dynamodb
def test_graphql_create_trxclientes():
	set_up_TrxClientes()
	executed = graphClient.execute('''
            mutation CrearTrxClientes($trxClientesData:TrxClientesDataInput) {
                createTrxClientes(trxClientesData:$trxClientesData){
                    trxClientes{
                        clave , claveOrdenamiento , documento , tipoDoc , categoria , mntTrxMm , numTrx , pctMntTot , pctNumTrxTot , activo
                    }}}''', variables={
                "trxClientesData": {
					"clave": "9222147298886477023", 
					"claveOrdenamiento": "9222147298886477023#1COMIDA", 
					"documento": 9222147298886477023, 
					"tipoDoc": 1, 
					"categoria": "COMIDA", 
					"mntTrxMm": 0.05, 
					"numTrx": 7, 
					"pctMntTot": 1.0, 
					"pctNumTrxTot": 1.0, 
					"activo": 1}})
            
	assert json.loads(json.dumps(executed)) == {
		"data":{
			"createTrxClientes":{
			"trxClientes":{
			"clave": "9222147298886477023", 
			"claveOrdenamiento": "9222147298886477023#1COMIDA", 
			"documento": 9222147298886477023, 
			"tipoDoc": 1, 
			"categoria": "COMIDA", 
			"mntTrxMm": 0.05, 
			"numTrx": 7, 
			"pctMntTot": 1.0, 
			"pctNumTrxTot": 1.0, 
			"activo": 1}}}}


@mock_dynamodb
def test_graphql_delete_trxclientes():
	set_up_TrxClientes()
	executed = graphClient.execute('''
            mutation BorrarTrxClientes($trxClientesData:TrxClientesDataInput) {
                deleteTrxClientes(trxClientesData:$trxClientesData){status}
            }''', variables={"trxClientesData": {"clave": "9222147298886477023", "claveOrdenamiento": "9222147298886477023#1COMIDA"}})
            
	assert json.loads(json.dumps(executed)) == {
		"data":{"deleteTrxClientes":{"status":True}}}


# PRUEBAS CON REST
@mock_dynamodb
def test_rest_get_trxclientes():
	set_up_TrxClientes()
	body = {"data":[{"clave": "9222147298886477023", "clave_ordenamiento": "9222147298886477023#1COMIDA"}]}
	response = restClient.post('/trx/get_trx_clientes', json=body)
	assert response.status_code == 200
	assert json.loads(response.content).get("data", []) == [{
		"clave": "9222147298886477023", 
		"clave_ordenamiento": "9222147298886477023#1COMIDA", 
		"documento": 9222147298886477023, 
		"tipo_doc": 1, 
		"categoria": "COMIDA", 
		"mnt_trx_mm": 0.05, 
		"num_trx": 7, 
		"pct_mnt_tot": 1.0, 
		"pct_num_trx_tot": 1.0, 
		"activo": 1}]


@mock_dynamodb
def test_rest_set_trxclientes():
	set_up_TrxClientes()
	body = {"data":[{
    	"clave": "9222147298886477023", 
    	"clave_ordenamiento": "9222147298886477023#1COMIDA", 
    	"documento": 9222147298886477023, 
    	"tipo_doc": 1, 
    	"categoria": "COMIDA", 
    	"mnt_trx_mm": 0.05, 
    	"num_trx": 7, 
    	"pct_mnt_tot": 1.0, 
    	"pct_num_trx_tot": 1.0, 
    	"activo": 1}]}
	response = restClient.post('/trx/set_trx_clientes', json=body)
	assert response.status_code == 200
	assert json.loads(response.content).get("data", []) == ["OK"]


@mock_dynamodb
def test_rest_del_trxclientes():
	set_up_TrxClientes()
	body = {"data":[{"clave": "9222147298886477023", "clave_ordenamiento": "9222147298886477023#1COMIDA"}]}
	response = restClient.post('/trx/del_trx_clientes', json=body)
	assert response.status_code == 200
	assert json.loads(response.content).get("data", []) == ["('9222147298886477023', '9222147298886477023#1COMIDA')"]


# PRUEBAS CASOS DE ERROR
def test_error1():
    response = restClient.post('/trx/graphql/', json={"query": ""})
    assert response.status_code == 200

@mock_dynamodb
def test_rest_error_get_trxclientes():
	body = {"data":[{"clave": "", "clave_ordenamiento": ""}]}
	response = restClient.post('/trx/get_trx_clientes', json=body)
	assert response.status_code == 200

@mock_dynamodb
def test_rest_error_del_trxclientes():
	body = {"data":[{"clave": "", "clave_ordenamiento": ""}]}
	response = restClient.post('/trx/del_trx_clientes', json=body)
	assert response.status_code == 200

@mock_dynamodb
def test_rest_error1():
	body = {"data":[]}
	response = restClient.post('/trx/get_trx_clientes', json=body)
	assert response.status_code == 422


@mock_dynamodb
def test_graphql_error1():
	body = {"query":"query ConsultarTrxClientes(){}"}
	response = restClient.post('/trx/graphql/', json=body)
	assert response.status_code == 200



