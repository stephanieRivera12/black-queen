from __future__ import annotations

from prd_validador.aplicacion.puertos import ArchivoDemasiadoGrande, ArchivoIlegible
from prd_validador.constantes import (
    CODIFICACION_CON_BOM, FIN_DE_LINEA_WINDOWS, SEPARADOR_LINEAS,
    TAMANO_MAXIMO_BYTES,
)
from prd_validador.dominio.tipos import RutaPrd

MOTIVO_NO_UTF8 = "el archivo no está en UTF-8"


class FuenteArchivoUtf8:
    def leer(self, ruta: RutaPrd) -> str:
        try:
            tamano = ruta.stat().st_size
            if tamano > TAMANO_MAXIMO_BYTES:
                raise ArchivoDemasiadoGrande(tamano, TAMANO_MAXIMO_BYTES)
            contenido = ruta.read_bytes()
        except OSError as problema:
            raise ArchivoIlegible(problema.strerror or str(problema)) from problema
        return self._decodificar(contenido).replace(FIN_DE_LINEA_WINDOWS, SEPARADOR_LINEAS)

    @staticmethod
    def _decodificar(contenido: bytes) -> str:
        try:
            return contenido.decode(CODIFICACION_CON_BOM)
        except UnicodeDecodeError as problema:
            raise ArchivoIlegible(MOTIVO_NO_UTF8) from problema
