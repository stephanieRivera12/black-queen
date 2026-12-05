from __future__ import annotations

from prd_validador.aplicacion.puertos import (
    ArchivoDemasiadoGrande, ArchivoIlegible, FuenteTexto,
)
from prd_validador.constantes import ARC_01, ARC_02, LINEA_SIN_UBICACION
from prd_validador.dominio.markdown import error, parsear
from prd_validador.dominio.tipos import Modo, Resultado, RutaPrd
from prd_validador.dominio.validador import validar_documento


def validar_ruta(ruta: RutaPrd, modo: Modo, fuente: FuenteTexto) -> Resultado:
    try:
        texto = fuente.leer(ruta)
    except ArchivoDemasiadoGrande as problema:
        return _fallo(error(ARC_02, LINEA_SIN_UBICACION,
                            tamano=problema.tamano, maximo=problema.maximo))
    except ArchivoIlegible as problema:
        return _fallo(error(ARC_01, LINEA_SIN_UBICACION, motivo=problema.motivo))
    return validar_documento(parsear(texto), modo)


def _fallo(unico_error):
    return Resultado((unico_error,), 0)
